import os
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

    def test_sanitizes_window_addresses_for_filenames(self):
        self.assertEqual(window_capture.safe_name("0x12:ab/cd"), "0x12_ab_cd")


if __name__ == "__main__":
    unittest.main()
