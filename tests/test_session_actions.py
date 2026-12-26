import subprocess
import unittest
from unittest import mock

from core.integrations import session_actions


class SessionActionTests(unittest.TestCase):
    def test_capabilities_require_session_id_for_session_scoped_actions(self):
        with mock.patch.object(session_actions.shutil, "which", side_effect=lambda name: "/usr/bin/" + name):
            result = session_actions.capabilities({"XDG_SESSION_ID": ""})
        self.assertFalse(result["lock"])
        self.assertFalse(result["logout"])
        self.assertTrue(result["suspend"])
        self.assertTrue(result["reboot"])
        self.assertTrue(result["shutdown"])

    def test_capabilities_report_missing_commands(self):
        with mock.patch.object(session_actions.shutil, "which", return_value=None):
            result = session_actions.capabilities({"XDG_SESSION_ID": "3"})
        self.assertFalse(any(result[key] for key in ("lock", "logout", "suspend", "reboot", "shutdown")))

    def test_lock_uses_current_session_id_and_argument_array(self):
        completed = subprocess.CompletedProcess(["loginctl"], 0, "", "")
        with mock.patch.object(session_actions.shutil, "which", return_value="/usr/bin/loginctl"):
            runner = mock.Mock(return_value=completed)
            result = session_actions.run_action("lock", environ={"XDG_SESSION_ID": "7"}, runner=runner)
        self.assertEqual(result, {"action": "lock", "status": "requested"})
        self.assertEqual(runner.call_args.args[0], ["/usr/bin/loginctl", "lock-session", "7"])
        self.assertEqual(runner.call_args.kwargs["timeout"], 8)

    def test_logout_uses_only_the_current_session(self):
        completed = subprocess.CompletedProcess(["loginctl"], 0, "", "")
        with mock.patch.object(session_actions.shutil, "which", return_value="/usr/bin/loginctl"):
            runner = mock.Mock(return_value=completed)
            session_actions.run_action("logout", environ={"XDG_SESSION_ID": "3"}, runner=runner)
        self.assertEqual(runner.call_args.args[0], ["/usr/bin/loginctl", "terminate-session", "3"])

    def test_power_actions_are_allowlisted(self):
        completed = subprocess.CompletedProcess(["systemctl"], 0, "", "")
        for action, operation in (("suspend", "suspend"), ("reboot", "reboot"), ("shutdown", "poweroff")):
            with self.subTest(action=action), mock.patch.object(session_actions.shutil, "which", return_value="/usr/bin/systemctl"):
                runner = mock.Mock(return_value=completed)
                session_actions.run_action(action, environ={}, runner=runner)
                self.assertEqual(runner.call_args.args[0], ["/usr/bin/systemctl", operation])

    def test_invalid_action_is_rejected_before_running(self):
        runner = mock.Mock()
        with self.assertRaises(ValueError):
            session_actions.run_action("arbitrary-command", environ={}, runner=runner)
        runner.assert_not_called()

    def test_lock_requires_valid_current_session_id(self):
        with mock.patch.object(session_actions.shutil, "which", return_value="/usr/bin/loginctl"):
            for session_id in ("", "../1", "1;reboot"):
                with self.subTest(session_id=session_id), self.assertRaises(session_actions.SessionActionError):
                    session_actions.run_action("lock", environ={"XDG_SESSION_ID": session_id})

    def test_command_failure_is_reported(self):
        failed = subprocess.CompletedProcess(["systemctl"], 1, "", "Access denied")
        with mock.patch.object(session_actions.shutil, "which", return_value="/usr/bin/systemctl"):
            with self.assertRaisesRegex(session_actions.SessionActionError, "Access denied"):
                session_actions.run_action("reboot", environ={}, runner=mock.Mock(return_value=failed))

    def test_command_timeout_is_reported(self):
        with mock.patch.object(session_actions.shutil, "which", return_value="/usr/bin/systemctl"):
            with self.assertRaisesRegex(session_actions.SessionActionError, "timed out"):
                session_actions.run_action("suspend", environ={}, runner=mock.Mock(side_effect=subprocess.TimeoutExpired("systemctl", 8)))


if __name__ == "__main__":
    unittest.main()
