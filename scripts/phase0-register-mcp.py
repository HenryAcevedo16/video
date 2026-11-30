"""Register only the phase0 MCP entry in the Windows user configurations."""

import ctypes
from ctypes import wintypes
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import tempfile
import tomllib


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key in existing configuration")
        result[key] = value
    return result


def json_with_server(text, entry):
    decoder = json.JSONDecoder(object_pairs_hook=unique_object)
    previous = decoder.decode(text)
    if not isinstance(previous, dict):
        raise ValueError("Gemini configuration is not a JSON object")
    servers = previous.get("mcpServers", {})
    if not isinstance(servers, dict):
        raise ValueError("Gemini mcpServers is not an object")
    if "phase0" in servers:
        if servers["phase0"] != entry:
            raise ValueError("Refusing to replace the existing Gemini phase0 server")
        return text

    if "mcpServers" not in previous:
        position = text.index("{") + 1
        member = '"mcpServers": ' + json.dumps({"phase0": entry}, ensure_ascii=False)
        updated = text[:position] + "\n  " + member + ("," if previous else "\n") + text[position:]
    else:
        cursor = text.index("{") + 1
        whitespace = re.compile(r"\s*")
        while True:
            key, cursor = decoder.raw_decode(text, whitespace.match(text, cursor).end())
            colon = whitespace.match(text, cursor).end()
            start = whitespace.match(text, colon + 1).end()
            _, end = decoder.raw_decode(text, start)
            if key == "mcpServers":
                position = start + 1
                member = '"phase0": ' + json.dumps(entry, ensure_ascii=False)
                updated = text[:position] + "\n    " + member + ("," if servers else "\n  ") + text[position:]
                break
            cursor = whitespace.match(text, end).end() + 1
    previous["mcpServers"] = {**servers, "phase0": entry}
    if decoder.decode(updated) != previous:
        raise ValueError("Gemini change would alter another setting")
    return updated


def toml_with_server(text, entry):
    previous = tomllib.loads(text)
    servers = previous.get("mcp_servers", {})
    if not isinstance(servers, dict):
        raise ValueError("Codex mcp_servers is not a table")
    if "phase0" in servers:
        if servers["phase0"] != entry:
            raise ValueError("Refusing to replace the existing Codex phase0 server")
        return text
    lines = ["[mcp_servers.phase0]"]
    lines.extend(f"{key} = {json.dumps(value, ensure_ascii=False)}" for key, value in entry.items())
    newline = "\r\n" if "\r\n" in text else "\n"
    updated = text + (newline * 2 if text else "") + newline.join(lines) + newline
    previous["mcp_servers"] = {**servers, "phase0": entry}
    if tomllib.loads(updated) != previous:
        raise ValueError("Codex change would alter another setting")
    return updated


def win_api(name, arguments):
    function = getattr(ctypes.WinDLL("kernel32", use_last_error=True), name)
    function.argtypes = arguments
    function.restype = wintypes.BOOL
    return function


def replace_bytes(target, expected, updated):
    if target.read_bytes() != expected:
        raise RuntimeError(f"Concurrent configuration change at {target}")
    fd, temporary = tempfile.mkstemp(prefix=".phase0-", suffix=".tmp", dir=target.parent)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(updated)
            handle.flush()
            os.fsync(handle.fileno())
        replace = win_api("ReplaceFileW", [wintypes.LPCWSTR] * 3 + [wintypes.DWORD] + [wintypes.LPVOID] * 2)
        if not replace(str(target), temporary, None, 0, None, None):
            raise ctypes.WinError(ctypes.get_last_error())
        if target.read_bytes() != updated:
            raise RuntimeError(f"Configuration verification failed at {target}")
    finally:
        Path(temporary).unlink(missing_ok=True)


def main():
    root = Path(__file__).resolve().parents[1]
    python = root / ".venv" / "Scripts" / "python.exe"
    probe = root / "scripts" / "phase0-mcp.py"
    if not python.is_file() or not probe.is_file():
        raise RuntimeError("The phase0 interpreter or server does not exist")

    home = Path(os.environ["USERPROFILE"])
    codex = Path(os.environ.get("CODEX_HOME") or home / ".codex") / "config.toml"
    gemini = home / ".gemini" / "config" / "mcp_config.json"
    targets = [(codex, "codex", toml_with_server), (gemini, "gemini", json_with_server)]
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    plans = []
    for target, actor, edit in targets:
        if not target.is_file() or target.is_symlink():
            raise RuntimeError(f"Expected an existing regular configuration file: {target}")
        original = target.read_bytes()
        bom = b"\xef\xbb\xbf" if original.startswith(b"\xef\xbb\xbf") else b""
        entry = {"command": str(python), "args": ["-B", str(probe), "--actor", actor]}
        if actor == "codex":
            entry["enabled_tools"] = ["phase0_echo"]
        updated = bom + edit(original.decode("utf-8-sig"), entry).encode("utf-8")
        if updated != original:
            backup = target.with_name(f"{target.name}.phase0-{timestamp}.bak")
            plans.append((target, actor, original, updated, backup))
        else:
            print(f"{actor}: existing identical phase0 entry")

    copy = win_api("CopyFileW", [wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.BOOL])
    for target, _, original, _, backup in plans:
        if not copy(str(target), str(backup), True):
            raise ctypes.WinError(ctypes.get_last_error())
        if backup.read_bytes() != original:
            raise RuntimeError(f"Backup verification failed at {backup}")
        print(f"Verified backup: {backup}", flush=True)

    applied = []
    try:
        for plan in plans:
            target, actor, original, updated, _ = plan
            applied.append(plan)
            replace_bytes(target, original, updated)
            print(f"{actor}: verified phase0 in {target}", flush=True)
    except BaseException:
        for target, _, original, updated, backup in reversed(applied):
            if target.read_bytes() == updated:
                replace_bytes(target, updated, original)
                print(f"Restored {target} from {backup}", flush=True)
        raise


if __name__ == "__main__":
    main()
