import unittest
from pathlib import Path

from core import command_center

ROOT = Path(__file__).resolve().parents[1]


class CommandCenterTests(unittest.TestCase):
    def test_search_matches_title_description_and_category(self):
        self.assertEqual(command_center.search("hardware")[0]["id"], "hardware-summary")
        self.assertEqual(command_center.search("wallpaper")[0]["id"], "open-wallpaper")

    def test_search_is_bounded(self):
        with self.assertRaises(ValueError):
            command_center.search("", 0)
        self.assertLessEqual(len(command_center.search("", 3)), 3)

    def test_qml_serializes_actions_and_reports_empty_success(self):
        qml = (ROOT / "apps" / "command-center" / "main.qml").read_text(encoding="utf-8")
        self.assertIn("if (runner.running)", qml)
        self.assertIn("root.currentAction + \" completed.\"", qml)
        self.assertIn("runErrors.text.trim() || \"Action failed.\"", qml)

    def test_catalog_never_resolves_arbitrary_commands(self):
        with self.assertRaises(ValueError):
            command_center.resolve("python -c dangerous")


if __name__ == "__main__":
    unittest.main()
