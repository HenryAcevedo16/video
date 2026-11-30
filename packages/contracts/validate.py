"""Validate F3.1 JSON documents and derive the editorial clock without rendering."""

import argparse
import hashlib
import json
from decimal import Decimal
import re
import struct
from functools import lru_cache
from pathlib import Path
import wave

from jsonschema import Draft202012Validator


class ContractError(ValueError):
    """A document or referenced file violates the F3.1 contract."""


_MAX_SAFE_INTEGER = 2**53 - 1
_SCHEMA_ROOT = Path(__file__).resolve().parent
_DEVICES = {"CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$"} | {
    f"{prefix}{digit}" for prefix in ("COM", "LPT") for digit in "123456789¹²³"
}
_UNSAFE_PATH_CHARS = re.compile(r'[<>:"\\|?*\x00-\x1f]')


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ContractError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def _invalid_constant(token):
    raise ContractError(f"Invalid JSON number: {token}")


def _finite_float(token):
    value = Decimal(token)
    if abs(value) <= _MAX_SAFE_INTEGER and value == value.to_integral_value():
        return int(value)
    return value


def _load(path):
    try:
        return json.loads(
            path.read_text(encoding="utf-8"),
            object_pairs_hook=_unique_object,
            parse_constant=_invalid_constant,
            parse_float=_finite_float,
        )
    except (OSError, UnicodeError, ValueError) as error:
        raise ContractError(f"{path.name}: {error}") from error


@lru_cache(maxsize=None)
def _validator(name):
    schema = _load(_SCHEMA_ROOT / f"{name}.schema.json")
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def _document(path, schema):
    data = _load(path)
    error = next(_validator(schema).iter_errors(data), None)
    if error is not None:
        location = "/".join(map(str, error.absolute_path)) or "<root>"
        raise ContractError(f"{schema}/{location}: {error.message}")
    return data


def _file(root, relative):
    parts = relative.split("/")
    if _UNSAFE_PATH_CHARS.search(relative) or any(
        not part
        or part in (".", "..")
        or part.endswith((" ", "."))
        or part.split(".")[0].rstrip().upper() in _DEVICES
        for part in parts
    ):
        raise ContractError(f"Non-portable relative path: {relative}")
    try:
        resolved = root.joinpath(*parts).resolve(strict=True)
        if not resolved.is_relative_to(root):
            raise ContractError(f"Path is outside the authorized root: {relative}")
        if not resolved.is_file():
            raise ContractError(f"Expected a regular file: {relative}")
    except (OSError, RuntimeError) as error:
        raise ContractError(f"Cannot resolve file {relative}: {error}") from error
    return resolved


def _verify_file(root, relative, expected_hash):
    path = _file(root, relative)
    try:
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
    except OSError as error:
        raise ContractError(f"Cannot hash file {relative}: {error}") from error
    if digest != expected_hash:
        raise ContractError(f"SHA-256 mismatch: {relative}")
    return path


def _by_id(items, label):
    result = {item["id"]: item for item in items}
    if len(result) != len(items):
        raise ContractError(f"Duplicate {label} ID")
    return result


def _lookup(items, key, label):
    try:
        return items[key]
    except KeyError:
        raise ContractError(f"Unknown {label}: {key}") from None


def _asset(assets, key, kind=None):
    asset = _lookup(assets, key, "asset")
    if kind and asset["kind"] != kind:
        raise ContractError(f"Asset {key} must be {kind}")
    return asset


def _end(interval):
    return interval["startFrame"] + interval["durationFrames"]


def _sample_at(frame, fps, sample_rate):
    numerator = frame * sample_rate * fps["den"]
    denominator = fps["num"]
    return (2 * numerator + denominator) // (2 * denominator)


def _assets(root, registry):
    assets = _by_id(registry, "asset")
    hashes, identities = set(), set()
    paths = {}
    for key, asset in assets.items():
        path = _verify_file(root, asset["path"], asset["sha256"])
        identity = str(path).casefold()
        if identity in identities or asset["sha256"] in hashes:
            raise ContractError(f"Duplicate resource at {asset['path']}: reuse its asset ID")
        identities.add(identity)
        hashes.add(asset["sha256"])
        paths[key] = path
        if asset["kind"] == "audio":
            try:
                with wave.open(str(path), "rb") as wav:
                    observed = {
                        "sampleRateHz": wav.getframerate(),
                        "channels": wav.getnchannels(),
                        "sampleCount": wav.getnframes(),
                    }
                    if (
                        observed != asset["metadata"]["audio"]
                        or wav.getcomptype() != "NONE"
                        or path.suffix.lower() != ".wav"
                    ):
                        raise ContractError(f"PCM metadata mismatch: {asset['path']}")
                    wav.setpos(observed["sampleCount"] - 1)
                    if len(wav.readframes(1)) != observed["channels"] * wav.getsampwidth():
                        raise ContractError(f"Truncated PCM: {asset['path']}")
            except (OSError, EOFError, wave.Error) as error:
                raise ContractError(f"Invalid PCM WAV: {asset['path']}") from error
    return assets, paths


