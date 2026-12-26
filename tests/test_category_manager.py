import json
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

from apps.launcher import category_manager


class CategoryManagerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.config = self.root / "config" / "app_categories.json"
        self.planets = self.root / "planets.json"
        self.planets.write_text(json.dumps({"planets": [{"name": "Internet"}, {"name": "Development"}]}), encoding="utf-8")
        self.patches = [
            mock.patch.object(category_manager, "CONFIG", self.config),
            mock.patch.object(category_manager, "PLANETS", self.planets),
        ]
        for patcher in self.patches: patcher.start()

    def tearDown(self):
        for patcher in reversed(self.patches): patcher.stop()
        self.temp.cleanup()

    def test_write_assignments_rejects_unknown_categories(self):
        with self.assertRaises(ValueError):
            category_manager.write_assignments({"firefox.desktop": "Unknown"})

    def test_invalid_utf8_is_reported_as_value_error(self):
        self.config.parent.mkdir(parents=True, exist_ok=True)
        self.config.write_bytes(b"\xff")
        with self.assertRaisesRegex(ValueError, "Could not read category assignments"):
            category_manager.read_assignments()

    def test_assignment_lock_serializes_writers(self):
        acquired = threading.Event()
        started = threading.Event()
        def worker():
            started.set()
            with category_manager._assignments_lock(): acquired.set()
        with category_manager._assignments_lock():
            thread = threading.Thread(target=worker)
            thread.start()
            self.assertTrue(started.wait(1))
            self.assertFalse(acquired.wait(0.05))
        self.assertTrue(acquired.wait(1))
        thread.join(timeout=1)


if __name__ == "__main__":
    unittest.main()
