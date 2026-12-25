import json
import stat
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from core import appearance
from core.theme import tokens as theme_tokens


class AppearanceValidationTests(unittest.TestCase):
    def test_defaults_are_valid(self):
        appearance.validate(appearance.DEFAULTS)

    def test_rejects_non_object(self):
        with self.assertRaises(ValueError):
            appearance.validate([])

    def test_accepts_hex_accent(self):
        appearance.validate({"accentColor": "#91a9ff"})

    def test_rejects_malformed_accent(self):
        for value in ("91a9ff", "#91a9f", "#gggggg", 123, None):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    appearance.validate({"accentColor": value})

    def test_rejects_unknown_theme_preset(self):
        with self.assertRaises(ValueError):
            appearance.validate({"themePreset": "not-a-theme"})

    def test_light_mode_must_be_boolean(self):
        for value in (0, 1, "false", None):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    appearance.validate({"isLight": value})

    def test_numeric_settings_accept_boundaries(self):
        appearance.validate({"transparency": 0.3, "blurAmount": 0})
        appearance.validate({"transparency": 1.0, "blurAmount": 40})

    def test_numeric_settings_reject_invalid_values(self):
        invalid_values = (True, False, float("nan"), float("inf"), -1, 41)
        for value in invalid_values:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    appearance.validate({"blurAmount": value})

        for value in (True, float("nan"), float("inf"), 0.29, 1.01):
            with self.subTest(transparency=value):
                with self.assertRaises(ValueError):
                    appearance.validate({"transparency": value})

    def test_unknown_settings_are_preserved_for_extensions(self):
        appearance.validate({
            "chromatic": {
                "enabled": True,
                "accent": "#91a9ff",
            }
        })


    def test_save_preserves_existing_extension_settings(self):
        with tempfile.TemporaryDirectory() as directory:
            config = Path(directory) / "config" / "appearance.json"
            config.parent.mkdir(parents=True)
            config.write_text(
                json.dumps({
                    "accentColor": "#112233",
                    "chromatic": {"enabled": True, "palette": ["#112233"]},
                }),
                encoding="utf-8",
            )

            def create_config_directory():
                config.parent.mkdir(parents=True, exist_ok=True)

            with (
                mock.patch.object(appearance, "APPEARANCE_CONFIG", config),
                mock.patch.object(theme_tokens, "TOKEN_FILE", Path(directory) / "theme-tokens.json"),
                mock.patch.object(
                    appearance,
                    "ensure_user_directories",
                    side_effect=create_config_directory,
                ),
            ):
                updated = appearance.save({"accentColor": "#abcdef"})

            self.assertEqual(updated["accentColor"], "#abcdef")
            self.assertEqual(
                updated["chromatic"],
                {"enabled": True, "palette": ["#112233"]},
            )

    def test_write_config_is_atomic_and_private(self):
        with tempfile.TemporaryDirectory() as directory:
            config = Path(directory) / "config" / "appearance.json"

            def create_config_directory():
                config.parent.mkdir(parents=True, exist_ok=True)

            with (
                mock.patch.object(appearance, "APPEARANCE_CONFIG", config),
                mock.patch.object(
                    appearance,
                    "ensure_user_directories",
                    side_effect=create_config_directory,
                ),
            ):
                appearance.write_config({"accentColor": "#abcdef"})

            self.assertEqual(
                json.loads(config.read_text(encoding="utf-8")),
                {"accentColor": "#abcdef"},
            )
            self.assertEqual(stat.S_IMODE(config.stat().st_mode), 0o600)

    def test_invalid_write_does_not_replace_existing_config(self):
        with tempfile.TemporaryDirectory() as directory:
            config = Path(directory) / "config" / "appearance.json"
            config.parent.mkdir(parents=True)
            config.write_text("preserve-me", encoding="utf-8")

            def create_config_directory():
                config.parent.mkdir(parents=True, exist_ok=True)

            with (
                mock.patch.object(appearance, "APPEARANCE_CONFIG", config),
                mock.patch.object(
                    appearance,
                    "ensure_user_directories",
                    side_effect=create_config_directory,
                ),
            ):
                with self.assertRaises(ValueError):
                    appearance.write_config({"blurAmount": 41})

            self.assertEqual(config.read_text(encoding="utf-8"), "preserve-me")


if __name__ == "__main__":
    unittest.main()
