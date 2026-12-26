import json
import stat
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

# Wallpaper state persistence does not need image decoding. Stub Pillow so
# these storage tests remain runnable in a minimal Python CI environment.
_pillow = types.ModuleType("PIL")
_pillow.Image = types.SimpleNamespace()
_pillow.ImageOps = types.SimpleNamespace()
with mock.patch.dict(sys.modules, {"PIL": _pillow}):
    from core.wallpaper import wallpaper


class WallpaperStorageTests(unittest.TestCase):
    def test_save_json_writes_private_valid_json_atomically(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "state" / "state.json"
            wallpaper.save_json(target, {"currentWallpaper": "/tmp/test.png"})

            self.assertEqual(
                json.loads(target.read_text(encoding="utf-8")),
                {"currentWallpaper": "/tmp/test.png"},
            )
            self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o600)
            self.assertEqual(list(target.parent.glob("*.tmp")), [])

    def test_load_preview_rejects_incomplete_rollback_data(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "preview.json"
            target.write_text(
                json.dumps({"active": True, "previewWallpaper": "/tmp/preview.png"}),
                encoding="utf-8",
            )
            with mock.patch.object(wallpaper, "PREVIEW_FILE", target):
                self.assertIsNone(wallpaper.load_preview())

    def test_load_preview_rejects_invalid_rollback_types(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "preview.json"
            target.write_text(
                json.dumps({
                    "active": True,
                    "previewWallpaper": "/tmp/preview.png",
                    "previousState": [],
                    "previousAppearance": {},
                }),
                encoding="utf-8",
            )
            with mock.patch.object(wallpaper, "PREVIEW_FILE", target):
                self.assertIsNone(wallpaper.load_preview())

    def test_invalid_json_value_preserves_existing_state(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "state.json"
            target.write_text('{"preserve": true}', encoding="utf-8")

            with self.assertRaises(ValueError):
                wallpaper.save_json(target, {"invalid": float("nan")})

            self.assertEqual(
                target.read_text(encoding="utf-8"),
                '{"preserve": true}',
            )
            self.assertEqual(list(Path(directory).glob("*.tmp")), [])


if __name__ == "__main__":
    unittest.main()
