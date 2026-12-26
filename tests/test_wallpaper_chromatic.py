import unittest
from unittest import mock

from core.wallpaper import wallpaper as engine


class WallpaperChromaticTests(unittest.TestCase):
    def setUp(self):
        self.palette = {
            "accent": "#AC8FAB",
            "secondary": "#A1A1AA",
            "background": "#09090B",
            "surface": "#18181D",
            "text": "#F4F4F5",
            "muted": "#77727D",
            "colors": ["#AC8FAB", "#18181D"],
            "generatedAt": "2026-12-25T00:00:00+00:00",
        }

    def test_wallpaper_change_does_not_enable_chromatic_when_disabled(self):
        with (
            mock.patch.object(engine, "extract_palette", return_value=self.palette) as extract_palette,
            mock.patch.object(engine.appearance, "load", return_value={
                "themePreset": "deep-dark",
                "accentColor": "#AC8FAB",
                "chromatic": {"enabled": False, "autoExtract": False},
            }),
            mock.patch.object(engine.appearance, "save") as save,
        ):
            result = engine.update_chromatic_palette("/tmp/wallpaper.png")

        self.assertIsNone(result)
        extract_palette.assert_not_called()
        save.assert_not_called()

    def test_wallpaper_change_respects_disabled_auto_extract_preference(self):
        current = {
            "themePreset": "chromatic",
            "accentColor": "#AC8FAB",
            "chromatic": {"enabled": True, "autoExtract": False},
        }
        with (
            mock.patch.object(engine, "extract_palette", return_value=self.palette) as extract_palette,
            mock.patch.object(engine.appearance, "load", return_value=current),
            mock.patch.object(engine.appearance, "save") as save,
        ):
            result = engine.update_chromatic_palette("/tmp/wallpaper.png")
        self.assertIsNone(result)
        extract_palette.assert_not_called()
        save.assert_not_called()

    def test_wallpaper_change_updates_palette_when_chromatic_is_enabled(self):
        current = {
            "themePreset": "chromatic",
            "accentColor": "#111111",
            "chromatic": {"enabled": True, "autoExtract": True, "customOption": "keep"},
        }
        with (
            mock.patch.object(engine, "extract_palette", return_value=self.palette),
            mock.patch.object(engine.appearance, "load", return_value=current),
            mock.patch.object(engine.appearance, "save") as save,
        ):
            result = engine.update_chromatic_palette("/tmp/wallpaper.png")

        self.assertEqual(result, self.palette)
        save.assert_called_once()
        saved = save.call_args.args[0]
        self.assertEqual(saved["accentColor"], self.palette["accent"])
        self.assertTrue(saved["chromatic"]["enabled"])
        self.assertTrue(saved["chromatic"]["autoExtract"])
        self.assertEqual(saved["chromatic"]["customOption"], "keep")
        self.assertEqual(saved["chromatic"]["sourceWallpaper"], "/tmp/wallpaper.png")


if __name__ == "__main__":
    unittest.main()
