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
    def test_commit_preview_reports_failure_when_rollback_record_cannot_be_cleared(self):
        with tempfile.TemporaryDirectory() as directory:
            image = Path(directory) / "preview.png"
            image.write_bytes(b"image")
            preview = {
                "active": True,
                "previewWallpaper": str(image),
                "previousState": {"currentWallpaper": None},
                "previousAppearance": {"themePreset": "deep-dark"},
            }
            with (
                mock.patch.object(wallpaper, "load_preview", return_value=preview),
                mock.patch.object(wallpaper, "save_state") as save_state,
                mock.patch.object(wallpaper, "clear_preview", return_value=False),
            ):
                self.assertFalse(wallpaper.commit_preview())
            save_state.assert_called_once()

    def test_cancel_preview_clears_to_theme_background_when_no_previous_wallpaper(self):
        preview = {
            "active": True,
            "previewWallpaper": "/tmp/preview.png",
            "previousState": {"currentWallpaper": None, "source": "local", "mode": "static"},
            "previousAppearance": {"themePreset": "deep-dark"},
        }
        with (
            mock.patch.object(wallpaper, "load_preview", return_value=preview),
            mock.patch.object(wallpaper.appearance, "write_config") as write_appearance,
            mock.patch.object(wallpaper, "save_state") as save_state,
            mock.patch.object(wallpaper, "clear_preview", return_value=True) as clear_preview,
            mock.patch.object(wallpaper.subprocess, "run", return_value=types.SimpleNamespace(returncode=0, stderr="")) as run,
            mock.patch("core.theme.tokens.refresh_from_appearance", return_value={"background.canvas": "#09090B"}),
        ):
            self.assertTrue(wallpaper.cancel_preview())

        write_appearance.assert_called_once_with(preview["previousAppearance"])
        run.assert_called_once()
        self.assertEqual(run.call_args.args[0], ["awww", "clear", "09090B"])
        save_state.assert_called_once_with(preview["previousState"])
        clear_preview.assert_called_once()

    def test_cancel_preview_keeps_preview_active_if_background_clear_fails(self):
        preview = {
            "active": True,
            "previewWallpaper": "/tmp/preview.png",
            "previousState": {"currentWallpaper": None},
            "previousAppearance": {"themePreset": "deep-dark"},
        }
        with (
            mock.patch.object(wallpaper, "load_preview", return_value=preview),
            mock.patch.object(wallpaper.appearance, "write_config"),
            mock.patch.object(wallpaper, "save_state") as save_state,
            mock.patch.object(wallpaper, "clear_preview") as clear_preview,
            mock.patch.object(wallpaper.subprocess, "run", return_value=types.SimpleNamespace(returncode=1, stderr="clear failed")),
            mock.patch("core.theme.tokens.refresh_from_appearance", return_value={"background.canvas": "#09090B"}),
        ):
            self.assertFalse(wallpaper.cancel_preview())

        save_state.assert_not_called()
        clear_preview.assert_not_called()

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

    def test_awww_uses_saved_transition_preferences(self):
        from core.wallpaper import library
        with tempfile.TemporaryDirectory() as directory:
            image = Path(directory) / "wallpaper.png"
            image.write_bytes(b"image")
            with (
                mock.patch.object(library, "load_library", return_value={"transition": {"type": "wipe", "durationSeconds": 3.5}}),
                mock.patch.object(wallpaper.subprocess, "run", return_value=types.SimpleNamespace(returncode=0, stderr="")) as run,
            ):
                wallpaper.run_awww(image)
            command = run.call_args.args[0]
            self.assertIn("wipe", command)
            self.assertIn("3.5", command)

    def test_recursive_discovery_is_bounded_to_configured_depth(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "root.png").write_bytes(b"x")
            nested = root / "one" / "two" / "three"
            nested.mkdir(parents=True)
            (nested / "nested.png").write_bytes(b"x")
            too_deep = nested / "four"
            too_deep.mkdir()
            (too_deep / "hidden.png").write_bytes(b"x")
            with mock.patch.object(wallpaper, "wallpaper_directories", return_value=[root]):
                found = wallpaper.find_wallpapers()
            names = {item.name for item in found}
            self.assertIn("root.png", names)
            self.assertIn("nested.png", names)
            self.assertNotIn("hidden.png", names)

    def test_thumbnail_cache_pruning_falls_back_to_original_image(self):
        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory) / "cache"
            cache.mkdir()
            old = cache / "old.jpg"
            new = cache / "new.jpg"
            old.write_bytes(b"123456")
            new.write_bytes(b"123456")
            manifest = [
                {"path": "/wallpapers/old.png", "thumbnail": str(old)},
                {"path": "/wallpapers/new.png", "thumbnail": str(new)},
            ]
            with (
                mock.patch.object(wallpaper, "CACHE_DIR", cache),
                mock.patch.object(wallpaper, "MAX_THUMBNAIL_CACHE_BYTES", 7),
            ):
                result = wallpaper._prune_thumbnail_cache(manifest)
            self.assertEqual(result[0]["thumbnail"], "/wallpapers/old.png")
            self.assertTrue(Path(result[1]["thumbnail"]).is_file())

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
