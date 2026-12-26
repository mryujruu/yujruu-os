import subprocess
import unittest
from unittest import mock

from core.integrations import notification_status


class NotificationOwnerTests(unittest.TestCase):
    def test_reports_when_current_quickshell_owns_notification_name(self):
        with (
            mock.patch.object(notification_status.shutil, "which", return_value="/usr/bin/busctl"),
            mock.patch.object(
                notification_status.subprocess,
                "run",
                return_value=mock.Mock(returncode=0, stdout="PID=1234\nComm=quickshell\n", stderr=""),
            ),
        ):
            result = notification_status.inspect_notification_owner(1234)
        self.assertEqual(result["status"], "owned-by-current-shell")
        self.assertTrue(result["ownedByCurrentShell"])

    def test_reports_other_owner_without_attempting_to_replace_it(self):
        with (
            mock.patch.object(notification_status.shutil, "which", return_value="/usr/bin/busctl"),
            mock.patch.object(
                notification_status.subprocess,
                "run",
                return_value=mock.Mock(returncode=0, stdout="PID=4321\nComm=notification-daemon\n", stderr=""),
            ),
        ):
            result = notification_status.inspect_notification_owner(1234)
        self.assertEqual(result["status"], "owned-by-other-process")
        self.assertEqual(result["ownerPid"], 4321)
        self.assertIn("not stopped or replaced", result["reason"])

    def test_reports_unowned_notification_name(self):
        with (
            mock.patch.object(notification_status.shutil, "which", return_value="/usr/bin/busctl"),
            mock.patch.object(
                notification_status.subprocess,
                "run",
                return_value=mock.Mock(returncode=1, stdout="", stderr="name has no owner"),
            ),
        ):
            result = notification_status.inspect_notification_owner(1234)
        self.assertEqual(result["status"], "unowned")
        self.assertFalse(result["registered"])

    def test_bus_connection_failure_is_not_misreported_as_unowned(self):
        with (
            mock.patch.object(notification_status.shutil, "which", return_value="/usr/bin/busctl"),
            mock.patch.object(
                notification_status.subprocess,
                "run",
                return_value=mock.Mock(returncode=1, stdout="", stderr="Failed to connect to bus: No medium found"),
            ),
        ):
            result = notification_status.inspect_notification_owner(1234)
        self.assertFalse(result["available"])
        self.assertEqual(result["status"], "unavailable")
        self.assertIn("Failed to connect", result["reason"])

    def test_missing_busctl_is_reported_as_unavailable(self):
        with mock.patch.object(notification_status.shutil, "which", return_value=None):
            result = notification_status.inspect_notification_owner(1234)
        self.assertFalse(result["available"])
        self.assertEqual(result["status"], "unavailable")

    def test_timeout_is_reported_without_raising(self):
        with (
            mock.patch.object(notification_status.shutil, "which", return_value="/usr/bin/busctl"),
            mock.patch.object(
                notification_status.subprocess,
                "run",
                side_effect=subprocess.TimeoutExpired("busctl", 3),
            ),
        ):
            result = notification_status.inspect_notification_owner(1234)
        self.assertFalse(result["available"])
        self.assertIn("Timed out", result["reason"])

    def test_invalid_shell_pid_is_rejected(self):
        with self.assertRaises(ValueError):
            notification_status.inspect_notification_owner(0)


if __name__ == "__main__":
    unittest.main()
