import unittest
from unittest import mock

from core import service_control


class ServiceControlSafetyTests(unittest.TestCase):
    def test_rejects_malformed_service_names(self):
        for name in ("", "ssh.service; reboot", "../ssh.service", "ssh", "bad name.service"):
            with self.subTest(name=name):
                with self.assertRaises(ValueError):
                    service_control.validate_service_name(name)

    def test_allows_only_optional_unprotected_services(self):
        allowed = {"ssh.service": {"category": "Optional", "protected": False}}
        self.assertIs(
            service_control.get_service_info("ssh.service", allowed),
            allowed["ssh.service"],
        )
        for name, info in (
            ("systemd-resolved.service", {"category": "Essential", "protected": True}),
            ("bluetooth.service", {"category": "Optional", "protected": True}),
            ("cups.service", {"category": "System", "protected": False}),
        ):
            with self.subTest(name=name):
                with self.assertRaises(PermissionError):
                    service_control.get_service_info(name, {name: info})

    def test_unknown_services_are_rejected(self):
        with self.assertRaises(ValueError):
            service_control.get_service_info("unknown.service", {})

    def test_only_start_and_stop_actions_are_accepted(self):
        with mock.patch.object(service_control, "load_database") as load_database:
            with self.assertRaises(ValueError):
                service_control.control_service("restart", "ssh.service")
            load_database.assert_not_called()

    def test_service_command_uses_argument_array_and_timeout(self):
        database = {"ssh.service": {"category": "Optional", "protected": False}}
        completed = mock.Mock(returncode=0, stdout="", stderr="")
        with (
            mock.patch.object(service_control, "load_database", return_value=database),
            mock.patch.object(service_control, "verify_service_exists"),
            mock.patch.object(service_control.subprocess, "run", return_value=completed) as run,
            mock.patch("builtins.print"),
        ):
            service_control.control_service("stop", "ssh.service")
        run.assert_called_once()
        args, kwargs = run.call_args
        self.assertEqual(args[0], [service_control.SYSTEMCTL, "stop", "ssh.service"])
        self.assertEqual(kwargs["timeout"], 20)
        self.assertFalse(kwargs["check"])


if __name__ == "__main__":
    unittest.main()