def _scene_layers(scene):
    base = {
        **scene["base"], "engine": scene["engine"], "startFrame": 0,
        "durationFrames": scene["durationFrames"], "z": 0, "alpha": "opaque",
    }
    return _by_id([base, *scene["layers"]], f"layer in {scene['id']}")


def _layout(timeline, assets):
    scenes = timeline["scenes"]
    _by_id(scenes, "scene")
    transitions = timeline["transitions"]
    if len(transitions) != len(scenes) - 1:
        raise ContractError("Declare exactly one transition (including cut) per adjacent scene pair")
    fps = timeline["canvas"]["fps"]
    windows, offsets = [], []
    start, incoming = 0, 0
    for index, scene in enumerate(scenes):
        duration = scene["durationFrames"]
        outgoing = 0
        if index < len(transitions):
            transition = transitions[index]
            neighbor = scenes[index + 1]
            if (transition["fromSceneId"], transition["toSceneId"]) != (scene["id"], neighbor["id"]):
                raise ContractError(f"Transition {index} must connect the declared adjacent scene pair")
            outgoing = transition["durationFrames"]
            if outgoing >= min(duration, neighbor["durationFrames"]):
                raise ContractError(f"Transition {index} is as long as a neighboring scene")
        if incoming + outgoing > duration:
            raise ContractError(f"Transitions overlap inside scene {scene['id']}")
        ordered = sorted(_scene_layers(scene).values(), key=lambda item: item["z"])
        if len({layer["z"] for layer in ordered}) != len(ordered):
            raise ContractError(f"Duplicate z in scene {scene['id']}")
        for layer in ordered:
            if _end(layer) > duration:
                raise ContractError(f"Layer {layer['id']} exceeds scene {scene['id']}")
            source = _asset(assets, layer["sourceAssetId"], "engine-source")
            if source["metadata"]["engine"] != layer["engine"]:
                raise ContractError(f"Source engine mismatch for layer {layer['id']}")
            for resource_id in layer.get("resourceIds", []):
                _asset(assets, resource_id)
        windows.append({
            "id": scene["id"], "startFrame": start, "endFrame": start + duration,
            "layers": [{
                "id": layer["id"], "startFrame": start + layer["startFrame"],
                "endFrame": start + _end(layer),
            } for layer in ordered],
        })
        start += duration - outgoing
        if index < len(transitions):
            offsets.append({
                "type": transition["type"], "startFrame": start,
                "endFrame": start + outgoing, "offsetSeconds": start * fps["den"] / fps["num"],
            })
        incoming = outgoing
    return windows, offsets


def _design(timeline, assets, paths):
    key = timeline["designAssetId"]
    _asset(assets, key, "design")
    design = _document(paths[key], "design")
    safe = design["safeArea"]
    canvas = timeline["canvas"]
    if not (
        safe["left"] < safe["right"] <= canvas["width"]
        and safe["top"] < safe["bottom"] <= canvas["height"]
    ):
        raise ContractError("Design safe area must have positive extent within the canvas")
    for font in design["fonts"].values():
        _asset(assets, font["assetId"], "font")
    for style in design["captionStyles"].values():
        _lookup(design["fonts"], style["font"], "font token")
        _lookup(design["textSizes"], style["size"], "size token")
        _lookup(design["palette"], style["color"], "color token")
        _lookup(design["spacing"], style["padding"], "spacing token")
        if "background" in style:
            _lookup(design["palette"], style["background"], "background token")
    return design


def _audio(timeline, assets, total_frames):
    audio, fps = timeline["audio"], timeline["canvas"]["fps"]
    rate = audio["sampleRateHz"]
    tracks = _by_id(audio["tracks"], "audio track")
    for track in tracks.values():
        asset = _asset(assets, track["assetId"], "audio")
        first, end = track["startFrame"], _end(track)
        if end > total_frames:
            raise ContractError(f"Audio track {track['id']} exceeds the master")
        samples = _sample_at(end, fps, rate) - _sample_at(first, fps, rate)
        if track["sourceInSample"] + samples > asset["metadata"]["audio"]["sampleCount"]:
            raise ContractError(f"Audio track {track['id']} exceeds source samples")
    marks = []
    for mark in _by_id(audio["marks"], "audio mark").values():
        track = _lookup(tracks, mark["trackId"], "audio track")
        if not track["startFrame"] <= mark["frame"] < _end(track):
            raise ContractError(f"Audio mark {mark['id']} is outside its track")
        marks.append({**mark, "sampleIndex": _sample_at(mark["frame"], fps, rate)})
    return tracks, marks, _sample_at(total_frames, fps, rate)


