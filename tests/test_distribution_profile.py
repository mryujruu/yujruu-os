import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class DistributionProfileTests(unittest.TestCase):
    def test_archiso_profile_targets_uefi_grub_and_linux_zen(self):
        profile = read("iso/profile/profiledef.sh")
        self.assertIn('bootmodes=(\'uefi.grub\')', profile)
        self.assertIn('arch="x86_64"', profile)
        self.assertIn('install_dir="yujruu"', profile)
        self.assertIn("declare -A file_permissions", profile)
        packages = read("iso/profile/packages.x86_64").splitlines()
        package_names = [line.strip() for line in packages if line.strip() and not line.lstrip().startswith("#")]
        self.assertEqual(len(package_names), len(set(package_names)))
        for required in ("mkinitcpio", "mkinitcpio-archiso", "shadow", "linux-zen", "amd-ucode", "intel-ucode", "grub", "dosfstools", "pipewire-alsa", "sddm", "xorg-server", "xorg-xauth", "awww", "hyprland", "quickshell", "qt6-5compat", "gtk3", "foot", "polkit", "polkit-gnome", "power-profiles-daemon", "calamares"):
            self.assertIn(required, package_names)

    def test_target_and_package_manifests_include_power_profile_support(self):
        target = read("packages/target.x86_64").splitlines()
        self.assertIn("power-profiles-daemon", target)
        self.assertIn("python-gobject", target)
        package = read("packaging/PKGBUILD")
        self.assertIn("'power-profiles-daemon'", package)
        self.assertIn("'python-gobject'", package)
        self.assertIn("'pipewire-pulse'", package)
        self.assertIn("'dracut'", package)
        services = read("iso/profile/airootfs/etc/calamares/modules/services-systemd.conf")
        self.assertIn('name: "power-profiles-daemon.service"', services)

    def test_package_validation_resolves_all_declared_runtime_packages(self):
        package = read("packaging/PKGBUILD")
        workflow = read(".github/workflows/archiso-build.yml")
        resolver = workflow.split("pacman -Sp", 1)[1].split("useradd --create-home builder", 1)[0]
        for section, optional in (("depends", False), ("optdepends", True)):
            self.assertIn(f"{section}=(", package, f"PKGBUILD is missing its {section} array")
            block = package.split(f"{section}=(", 1)[1].split(")", 1)[0]
            names = re.findall(r"'([^']+)'", block)
            for item in names:
                name = item.split(":", 1)[0] if optional else item
                with self.subTest(section=section, package=name):
                    self.assertRegex(resolver, rf"(?<![A-Za-z0-9@._+-]){re.escape(name)}(?![A-Za-z0-9@._+-])")

    def test_live_grub_config_uses_archiso_label_as_root(self):
        grub = read("iso/profile/grub/grub.cfg")
        self.assertIn("--set=root --label %ARCHISO_LABEL%", grub)
        self.assertIn("vmlinuz-linux-zen", grub)
        self.assertIn("initramfs-linux-zen.img", grub)
        self.assertIn("archisobasedir=%INSTALL_DIR%", grub)
        initramfs = read("iso/profile/airootfs/etc/mkinitcpio.conf.d/archiso.conf")
        self.assertIn("archiso", initramfs)
        self.assertIn("microcode", initramfs)
        self.assertIn("block", initramfs)
        self.assertIn("filesystems", initramfs)
        self.assertNotIn("archiso_pxe_", initramfs)

    def test_calamares_uses_manual_partitioning_and_local_package(self):
        settings = read("iso/profile/airootfs/etc/calamares/settings.conf")
        partition = read("iso/profile/airootfs/etc/calamares/modules/partition.conf")
        packages = read("iso/profile/airootfs/etc/calamares/modules/packages.conf")
        bootloader = read("iso/profile/airootfs/etc/calamares/modules/bootloader.conf")
        services = read("iso/profile/airootfs/etc/calamares/modules/services-systemd.conf")
        self.assertIn("partition", settings)
        self.assertIn("packages", settings)
        self.assertIn("services-systemd", settings)
        exec_sequence = settings.split("  - exec:", 1)[1].split("  - show:", 1)[0]
        self.assertLess(exec_sequence.index("packages"), exec_sequence.index("users"))
        self.assertIn("requiredPartitionTableType: gpt", partition)
        self.assertIn("defaultFileSystemType: btrfs", partition)
        self.assertIn("localInstall:", packages)
        self.assertIn("yujruu-os-0.1.0-1-any.pkg.tar.zst", packages)
        install_block = packages.split("  - install:", 1)[1].split("  - localInstall:", 1)[0]
        installed_packages = re.findall(r"^\s*-\s+([a-z0-9][a-z0-9@._+-]*)$", install_block, re.MULTILINE)
        self.assertEqual(
            len(installed_packages),
            len(set(installed_packages)),
            "Calamares install list must not contain duplicate packages",
        )
        self.assertIn('efiBootLoader: "grub"', bootloader)
        self.assertIn('name: "NetworkManager.service"', services)
        self.assertIn('name: "sddm.service"', services)
        self.assertNotIn("efiBootLoaderVar: \"\"", bootloader)

    def test_target_manifest_is_installed_by_calamares_or_meta_package(self):
        target = {
            line.strip()
            for line in read("packages/target.x86_64").splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        }
        for required in ("amd-ucode", "intel-ucode", "dosfstools", "pipewire-alsa"):
            self.assertIn(required, target)
        calamares = read("iso/profile/airootfs/etc/calamares/modules/packages.conf")
        installed = set(re.findall(r"^\s*-\s+([a-z0-9][a-z0-9@._+-]*)$", calamares, re.MULTILINE))
        recipe = read("packaging/PKGBUILD")
        packaged = set(re.findall(r"'([a-z0-9][a-z0-9@._+-]*)(?::[^']*)?'", recipe, re.MULTILINE))
        missing = sorted(target - installed - packaged)
        self.assertEqual(missing, [], f"Target packages are not installed: {missing}")

    def test_live_sddm_and_session_are_configured(self):
        sddm = read("iso/profile/airootfs/etc/sddm.conf.d/10-yujruu-live.conf")
        session = read("iso/profile/airootfs/usr/share/wayland-sessions/yujruu.desktop")
        hypr = read("packaging/hyprland/hyprland.lua")
        self.assertIn("User=live", sddm)
        self.assertIn("Session=yujruu.desktop", sddm)
        sysusers = read("iso/profile/airootfs/etc/sysusers.d/yujruu-live.conf")
        tmpfiles = read("iso/profile/airootfs/etc/tmpfiles.d/yujruu-live.conf")
        profile = read("iso/profile/profiledef.sh")
        self.assertIn('u live 1000 "Yujruu Live User" /home/live /bin/bash', sysusers)
        self.assertIn("m live wheel", sysusers)
        self.assertIn("d /home/live 0750 live live -", tmpfiles)
        self.assertIn("C /home/live/.config 0750 live live - /etc/skel/.config", tmpfiles)
        self.assertNotIn('["/home/live"]', profile)
        self.assertFalse((ROOT / "iso/profile/airootfs/etc/pacman.d/hooks/20-yujruu-live-user.hook").exists())
        self.assertFalse((ROOT / "iso/profile/airootfs/usr/local/libexec/yujruu-create-live-user").exists())
        self.assertIn("Exec=start-hyprland", session)
        self.assertIn('hl.on("hyprland.start"', hypr)
        self.assertIn("qs -p /usr/share/yujruu-os/shell/main.qml", hypr)
        self.assertIn("systemctl --user enable --now yujruu-core.service", hypr)
        self.assertIn("awww-daemon &", hypr)
        self.assertIn("qs ipc -p /usr/share/yujruu-os/shell/main.qml call yujruuLauncher toggle", hypr)
        self.assertFalse((ROOT / "iso/profile/airootfs/etc/skel/.config/hypr/hyprland.conf").exists())
        installed_session = ROOT / "packaging" / "sessions" / "yujruu.desktop"
        installed_sddm = ROOT / "packaging" / "sddm" / "10-yujruu.conf"
        installer = (ROOT / "scripts" / "install-layout.sh").read_text(encoding="utf-8")
        self.assertIn("Exec=start-hyprland", installed_session.read_text(encoding="utf-8"))
        self.assertIn("DisplayServer=x11", installed_sddm.read_text(encoding="utf-8"))
        self.assertIn("/usr/share/wayland-sessions/yujruu.desktop", installer)
        self.assertIn("packaging/hyprland/hyprland.lua", installer)
        self.assertIn("/etc/skel/.config/hypr/hyprland.lua", installer)
        self.assertIn("/etc/sddm.conf.d/10-yujruu.conf", installer)

    def test_live_only_sudo_rule_is_private_and_scoped_to_live_user(self):
        sudoers = read("iso/profile/airootfs/etc/sudoers.d/10-yujruu-live")
        profile = read("iso/profile/profiledef.sh")
        self.assertIn("live ALL=(ALL:ALL) NOPASSWD: ALL", sudoers)
        self.assertIn('["/etc/sudoers.d/10-yujruu-live"]="0:0:440"', profile)
        self.assertNotIn("NOPASSWD", read("packaging/PKGBUILD"))

    def test_package_layout_copies_qml_core_and_desktop_entries(self):
        script = read("scripts/install-layout.sh")
        for fragment in ('for tree in apps core shell wallpapers', '/usr/share/applications', '/usr/lib/systemd/user', 'RUNTIME_DATA_ROOT="/usr/share/yujruu-os"', 'core.daemon', 'packaging/hyprland/hyprland.lua'):
            self.assertIn(fragment, script)
        for desktop in ("yujruu-hardware-center.desktop", "yujruu-observatory.desktop", "yujruu-command-center.desktop", "yujruu-clipboard-manager.desktop", "yujruu-screenshot-tool.desktop", "yujruu-recovery-center.desktop", "yujruu-update-center.desktop"):
            desktop_path = ROOT / "applications" / desktop
            self.assertTrue(desktop_path.is_file())
            desktop_content = desktop_path.read_text(encoding="utf-8")
            match = re.search(r"^Exec=qs -p /usr/share/yujruu-os/(.+)$", desktop_content, re.MULTILINE)
            self.assertIsNotNone(match, f"{desktop} must launch a packaged QML entry point")
            self.assertTrue((ROOT / match.group(1)).is_file(), f"{desktop} points to a missing QML entry point")

    def test_iso_build_script_has_package_gate_and_retains_work_dirs(self):
        script = read("scripts/build-iso.sh")
        self.assertIn("mkarchiso", script)
        self.assertIn("install-layout.sh", script)
        self.assertIn("PACKAGE_FILE", script)
        self.assertIn("CALAMARES_PACKAGE_FILE", script)
        self.assertIn("repo-add", script)
        self.assertIn("[yujruu-local]", script)
        self.assertIn("mktemp -d", script)
        self.assertNotRegex(script, r"rm\s+-rf")
        self.assertIn("Temporary profile and work directories are intentionally retained", script)

    def test_live_systemd_symlinks_exist_in_git_tree(self):
        # Checkout preserves Git mode 120000 for these links.
        for path in (
            "iso/profile/airootfs/etc/systemd/system/default.target",
            "iso/profile/airootfs/etc/systemd/system/display-manager.service",
            "iso/profile/airootfs/etc/systemd/system/graphical.target.wants/sddm.service",
            "iso/profile/airootfs/etc/systemd/system/multi-user.target.wants/NetworkManager.service",
            "iso/profile/airootfs/etc/systemd/system/multi-user.target.wants/bluetooth.service",
        ):
            self.assertTrue((ROOT / path).is_symlink(), path)


if __name__ == "__main__":
    unittest.main()
