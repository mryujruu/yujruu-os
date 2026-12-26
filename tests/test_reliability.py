import json
import unittest
from pathlib import Path
from unittest import mock

from core.system import reliability


class ReliabilityTests(unittest.TestCase):
    def test_capabilities_are_explicit(self):
        with mock.patch.object(reliability.shutil, "which", side_effect=lambda name: "/usr/bin/" + name if name in {"pacman", "systemctl"} else None):
            result = reliability.capabilities()
        self.assertTrue(result["pacman"])
        self.assertTrue(result["systemctl"])
        self.assertFalse(result["snapper"])

    def test_update_check_reports_no_updates(self):
        with (
            mock.patch.object(reliability.shutil, "which", return_value="/usr/bin/checkupdates"),
            mock.patch.object(reliability, "_run", return_value=(2, "", "")),
        ):
            result = reliability.check_updates()
        self.assertEqual(result["status"], "up-to-date")
        self.assertEqual(result["count"], 0)

    def test_update_check_reports_available_packages(self):
        with (
            mock.patch.object(reliability.shutil, "which", return_value="/usr/bin/checkupdates"),
            mock.patch.object(reliability, "_run", return_value=(0, "firefox 1 -> 2\nlinux 6 -> 7", "")),
        ):
            result = reliability.check_updates()
        self.assertEqual(result["count"], 2)
        self.assertEqual(result["status"], "updates-available")

    def test_update_check_does_not_hide_errors(self):
        with (
            mock.patch.object(reliability.shutil, "which", return_value="/usr/bin/checkupdates"),
            mock.patch.object(reliability, "_run", return_value=(1, "", "database lock")),
        ):
            result = reliability.check_updates()
        self.assertEqual(result["status"], "error")
        self.assertIn("database lock", result["error"])

    def test_diagnostic_redaction_removes_secrets_and_home_path(self):
        result = reliability.redact_diagnostics("password=hunter2 file=/home/example/private", "/home/example")
        self.assertNotIn("hunter2", result)
        self.assertIn("[REDACTED]", result)
        self.assertIn("~/private", result)

    def test_diagnostic_redaction_removes_mac_addresses(self):
        result = reliability.redact_diagnostics("Controller AA:BB:CC:DD:EE:FF powered: yes", "/nonexistent")
        self.assertNotIn("AA:BB:CC:DD:EE:FF", result)
        self.assertIn("[REDACTED]", result)

    def test_collected_diagnostics_redact_home_paths_and_secrets(self):
        with (
            mock.patch.object(reliability.shutil, "which", return_value="/usr/bin/probe"),
            mock.patch.object(reliability.Path, "home", return_value=reliability.Path("/home/tester")),
            mock.patch.object(reliability, "_run", return_value=(0, "/home/tester/private password=secret", "")),
        ):
            result = reliability.collect_diagnostics()

        for probe in result["probes"].values():
            self.assertNotIn("/home/tester", probe["output"])
            self.assertNotIn("secret", probe["output"])
            self.assertIn("~/private", probe["output"])
            self.assertIn("[REDACTED]", probe["output"])

    def test_diagnostics_skip_missing_commands(self):
        with mock.patch.object(reliability.shutil, "which", return_value=None):
            result = reliability.collect_diagnostics()
        self.assertFalse(result["probes"]["network"]["available"])
        self.assertEqual(result["probes"]["network"]["output"], "")

    def test_wifi_password_redaction_preserves_key_and_separator(self):
        result = reliability.redact_diagnostics("wifi password=supersecret", "/nonexistent")
        self.assertEqual(result, "wifi password=[REDACTED]")

    def test_export_diagnostics_writes_private_json(self):
        import tempfile
        with tempfile.TemporaryDirectory() as temporary:
            with (
                mock.patch.object(reliability, "STATE_DIR", Path(temporary)),
                mock.patch.object(reliability, "collect_diagnostics", return_value={"probes": {}}),
            ):
                result = reliability.export_diagnostics()
            output = Path(result["path"])
            self.assertTrue(output.is_file())
            self.assertEqual(output.stat().st_mode & 0o777, 0o600)
            self.assertEqual(json.loads(output.read_text(encoding="utf-8")), {"probes": {}})

    def test_recovery_status_reports_missing_snapper(self):
        with mock.patch.object(reliability.shutil, "which", return_value=None):
            result = reliability.recovery_status()
        self.assertFalse(result["available"])
        self.assertEqual(result["status"], "unavailable")


if __name__ == "__main__":
    unittest.main()
