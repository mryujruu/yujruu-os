import subprocess
import unittest
from unittest import mock

from core import services_monitor


class ServicesMonitorTests(unittest.TestCase):
    def test_missing_systemctl_is_reported(self):
        with mock.patch.object(services_monitor.shutil, "which", return_value=None):
            with self.assertRaisesRegex(RuntimeError, "unavailable"):
                services_monitor.run(["systemctl", "list-units"])

    def test_command_timeout_is_reported(self):
        with (
            mock.patch.object(services_monitor.shutil, "which", return_value="/usr/bin/systemctl"),
            mock.patch.object(
                services_monitor.subprocess,
                "run",
                side_effect=subprocess.TimeoutExpired("systemctl", 10),
            ),
        ):
            with self.assertRaisesRegex(RuntimeError, "timed out"):
                services_monitor.run(["systemctl", "list-units"])

    def test_command_failure_includes_stderr(self):
        with (
            mock.patch.object(services_monitor.shutil, "which", return_value="/usr/bin/systemctl"),
            mock.patch.object(
                services_monitor.subprocess,
                "run",
                return_value=mock.Mock(returncode=1, stdout="", stderr="system bus unavailable"),
            ),
        ):
            with self.assertRaisesRegex(RuntimeError, "system bus unavailable"):
                services_monitor.run(["systemctl", "list-units"])

    def test_service_metric_failure_is_a_warning_not_a_fake_zero(self):
        services_monitor.WARNINGS.clear()
        with mock.patch.object(
            services_monitor,
            "run",
            side_effect=RuntimeError("permission denied"),
        ):
            result = services_monitor.get_stats("example.service")
        self.assertEqual(result, {"_error": "permission denied"})
        self.assertIn("example.service: permission denied", services_monitor.WARNINGS)


if __name__ == "__main__":
    unittest.main()
