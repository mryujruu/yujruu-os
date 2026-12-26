import unittest

from scripts.validate_archiso_profile import REQUIRED_PACKAGES, validate


class ArchisoProfileTests(unittest.TestCase):
    def test_profile_has_required_files_and_packages(self):
        self.assertEqual(validate(), [])

    def test_required_package_set_is_explicit(self):
        self.assertIn("hyprland", REQUIRED_PACKAGES)
        self.assertIn("quickshell", REQUIRED_PACKAGES)
        self.assertIn("python-dbus-next", REQUIRED_PACKAGES)


if __name__ == "__main__":
    unittest.main()
