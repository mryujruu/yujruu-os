import json
import os
import subprocess
import stat
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from PIL import Image

from core.dock import window_capture


class DockCapturePathTests(unittest.TestCase):
    def test_uses_absolute_xdg_cache_home(self):
        with mock.patch.dict(os.environ, {"XDG_CACHE_HOME": "/tmp/yujruu-test-cache"}):
            self.assertEqual(
                window_capture.get_output_dir(),
                Path("/tmp/yujruu-test-cache/yujruu-os/dock-previews"),
            )

    def test_ignores_relative_xdg_cache_home(self):
        with mock.patch.dict(os.environ, {"XDG_CACHE_HOME": "relative-cache"}):
            self.assertEqual(
                window_capture.get_output_dir(),
                Path.home() / ".cache" / "yujruu-os" / "dock-previews",
            )

    def test_preview_directory_is_created_with_private_permissions(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "cache" / "dock-previews"
            with mock.patch.object(window_capture, "OUTPUT_DIR", target):
                window_capture.ensure_private_output_dir()
            self.assertTrue(target.is_dir())
            self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o700)

    def test_refuses_symlinked_preview_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            real = root / "real"
            real.mkdir()
            link = root / "link"
            link.symlink_to(real, target_is_directory=True)
            with mock.patch.object(window_capture, "OUTPUT_DIR", link):
                with self.assertRaises(PermissionError):
                    window_capture.ensure_private_output_dir()

    def test_thumbnail_generation_uses_pillow_and_fixed_dimensions(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.png"
            thumbnail = Path(directory) / "thumbnail.png"
            Image.new("RGBA", (640, 360), (40, 80, 120, 255)).save(source)
            self.assertTrue(window_capture.create_thumbnail(source, thumbnail))
            with Image.open(thumbnail) as result:
                self.assertEqual(result.size, (240, 240))
                self.assertEqual(result.mode, "RGBA")

    def test_failed_capture_preserves_previous_preview_and_cleans_temporary_files(self):
        with tempfile.TemporaryDirectory() as directory:
            output_dir = Path(directory) / "previews"
            output_dir.mkdir()
            existing = output_dir / "0x1.png"
            Image.new("RGBA", (240, 240), (1, 2, 3, 255)).save(existing)
            client = [{"mapped": True, "class": "firefox", "address": "0x1", "at": [0, 0], "size": [800, 600]}]
            def fake_run(command):
                if command[0] == "hyprctl":
                    return subprocess.CompletedProcess(command, 0, stdout=json.dumps(client), stderr="")
                Path(command[-1]).write_bytes(b"partial capture")
                return subprocess.CompletedProcess(command, 1, stdout="", stderr="capture failed")
            with mock.patch.object(window_capture, "OUTPUT_DIR", output_dir), mock.patch.object(window_capture, "run", side_effect=fake_run):
                window_capture.capture_windows("firefox")
            with Image.open(existing) as image:
                self.assertEqual(image.size, (240, 240))
                self.assertEqual(image.getpixel((0, 0)), (1, 2, 3, 255))
            self.assertFalse((output_dir / "0x1.capture.png").exists())
            self.assertFalse((output_dir / "0x1.tmp.png").exists())

    def test_successful_capture_replaces_preview_with_thumbnail(self):
        with tempfile.TemporaryDirectory() as directory:
            output_dir = Path(directory) / "previews"
            output_dir.mkdir()
            client = [{"mapped": True, "class": "firefox", "address": "0x2", "at": [0, 0], "size": [800, 600]}]
            def fake_run(command):
                if command[0] == "hyprctl":
                    return subprocess.CompletedProcess(command, 0, stdout=json.dumps(client), stderr="")
                Image.new("RGBA", (640, 360), (4, 5, 6, 255)).save(command[-1])
                return subprocess.CompletedProcess(command, 0, stdout="", stderr="")
            with mock.patch.object(window_capture, "OUTPUT_DIR", output_dir), mock.patch.object(window_capture, "run", side_effect=fake_run):
                window_capture.capture_windows("firefox")
            with Image.open(output_dir / "0x2.png") as image:
                self.assertEqual(image.size, (240, 240))
            self.assertFalse((output_dir / "0x2.capture.png").exists())
            self.assertFalse((output_dir / "0x2.tmp.png").exists())

    def test_sanitizes_window_addresses_for_filenames(self):
        self.assertEqual(window_capture.safe_name("0x12:ab/cd"), "0x12_ab_cd")


if __name__ == "__main__":
    unittest.main()
