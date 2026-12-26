import json
import stat
import tempfile
import unittest
from pathlib import Path

from core.theme import presets


class CustomThemePresetTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "custom-themes.json"
        self.colors = {
            "background": "#09090B",
            "sidebar": "#101014",
            "surface": "#18181D",
            "elevated": "#202027",
            "text": "#F4F4F5",
            "secondary": "#A1A1AA",
            "muted": "#77727D",
            "accent": "#AC8FAB",
        }

    def tearDown(self):
        self.temp.cleanup()

    def test_save_update_rename_and_delete_custom_theme(self):
        presets.save_preset("My Theme", self.colors, self.path)
        updated = dict(self.colors, accent="#91A9FF")
        presets.save_preset("my theme", updated, self.path)
        self.assertEqual(len(presets.load_presets(self.path)), 1)
        self.assertEqual(presets.load_presets(self.path)[0]["colors"]["accent"], "#91A9FF")
        presets.rename_preset("MY THEME", "Renamed", self.path)
        self.assertEqual(presets.load_presets(self.path)[0]["name"], "Renamed")
        presets.delete_preset("renamed", self.path)
        self.assertEqual(presets.load_presets(self.path), [])

    def test_invalid_colors_and_duplicate_names_are_rejected_or_updated(self):
        with self.assertRaises(ValueError):
            presets.save_preset("Broken", {"accent": "red"}, self.path)
        presets.save_preset("One", self.colors, self.path)
        presets.save_preset("Two", self.colors, self.path)
        with self.assertRaises(ValueError):
            presets.rename_preset("One", "two", self.path)

    def test_import_and_export_round_trip(self):
        presets.save_preset("Portable", self.colors, self.path)
        export_path = Path(self.temp.name) / "portable.json"
        presets.export_preset("Portable", export_path, self.path)
        imported_path = Path(self.temp.name) / "imported.json"
        imported = presets.import_preset(export_path, imported_path)
        self.assertEqual(imported["name"], "Portable")
        self.assertEqual(presets.load_presets(imported_path)[0]["colors"], self.colors)

    def test_export_does_not_replace_dangling_symlink(self):
        presets.save_preset("Symlink", self.colors, self.path)
        destination = Path(self.temp.name) / "dangling.json"
        destination.symlink_to(Path(self.temp.name) / "missing-target")
        with self.assertRaises(FileExistsError):
            presets.export_preset("Symlink", destination, self.path)
        self.assertTrue(destination.is_symlink())

    def test_storage_is_private_and_export_never_overwrites(self):
        presets.save_preset("Private", self.colors, self.path)
        self.assertEqual(stat.S_IMODE(self.path.stat().st_mode), 0o600)
        destination = Path(self.temp.name) / "existing.json"
        destination.write_text("keep", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            presets.export_preset("Private", destination, self.path)
        self.assertEqual(destination.read_text(encoding="utf-8"), "keep")


if __name__ == "__main__":
    unittest.main()
