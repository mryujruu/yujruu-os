import json
import stat
import tempfile
import unittest
from pathlib import Path

from core.theme import tokens


class ThemeTokenTests(unittest.TestCase):
    def test_deep_dark_preserves_selected_yujruu_palette(self):
        result = tokens.build_tokens("deep-dark")
        self.assertEqual(result["background.canvas"], "#09090B")
        self.assertEqual(result["background.sidebar"], "#101014")
        self.assertEqual(result["surface.card"], "#18181D")
        self.assertEqual(result["text.primary"], "#F4F4F5")
        self.assertEqual(result["accent.primary"], "#AC8FAB")

    def test_midnight_and_paper_presets_are_distinct(self):
        dark = tokens.build_tokens("midnight")
        light = tokens.build_tokens("paper")
        self.assertNotEqual(dark["background.canvas"], light["background.canvas"])
        self.assertEqual(light["background.canvas"], "#F4F2EE")

    def test_chromatic_uses_supplied_wallpaper_palette(self):
        result = tokens.build_tokens("chromatic", chromatic={
            "background": "#111111",
            "surface": "#222222",
            "accent": "#AABBCC",
            "text": "#FFFFFF",
        })
        self.assertEqual(result["background.canvas"], "#111111")
        self.assertEqual(result["accent.primary"], "#AABBCC")

    def test_invalid_preset_and_accent_are_rejected(self):
        with self.assertRaises(ValueError):
            tokens.build_tokens("unknown")
        with self.assertRaises(ValueError):
            tokens.build_tokens("deep-dark", accent="not-a-color")

    def test_accent_foreground_meets_contrast(self):
        for accent in ("#AC8FAB", "#111111", "#FFFFFF", "#F2C14E"):
            result = tokens.build_tokens("deep-dark", accent=accent)
            self.assertGreaterEqual(tokens.contrast_ratio(result["accent.foreground"], accent), 4.5)

    def test_tokens_are_written_atomically_and_privately(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "theme" / "tokens.json"
            value = tokens.build_tokens()
            tokens.write_tokens(value, path)
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), value)
            self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
            self.assertEqual(list(path.parent.glob("*.tmp")), [])

    def test_write_rejects_low_contrast_primary_text_and_accent(self):
        value = tokens.build_tokens()
        value["text.primary"] = value["background.canvas"]
        with tempfile.TemporaryDirectory() as directory, self.assertRaises(ValueError):
            tokens.write_tokens(value, Path(directory) / "tokens.json")
        value = tokens.build_tokens()
        value["accent.foreground"] = value["accent.primary"]
        with tempfile.TemporaryDirectory() as directory, self.assertRaises(ValueError):
            tokens.write_tokens(value, Path(directory) / "tokens.json")

    def test_incomplete_token_maps_are_rejected(self):
        with self.assertRaises(ValueError):
            tokens.write_tokens({"background.canvas": "#000000"}, Path("/tmp/never-written.json"))


if __name__ == "__main__":
    unittest.main()
