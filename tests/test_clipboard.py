import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from core import clipboard


class ClipboardTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "history.json"
        self.patch = mock.patch.object(clipboard, "HISTORY_FILE", self.path)
        self.patch.start()
        self.addCleanup(self.patch.stop)

    def test_capture_is_explicit_and_stores_private_history(self):
        with (
            mock.patch.object(clipboard.shutil, "which", return_value="/usr/bin/wl-paste"),
            mock.patch.object(clipboard.subprocess, "run", return_value=subprocess.CompletedProcess(["wl-paste"], 0, stdout=b"hello", stderr=b"")) as reader,
        ):
            result = clipboard.capture()
        self.assertEqual(reader.call_args.args[0], ["wl-paste", "--no-newline", "--type", "text/plain;charset=utf-8"])
        self.assertTrue(result["saved"])
        self.assertEqual(clipboard.list_entries()[0]["preview"], "hello")
        self.assertEqual(self.path.stat().st_mode & 0o777, 0o600)

    def test_capture_rejects_oversized_and_binary_data(self):
        with (
            mock.patch.object(clipboard.shutil, "which", return_value="/usr/bin/wl-paste"),
            mock.patch.object(clipboard.subprocess, "run", return_value=subprocess.CompletedProcess(["wl-paste"], 0, stdout=b"x" * (clipboard.MAX_ENTRY_BYTES + 1), stderr=b"")),
            self.assertRaises(clipboard.ClipboardError),
        ):
            clipboard.capture()
        with (
            mock.patch.object(clipboard.subprocess, "run", return_value=subprocess.CompletedProcess(["wl-paste"], 0, stdout=b"\xff", stderr=b"")),
            self.assertRaises(clipboard.ClipboardError),
        ):
            clipboard.capture()

    def test_copy_and_delete_entry(self):
        with (
            mock.patch.object(clipboard.shutil, "which", return_value="/usr/bin/wl-paste"),
            mock.patch.object(clipboard.subprocess, "run", return_value=subprocess.CompletedProcess(["wl-paste"], 0, stdout=b"hello", stderr=b"")),
        ):
            entry = clipboard.capture()
        with (
            mock.patch.object(clipboard.shutil, "which", return_value="/usr/bin/wl-copy"),
            mock.patch.object(clipboard.subprocess, "run", return_value=subprocess.CompletedProcess(["wl-copy"], 0, stdout=b"", stderr=b"")) as writer,
        ):
            result = clipboard.copy_entry(entry["id"])
        self.assertTrue(result["copied"])
        self.assertEqual(writer.call_args.kwargs["input"], b"hello")
        self.assertEqual(clipboard.delete_entry(entry["id"])["remaining"], 0)

    def test_clear_requires_confirmation(self):
        with self.assertRaises(clipboard.ClipboardError):
            clipboard.clear_history(False)
        self.assertEqual(clipboard.clear_history(True)["cleared"], 0)


if __name__ == "__main__":
    unittest.main()
