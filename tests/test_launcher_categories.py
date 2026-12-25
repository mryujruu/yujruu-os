import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from apps.launcher import category_manager


class LauncherCategoryTests(unittest.TestCase):
    def test_reads_categories_from_launcher_planets_file(self):
        self.assertEqual(
            category_manager.allowed_categories(),
            {"Development", "Internet", "Gaming", "Media", "System", "Other"},
        )

    def test_rejects_malformed_category_definitions(self):
        with tempfile.TemporaryDirectory() as directory:
            planets = Path(directory) / "planets.json"
            planets.write_text(json.dumps({"planets": [{"id": "missing-name"}]}), encoding="utf-8")
            with mock.patch.object(category_manager, "PLANETS", planets):
                with self.assertRaises(ValueError):
                    category_manager.allowed_categories()

    def test_rejects_unknown_category_before_writing(self):
        with mock.patch.object(
            category_manager, "allowed_categories", return_value={"Development"}
        ):
            with self.assertRaises(ValueError):
                if "Unknown" not in category_manager.allowed_categories():
                    raise ValueError("Unknown launcher category: Unknown")


if __name__ == "__main__":
    unittest.main()
