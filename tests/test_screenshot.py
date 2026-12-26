import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from core import screenshot


class ScreenshotTests(unittest.TestCase):
    def test_fullscreen_capture_saves_private_png(self):
        with tempfile.TemporaryDirectory() as temporary:
            def run(command, **kwargs):
                Path(command[-1]).write_bytes(b"\x89PNG\r\n\x1a\ncontent")
                return subprocess.CompletedProcess(command, 0, stdout="", stderr="")
            with (
                mock.patch.object(screenshot.shutil, "which", return_value="/usr/bin/grim"),
                mock.patch.object(screenshot.subprocess, "run", side_effect=run),
            ):
                result = screenshot.capture(output_dir=Path(temporary))
            output = Path(result["path"])
            self.assertTrue(result["captured"])
            self.assertEqual(output.stat().st_mode & 0o777, 0o600)

    def test_region_capture_can_be_cancelled(self):
        with tempfile.TemporaryDirectory() as temporary:
            with (
                mock.patch.object(screenshot.shutil, "which", return_value="/usr/bin/tool"),
                mock.patch.object(screenshot.subprocess, "run", return_value=subprocess.CompletedProcess(["slurp"], 1, stdout="", stderr="")),
            ):
                result = screenshot.capture("region", output_dir=Path(temporary))
        self.assertTrue(result["cancelled"])

    def test_missing_grim_is_explicit(self):
        with mock.patch.object(screenshot.shutil, "which", return_value=None), self.assertRaises(screenshot.ScreenshotError):
            screenshot.capture()

    def test_invalid_mode_is_rejected(self):
        with self.assertRaises(screenshot.ScreenshotError):
            screenshot.capture("window")


    def test_default_destination_is_dedicated_screenshots_directory(self):
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary)
            def run(command, **kwargs):
                Path(command[-1]).write_bytes(b"\\x89PNG\\r\\n\\x1a\\ncontent")
                return subprocess.CompletedProcess(command, 0, stdout="", stderr="")
            with (
                mock.patch.object(screenshot.Path, "home", return_value=home),
                mock.patch.object(screenshot.shutil, "which", return_value="/usr/bin/grim"),
                mock.patch.object(screenshot.subprocess, "run", side_effect=run),
            ):
                result = screenshot.capture()
            self.assertEqual(Path(result["path"]).parent, home / "screenshots")


if __name__ == "__main__":
    unittest.main()
