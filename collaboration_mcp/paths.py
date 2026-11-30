"""Project-relative paths and file fingerprints used by coordination."""

import hashlib
import ntpath
import os
from pathlib import Path
import stat


EDITORIAL_FILES = ("timeline.json", "design/tokens.json")


def editorial_resources(relative):
    """Identify editorial resources and design scopes below any project prefix."""
    clean = relative.replace("\\", "/").casefold()
    return {
        resource for resource in EDITORIAL_FILES
        if clean == resource or clean.endswith("/" + resource)
        or (resource == "design/tokens.json" and (clean == "design" or clean.endswith("/design")))
    }


def project_path(root, value, must_exist=False):
    if not value or ntpath.isabs(value) or ntpath.splitdrive(value)[0]:
        raise ValueError("A project-relative path is required")
    parts = value.replace("\\", "/").split("/")
    if any(part in {"", ".", ".."} or ntpath.isreserved(part) for part in parts):
        raise ValueError("Invalid project-relative path")
    try:
        path = root.joinpath(*parts).resolve(strict=must_exist)
    except (OSError, RuntimeError) as error:
        raise ValueError("Project path could not be resolved") from error
    if path == root or not path.is_relative_to(root):
        raise ValueError("Path escapes the authorized directory")
    return path


def overlaps(first, second):
    first = Path(first)
    second = Path(second)
    return first.is_relative_to(second) or second.is_relative_to(first)


def opened_path(stream, fallback):
    # Resolve the open file on Windows so a swapped junction cannot redirect hashing.
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes
        import msvcrt

        get_path = ctypes.WinDLL("kernel32", use_last_error=True).GetFinalPathNameByHandleW
        get_path.argtypes = (wintypes.HANDLE, wintypes.LPWSTR, wintypes.DWORD, wintypes.DWORD)
        get_path.restype = wintypes.DWORD
        handle = msvcrt.get_osfhandle(stream.fileno())
        length = get_path(handle, None, 0, 0)
        if not length:
            raise ctypes.WinError(ctypes.get_last_error())
        buffer = ctypes.create_unicode_buffer(length)
        if not 0 < get_path(handle, buffer, length, 0) < length:
            raise ValueError("The opened file path could not be determined")
        name = buffer.value
        if name.startswith(r"\\?\UNC" + "\\"):
            return Path("\\\\" + name[8:])
        return Path(name[4:] if name.startswith("\\\\?\\") else name)
    if Path("/proc/self/fd").is_dir():
        return Path(os.readlink(f"/proc/self/fd/{stream.fileno()}"))
    path = fallback.resolve(strict=True)
    if not os.path.samestat(path.stat(), os.fstat(stream.fileno())):
        raise ValueError("File changed while being opened")
    return path


def fingerprint(root, relative):
    path = project_path(root, relative, must_exist=True)
    if not path.is_file():
        raise ValueError("Artifact must refer to an existing regular file")
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NONBLOCK", 0)
    with os.fdopen(os.open(path, flags), "rb") as stream:
        before = os.fstat(stream.fileno())
        if not stat.S_ISREG(before.st_mode) or opened_path(stream, path) != path:
            raise ValueError("The opened artifact differs from the validated file")
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
        after = os.fstat(stream.fileno())
        if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
            raise ValueError("Artifact changed while being hashed")
        if not os.path.samestat(after, path.stat()):
            raise ValueError("Artifact path changed while being hashed")
    return path.relative_to(root).as_posix(), digest, after
