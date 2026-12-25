import unittest

from core import appearance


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


if __name__ == "__main__":
    unittest.main()
