import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib


CONTRACTS = Path(__file__).resolve().parents[1] / "packages" / "contracts"
SPEC = importlib.util.spec_from_file_location("audiovisual_contracts", CONTRACTS / "validate.py")
CONTRACT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CONTRACT)


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


class AudiovisualContractTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "Instantánea con espacios"
        shutil.copytree(CONTRACTS / "fixtures", self.root)
        self.timeline = self.root / "poc-450.json"
        self.data = json.loads(self.timeline.read_text(encoding="utf-8"))

    def check(self, manifest=None):
        write_json(self.timeline, self.data)
        return CONTRACT.validate_project(self.root, self.timeline.name, manifest)

    def asset(self, asset_id):
        return next(a for a in self.data["assets"] if a["id"] == asset_id)

    def edit_asset_document(self, asset_id, update):
        asset = self.asset(asset_id)
        path = self.root / asset["path"]
        doc = json.loads(path.read_text(encoding="utf-8"))
        update(doc)
        write_json(path, doc)
        asset["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()

    def test_vertical_poc_derives_all_editorial_boundaries(self):
        result = self.check()
        self.assertEqual(self.data["canvas"], {"width": 1080, "height": 1920, "fps": {"num": 30, "den": 1}})
        self.assertEqual((result["durationFrames"], result["durationSeconds"]), (450, 15))
        self.assertEqual(
            [(s["startFrame"], s["endFrame"]) for s in result["scenes"]],
            [(0, 165), (150, 315), (300, 450)],
        )
        self.assertEqual(
            [(t["startFrame"], t["endFrame"], t["offsetSeconds"]) for t in result["transitions"]],
            [(150, 165, 5), (300, 315, 10)],
        )
        self.assertEqual(
            result["scenes"][2]["layers"][1], {"id": "capa-final", "startFrame": 315, "endFrame": 435}
        )
        self.assertEqual(result["captions"], {"startFrame": 15, "endFrame": 435})
        self.assertEqual(self.data["audio"]["sampleRateHz"], 48000)
        self.assertEqual(result["audioSamplesPerChannel"], 720000)
        self.assertEqual([m["sampleIndex"] for m in result["audioMarks"]], [251200, 491200])

    def test_benchmark_is_separate_and_contains_portable_unicode_paths(self):
        result = CONTRACT.validate_project(self.root, "benchmark-240.json")
        self.assertEqual((result["durationFrames"], result["durationSeconds"]), (240, 8))
        self.assertEqual(result["audioSamplesPerChannel"], 384000)
        self.assertEqual(result["scenes"][1]["layers"][1]["startFrame"], 114)
        self.assertEqual(result["scenes"][1]["layers"][1]["endFrame"], 180)

    def test_redundant_duration_cannot_override_derived_master(self):
        self.data["durationFrames"] = 449
        with self.assertRaisesRegex(CONTRACT.ContractError, "Additional properties"):
            self.check()

    def test_derived_sample_count_must_stay_in_portable_integer_range(self):
        self.data["scenes"][-1]["durationFrames"] = 2**53 - 1
        with self.assertRaisesRegex(CONTRACT.ContractError, "portable JSON integer range"):
            self.check()

    def test_zero_duration_and_one_frame_overflow_are_rejected(self):
        layer = self.data["scenes"][2]["layers"][0]
        layer["durationFrames"] = 0
        with self.assertRaisesRegex(CONTRACT.ContractError, "durationFrames"):
            self.check()
        layer["durationFrames"] = 136
        with self.assertRaisesRegex(CONTRACT.ContractError, "exceeds scene"):
            self.check()

    def test_adjacent_transitions_cannot_overlap_inside_scene(self):
        for transition in self.data["transitions"]:
            transition["durationFrames"] = 85
        with self.assertRaisesRegex(CONTRACT.ContractError, "Transitions overlap"):
            self.check()

    def test_cut_cannot_overlap_and_transition_must_connect_neighbors(self):
        t = self.data["transitions"][0]
        t["toSceneId"] = self.data["scenes"][2]["id"]
        with self.assertRaisesRegex(CONTRACT.ContractError, "adjacent scene pair"):
            self.check()
        t["toSceneId"] = self.data["scenes"][1]["id"]
        t["type"] = "cut"
        with self.assertRaisesRegex(CONTRACT.ContractError, "durationFrames"):
            self.check()

    def test_transition_cannot_consume_entire_neighbor(self):
        self.data["transitions"][1]["durationFrames"] = 150
        with self.assertRaisesRegex(CONTRACT.ContractError, "as long as"):
            self.check()

    def test_engine_and_source_must_be_supported_and_match(self):
        scene = self.data["scenes"][0]
        scene["engine"] = "browser"
        with self.assertRaisesRegex(CONTRACT.ContractError, "/engine"):
            self.check()
        scene["engine"] = "hyperframes"
        with self.assertRaisesRegex(CONTRACT.ContractError, "Source engine mismatch"):
            self.check()

    def test_missing_and_changed_resources_fail_validation(self):
        asset = self.asset("remotion")
        asset["path"] = "recursos/no-existe.txt"
        with self.assertRaisesRegex(CONTRACT.ContractError, "Cannot resolve file"):
            self.check()
        asset["path"] = "recursos/Remotion entrada.txt"
        (self.root / asset["path"]).write_text("cambio", encoding="utf-8")
        with self.assertRaisesRegex(CONTRACT.ContractError, "SHA-256 mismatch"):
            self.check()

    def test_windows_path_aliases_and_root_escapes_are_rejected(self):
        for alias in ("../outside.txt", "/abs/file", "C:/f.txt", "src\\f.txt", "src/CON.txt",
                      "src/COM¹", "src/nota.txt:stream", "src//file", "src/. /file"):
            with self.subTest(alias=alias):
                self.asset("remotion")["path"] = alias
                with self.assertRaisesRegex(CONTRACT.ContractError, "Non-portable"):
                    self.check()

    def test_reparse_point_cannot_escape_the_authorized_root(self):
        outside = Path(self.tmp.name) / "fuera"
        outside.mkdir()
        (outside / "archivo.txt").write_bytes(b"outside test")
        link = self.root / "salida"
        if sys.platform == "win32":
            subprocess.run(
                ["cmd.exe", "/d", "/c", "mklink", "/J", str(link), str(outside)],
                check=True, capture_output=True,
            )
            self.addCleanup(link.rmdir)
        else:
            link.symlink_to(outside, target_is_directory=True)
            self.addCleanup(link.unlink)
        self.asset("remotion")["path"] = "salida/archivo.txt"
        with self.assertRaisesRegex(CONTRACT.ContractError, "outside the authorized root"):
            self.check()

    def test_duplicate_asset_must_reuse_existing_id(self):
        self.data["assets"].append({**self.asset("remotion"), "id": "duplicado"})
        with self.assertRaisesRegex(CONTRACT.ContractError, "Duplicate resource"):
            self.check()

    def test_unsupported_fps_and_delivery_profile_are_rejected(self):
        self.data["canvas"]["fps"]["num"] = 25
        with self.assertRaisesRegex(CONTRACT.ContractError, "/fps/num"):
            self.check()
        self.data["canvas"]["fps"]["num"] = 30
        self.data["output"]["color"]["range"] = "full"
        with self.assertRaisesRegex(CONTRACT.ContractError, "/color/range"):
            self.check()

    def test_audio_cannot_exceed_pcm_source_or_master_by_one_frame(self):
        track = self.data["audio"]["tracks"][0]
        track["durationFrames"] = 31
        with self.assertRaisesRegex(CONTRACT.ContractError, "exceeds source samples"):
            self.check()
        track["startFrame"], track["durationFrames"] = 440, 11
        with self.assertRaisesRegex(CONTRACT.ContractError, "exceeds the master"):
            self.check()

    def test_audio_metadata_and_timestamp_must_match_source_and_track(self):
        meta = self.asset("pulso")["metadata"]["audio"]
        meta["sampleCount"] = 48001
        with self.assertRaisesRegex(CONTRACT.ContractError, "PCM metadata mismatch"):
            self.check()
        meta["sampleCount"] = 48000
        self.data["audio"]["marks"][0]["frame"] = 165
        with self.assertRaisesRegex(CONTRACT.ContractError, "outside its track"):
            self.check()

    def test_caption_word_cannot_exceed_segment_or_track(self):
        self.edit_asset_document(
            "subtitulos", lambda d: d["segments"][0]["words"][-1].update(endFrame=31)
        )
        with self.assertRaisesRegex(CONTRACT.ContractError, "Caption word"):
            self.check()
        self.edit_asset_document("subtitulos", lambda d: d["segments"][0].update(endFrame=36))
        with self.assertRaisesRegex(CONTRACT.ContractError, "Caption segment"):
            self.check()

    def test_design_tokens_and_safe_area_references(self):
        self.edit_asset_document("tokens", lambda d: d["safeArea"].update(right=1081))
        with self.assertRaisesRegex(CONTRACT.ContractError, "safe area"):
            self.check()
        self.edit_asset_document("tokens", lambda d: d["safeArea"].update(right=990))
        self.edit_asset_document("tokens", lambda d: d["captionStyles"]["principal"].update(color="missing"))
        with self.assertRaisesRegex(CONTRACT.ContractError, "Unknown color token"):
            self.check()

    def test_manifest_for_reference_sequence_checks_hash_origin_and_profile(self):
        scene = self.data["scenes"][0]
        scene["durationFrames"] = 1
        self.data["scenes"] = [scene]
        self.data["transitions"] = []
        self.data["audio"].update(tracks=[], marks=[])
        self.data.pop("captions")

        def chunk(kind, data):
            return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

        header = struct.pack(">IIBBBBB", 1080, 1920, 8, 6, 0, 0, 0)
        rgba = (b"\x00" * (1080 * 4 + 1)) * 1920
        png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(rgba)) + chunk(b"IEND", b"")
        (self.root / "frame-0.png").write_bytes(png)
        data = {
            "schemaVersion": 1, "projectId": "poc-450", "timelineRevision": 1,
            "sceneId": scene["id"], "layerId": "fondo", "engine": "remotion",
            "canvas": self.data["canvas"], "frameOrigin": 0,
            "representation": "png-rgba", "pixelFormat": "rgba",
            "color": {"primaries": "bt709", "transfer": "iec61966-2-1", "matrix": "gbr",
                      "range": "full", "alpha": "opaque", "provenance": "synthetic header"},
            "frames": [{"index": 0, "path": "frame-0.png", "sha256": hashlib.sha256(png).hexdigest()}],
        }
        write_json(self.root / "manifest.json", data)
        self.assertEqual(self.check("manifest.json")["durationFrames"], 1)
        data["frames"][0]["index"] = 1
        write_json(self.root / "manifest.json", data)
        with self.assertRaisesRegex(CONTRACT.ContractError, "start at zero"):
            self.check("manifest.json")
        data["frames"][0]["index"] = 0
        data["color"]["alpha"] = "premultiplied"
        write_json(self.root / "manifest.json", data)
        with self.assertRaisesRegex(CONTRACT.ContractError, "alpha or frame count"):
            self.check("manifest.json")

    def test_cli_normal_entry_point_and_malformed_json(self):
        result = subprocess.run(
            [sys.executable, "-B", str(CONTRACTS / "validate.py"), "--root", str(self.root), self.timeline.name],
            check=True, capture_output=True, text=True,
        )
        self.assertEqual(json.loads(result.stdout)["durationFrames"], 450)
        self.timeline.write_text('{"revision":1,"revision":2}', encoding="utf-8")
        with self.assertRaisesRegex(CONTRACT.ContractError, "Duplicate JSON key"):
            CONTRACT.validate_project(self.root, self.timeline.name)


if __name__ == "__main__":
    unittest.main()
