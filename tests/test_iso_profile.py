import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT / "iso/profile/airootfs/etc/calamares"


class IsoProfileTests(unittest.TestCase):
    def test_calamres_yaml_files_parse_when_pyyaml_is_available(self):
        try:
            import yaml
        except ImportError:
            self.skipTest("PyYAML is installed in the Arch package-validation job")
        for path in PROFILE.rglob("*.conf"):
            with self.subTest(path=str(path.relative_to(PROFILE))):
                yaml.safe_load(path.read_text(encoding="utf-8"))
        branding = PROFILE / "branding/yujruu/branding.desc"
        yaml.safe_load(branding.read_text(encoding="utf-8"))

    def test_btrfs_mount_profile_creates_expected_subvolumes(self):
        mount = (PROFILE / "modules/mount.conf").read_text(encoding="utf-8")
        for expected in ("mountPoint: /", "subvolume: /@", "mountPoint: /home", "subvolume: /@home", "mountPoint: /var/cache", "subvolume: /@cache", "mountPoint: /var/log", "subvolume: /@log"):
            self.assertIn(expected, mount)
        self.assertIn("compress=zstd:1", mount)
        self.assertIn("mountPoint: /sys/firmware/efi/efivars", mount)

    def test_snapper_setup_runs_after_packages_and_user_creation(self):
        settings = (PROFILE / "settings.conf").read_text(encoding="utf-8")
        sequence = settings.split("  - exec:", 1)[1]
        self.assertLess(sequence.index("- packages"), sequence.index("- users"))
        self.assertLess(sequence.index("- users"), sequence.index("- shellprocess@yujruu-snapper"))
        snapper = (PROFILE / "modules/snapper.conf").read_text(encoding="utf-8")
        self.assertIn("dontChroot: false", snapper)
        self.assertIn("usermod -aG wheel", snapper)
        self.assertIn("${USER}", snapper)
        self.assertIn("snapper -c root create-config /", snapper)
        self.assertIn("ALLOW_GROUPS=wheel SYNC_ACL=yes", snapper)
        self.assertIn("TIMELINE_CREATE=yes", snapper)
        self.assertIn("snapper-timeline.timer snapper-cleanup.timer", snapper)

    def test_installed_target_has_sudo_snapper_and_shadow(self):
        packages = (PROFILE / "modules/packages.conf").read_text(encoding="utf-8")
        for package in ("sudo", "shadow", "snapper", "btrfs-progs"):
            self.assertIn(f"- {package}", packages)
        sudoers = ROOT / "packaging/sudoers.d/10-yujruu-wheel"
        self.assertIn("%wheel ALL=(ALL:ALL) ALL", sudoers.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
