import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class InstallLayoutTests(unittest.TestCase):
    def test_generated_wrappers_expand_pythonpath_at_runtime(self):
        with tempfile.TemporaryDirectory(prefix="yujruu-layout-test-") as temp:
            destination = Path(temp) / "stage"
            environment = os.environ.copy()
            environment["DESTDIR"] = str(destination)
            environment["PYTHONPATH"] = "/must-not-be-baked-into-wrapper"

            result = subprocess.run(
                ["bash", str(ROOT / "scripts" / "install-layout.sh")],
                cwd=ROOT,
                env=environment,
                capture_output=True,
                text=True,
                timeout=30,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)

            wrapper = destination / "usr" / "bin" / "yujruu-core-daemon"
            self.assertTrue(wrapper.is_file())
            generated = wrapper.read_text(encoding="utf-8")
            self.assertIn(
                'export PYTHONPATH="/usr/share/yujruu-os${PYTHONPATH:+:$PYTHONPATH}"',
                generated,
            )
            self.assertNotIn("/must-not-be-baked-into-wrapper", generated)
            self.assertIn('exec python3 -m "core.daemon" "$@"', generated)

            installed_core = destination / "usr" / "share" / "yujruu-os" / "core"
            self.assertTrue((installed_core / "daemon.py").is_file())
            for developer_script in (
                "add-protection-status.py", "add-service-filters.py", "add-service-search.py",
                "add-services.py", "classify-services.py", "connect-database.py",
                "connect-services.py", "filter-services.py", "fix-services.py",
                "update-service-cards.py",
            ):
                self.assertFalse((installed_core / developer_script).exists(), developer_script)

            sudoers = destination / "etc" / "sudoers.d" / "10-yujruu-wheel"
            self.assertTrue(sudoers.is_file())
            self.assertEqual(sudoers.stat().st_mode & 0o777, 0o440)
            self.assertIn("%wheel ALL=(ALL:ALL) ALL", sudoers.read_text(encoding="utf-8"))

            service = destination / "usr" / "lib" / "systemd" / "user" / "yujruu-core.service"
            self.assertTrue(service.is_file())
            service_config = service.read_text(encoding="utf-8")
            self.assertIn("ProtectHome=read-only", service_config)
            self.assertIn("StateDirectory=yujruu-os", service_config)
            self.assertIn("StateDirectoryMode=0700", service_config)
            self.assertIn("ReadWritePaths=%S/yujruu-os", service_config)

            session = destination / "usr" / "share" / "wayland-sessions" / "yujruu.desktop"
            sddm = destination / "etc" / "sddm.conf.d" / "10-yujruu.conf"
            self.assertTrue(session.is_file())
            self.assertIn("Exec=start-hyprland", session.read_text(encoding="utf-8"))
            hyprland_config = destination / "etc" / "skel" / ".config" / "hypr" / "hyprland.lua"
            self.assertTrue(hyprland_config.is_file())
            self.assertIn('hl.on("hyprland.start"', hyprland_config.read_text(encoding="utf-8"))
            self.assertTrue(sddm.is_file())
            self.assertIn("DisplayServer=x11", sddm.read_text(encoding="utf-8"))

            helper = destination / "usr" / "libexec" / "yujruu-update-helper"
            self.assertTrue(helper.is_file())
            self.assertTrue(helper.stat().st_mode & 0o111)


if __name__ == "__main__":
    unittest.main()
