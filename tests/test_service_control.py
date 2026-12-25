import subprocess
import unittest
from unittest import mock

from core import service_control


class ServiceControlValidationTests(unittest.TestCase):
    def test_accepts_systemd_service_unit_names(self):
        for name in ("cups.service", "avahi-daemon.service", "getty@tty1.service"):
            with self.subTest(name=name):
                service_control.validate_service_name(name)

    def test_rejects_invalid_service_names(self):
        for name in ("cups", "../cups.service", "cups.service;id", "", None, 256 * "a"):
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    service_control.validate_service_name(name)

    def test_only_optional_unprotected_services_are_controllable(self):
        services = {
            "allowed.service": {"category": "Optional", "protected": False},
            "essential.service": {"category": "Essential", "protected": False},
            "protected.service": {"category": "Optional", "protected": True},
        }
        self.assertEqual(
            service_control.get_service_info("allowed.service", services),
            services["allowed.service"],
        )
        for name in ("essential.service", "protected.service"):
            with self.subTest(name=name):
                with self.assertRaises(PermissionError):
                    service_control.get_service_info(name, services)

    def test_unknown_service_is_rejected(self):
        with self.assertRaises(ValueError):
            service_control.get_service_info("unknown.service", {})

    def test_invalid_action_never_runs_systemctl(self):
        with mock.patch.object(service_control.subprocess, "run") as run:
            with self.assertRaises(ValueError):
                service_control.control_service("restart", "cups.service")
        run.assert_not_called()

    def test_control_uses_argument_vector_and_checks_allowlist(self):
        with (
            mock.patch.object(
                service_control, "load_database",
                return_value={"cups.service": {"category": "Optional", "protected": False}},
            ),
            mock.patch.object(service_control, "verify_service_exists") as verify,
            mock.patch.object(service_control.subprocess, "run") as run,
        ):
            run.return_value = subprocess.CompletedProcess(
                args=["systemctl", "stop", "cups.service"],
                returncode=0,
                stdout="",
                stderr="",
            )
            service_control.control_service("stop", "cups.service")

        verify.assert_called_once_with("cups.service")
        self.assertEqual(
            run.call_args.args[0],
            [service_control.SYSTEMCTL, "stop", "cups.service"],
        )
        self.assertNotIn("shell", run.call_args.kwargs)

    def test_protected_service_never_reaches_systemctl(self):
        with (
            mock.patch.object(
                service_control, "load_database",
                return_value={"sshd.service": {"category": "Essential", "protected": True}},
            ),
            mock.patch.object(service_control, "verify_service_exists") as verify,
            mock.patch.object(service_control.subprocess, "run") as run,
        ):
            with self.assertRaises(PermissionError):
                service_control.control_service("stop", "sshd.service")
        verify.assert_not_called()
        run.assert_not_called()

    def test_systemctl_failure_is_reported(self):
        with (
            mock.patch.object(
                service_control, "load_database",
                return_value={"cups.service": {"category": "Optional", "protected": False}},
            ),
            mock.patch.object(service_control, "verify_service_exists"),
            mock.patch.object(service_control.subprocess, "run") as run,
        ):
            run.return_value = subprocess.CompletedProcess(
                args=["systemctl", "start", "cups.service"],
                returncode=1,
                stdout="",
                stderr="permission denied",
            )
            with self.assertRaisesRegex(RuntimeError, "permission denied"):
                service_control.control_service("start", "cups.service")


if __name__ == "__main__":
    unittest.main()