def _captions(timeline, assets, paths, design, tracks, total_frames):
    layer = timeline.get("captions")
    if layer is None:
        return
    key = layer["assetId"]
    _asset(assets, key, "captions")
    if _end(layer) > total_frames or any(
        overlay["z"] >= layer["z"] for scene in timeline["scenes"] for overlay in scene["layers"]
    ):
        raise ContractError("Global captions must fit the master and be above all scene layers")
    segments = _document(paths[key], "captions")["segments"]
    last_end = layer["startFrame"]
    for segment in _by_id(segments, "caption segment").values():
        _lookup(design["captionStyles"], segment["style"], "caption style")
        track = _lookup(tracks, segment["trackId"], "caption source track")
        start, end = segment["startFrame"], segment["endFrame"]
        if track["role"] != "voice" or not (
            max(track["startFrame"], last_end) <= start < end <= min(_end(track), _end(layer))
        ):
            raise ContractError(f"Caption segment {segment['id']} is out of order or out of bounds")
        last_word_end = start
        for word in segment["words"]:
            if not last_word_end <= word["startFrame"] < word["endFrame"] <= end:
                raise ContractError(f"Caption word in {segment['id']} is out of order or out of bounds")
            last_word_end = word["endFrame"]
        last_end = end


def _manifest(root, relative, timeline):
    data = _document(_file(root, relative), "manifest")
    if any((
        data["projectId"] != timeline["projectId"],
        data["timelineRevision"] != timeline["revision"],
        data["canvas"] != timeline["canvas"],
    )):
        raise ContractError("Manifest does not match the project, revision or canvas")
    scene = _lookup(_by_id(timeline["scenes"], "scene"), data["sceneId"], "manifest scene")
    layer = _lookup(_scene_layers(scene), data["layerId"], "manifest layer")
    if (
        data["engine"] != layer["engine"]
        or data["color"]["alpha"] != layer["alpha"]
        or len(data["frames"]) != layer["durationFrames"]
    ):
        raise ContractError("Manifest engine, alpha or frame count does not match the layer")
    seen = set()
    for expected_index, frame in enumerate(data["frames"]):
        if frame["index"] != expected_index:
            raise ContractError("Manifest frames must be consecutive and start at zero")
        path = _verify_file(root, frame["path"], frame["sha256"])
        identity = str(path).casefold()
        if identity in seen:
            raise ContractError("Manifest repeats a frame path")
        seen.add(identity)
        with path.open("rb") as stream:
            header = stream.read(33)
        if len(header) != 33 or not header.startswith(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"):
            raise ContractError(f"Invalid PNG header: {frame['path']}")
        width, height, bits, color_type = struct.unpack(">IIBB", header[16:26])
        if (width, height, bits, color_type) != (
            data["canvas"]["width"], data["canvas"]["height"], 8, 6
        ):
            raise ContractError(f"PNG does not match 8-bit RGBA canvas: {frame['path']}")


def validate_project(root, timeline_path, manifest_path=None):
    """Validate an authorized project snapshot and return its derived timing."""
    try:
        root = Path(root).resolve(strict=True)
    except (OSError, RuntimeError) as error:
        raise ContractError(f"Cannot resolve authorized root: {root}") from error
    if not root.is_dir():
        raise ContractError(f"Authorized root must be a directory: {root}")
    timeline = _document(_file(root, timeline_path), "timeline")
    assets, paths = _assets(root, timeline["assets"])
    windows, transitions = _layout(timeline, assets)
    total = windows[-1]["endFrame"]
    design = _design(timeline, assets, paths)
    tracks, marks, samples = _audio(timeline, assets, total)
    if samples > _MAX_SAFE_INTEGER:
        raise ContractError("Derived PCM duration exceeds the portable JSON integer range")
    _captions(timeline, assets, paths, design, tracks, total)
    if manifest_path is not None:
        _manifest(root, manifest_path, timeline)
    fps = timeline["canvas"]["fps"]
    result = {
        "projectId": timeline["projectId"],
        "durationFrames": total,
        "durationSeconds": total * fps["den"] / fps["num"],
        "audioSamplesPerChannel": samples,
        "scenes": windows,
        "transitions": transitions,
        "audioMarks": marks,
    }
    if "captions" in timeline:
        layer = timeline["captions"]
        result["captions"] = {"startFrame": layer["startFrame"], "endFrame": _end(layer)}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path, help="Authorized snapshot directory")
    parser.add_argument("timeline", help="Timeline path relative to the snapshot")
    parser.add_argument("--manifest", help="Optional reference PNG manifest path relative to the snapshot")
    args = parser.parse_args()
    try:
        print(json.dumps(validate_project(args.root, args.timeline, args.manifest), indent=2))
    except (ContractError, OSError) as error:
        parser.exit(2, f"Invalid audiovisual contract: {error}\n")


if __name__ == "__main__":
    main()
