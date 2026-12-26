import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

from core.launcher import custom_lists


class CustomListsValidationTests(unittest.TestCase):
    def test_rejects_non_finite_creation_timestamps(self):
        with tempfile.TemporaryDirectory() as directory:
            data_file = Path(directory) / "lists.json"
            data_file.write_text(
                '{"version":1,"lists":[{"id":"one","name":"One","apps":[],"created":NaN}]}',
                encoding="utf-8",
            )
            with mock.patch.object(custom_lists, "DATA_FILE", data_file):
                with self.assertRaises(ValueError):
                    custom_lists.load_data()

    def test_data_lock_serializes_mutations(self):
        with tempfile.TemporaryDirectory() as directory:
            config_dir = Path(directory) / "config"
            acquired = threading.Event()
            started = threading.Event()
            def worker():
                started.set()
                with custom_lists._data_lock():
                    acquired.set()
            with mock.patch.object(custom_lists, "CONFIG_DIR", config_dir):
                with custom_lists._data_lock():
                    thread = threading.Thread(target=worker)
                    thread.start()
                    self.assertTrue(started.wait(1))
                    self.assertFalse(acquired.wait(0.05))
                self.assertTrue(acquired.wait(1))
                thread.join(timeout=1)

    def test_non_finite_state_does_not_replace_existing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config_dir = root / "config"
            data_file = config_dir / "lists.json"
            config_dir.mkdir()
            data_file.write_text('{"preserve": true}', encoding="utf-8")

            with (
                mock.patch.object(custom_lists, "CONFIG_DIR", config_dir),
                mock.patch.object(custom_lists, "DATA_FILE", data_file),
            ):
                with self.assertRaises(ValueError):
                    custom_lists.save_data({"state": {"invalid": float("nan")}})

            self.assertEqual(data_file.read_text(encoding="utf-8"), '{"preserve": true}')
            self.assertEqual(list(config_dir.glob("*.tmp")), [])


if __name__ == "__main__":
    unittest.main()
