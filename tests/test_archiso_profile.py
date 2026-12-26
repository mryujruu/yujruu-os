import unittest

from scripts.validate_archiso_profile import REQUIRED_PACKAGES, REQUIRED_FILES, validate


class ArchisoProfileTests(unittest.TestCase):
    def test_profile_has_required_files_and_packages(self):
        self.assertEqual(validate(), [])

    def test_required_package_set_is_explicit(self):
        self.assertIn("hyprland", REQUIRED_PACKAGES)
        self.assertIn("quickshell", REQUIRED_PACKAGES)
        self.assertIn("python-dbus-next", REQUIRED_PACKAGES)
        self.assertIn("mkinitcpio-archiso", REQUIRED_PACKAGES)
        self.assertIn("syslinux", REQUIRED_PACKAGES)

    def test_bios_and_uefi_bootloader_configs_are_present(self):
        paths = {path.name for path in REQUIRED_FILES}
        self.assertIn("grub.cfg", paths)
        self.assertIn("archiso_sys-linux.cfg", paths)


if __name__ == "__main__":
    unittest.main()
