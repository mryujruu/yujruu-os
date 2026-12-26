import tempfile
import unittest
from pathlib import Path
from unittest import mock

from core.launcher import app_scanner


class AppScannerTests(unittest.TestCase):
    def write_desktop(self, path, name="Example App", extra=""):
        path.write_text(
            "[Desktop Entry]\n"
            "Type=Application\n"
            f"Name={name}\n"
            "Exec=/usr/bin/example %U\n"
            "Categories=Utility;\n"
            + extra,
            encoding="utf-8",
        )

    def test_exec_binary_handles_env_assignments_and_field_codes(self):
        self.assertEqual(app_scanner.get_exec_binary("env FOO=bar /usr/bin/foot %U"), "foot")
        self.assertEqual(app_scanner.get_exec_binary("/usr/bin/firefox %u"), "firefox")
        self.assertEqual(app_scanner.get_exec_binary('"unterminated'), "")

    def test_desktop_entry_rejects_hidden_and_nodisplay(self):
        with tempfile.TemporaryDirectory() as temporary:
            hidden = Path(temporary) / "hidden.desktop"
            self.write_desktop(hidden, extra="Hidden=true\n")
            self.assertIsNone(app_scanner.read_desktop_file(hidden))
            hidden.write_text(
                "[Desktop Entry]\nType=Application\nName=Hidden\nExec=example\nNoDisplay=yes\n",
                encoding="utf-8",
            )
            self.assertIsNone(app_scanner.read_desktop_file(hidden))

    def test_user_hidden_entry_masks_system_entry_with_same_id(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            user = root / "user"
            system = root / "system"
            user.mkdir()
            system.mkdir()
            (user / "example.desktop").write_text(
                "[Desktop Entry]\nType=Application\nName=Example\nHidden=true\n",
                encoding="utf-8",
            )
            self.write_desktop(system / "example.desktop")
            with (
                mock.patch.object(app_scanner, "APP_DIRS", [user, system]),
                mock.patch.object(app_scanner, "shutil", app_scanner.shutil),
            ):
                result = app_scanner.discover_apps()
            self.assertFalse(any(app["id"] == "example" for app in result))

    def test_user_entry_takes_precedence_over_system_duplicate(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            user = root / "user"
            system = root / "system"
            user.mkdir()
            system.mkdir()
            self.write_desktop(user / "example.desktop", "User Example")
            self.write_desktop(system / "example.desktop", "System Example")
            with mock.patch.object(app_scanner, "APP_DIRS", [user, system]):
                result = app_scanner.discover_apps()
            example = next(app for app in result if app["id"] == "example")
            self.assertEqual(example["name"], "User Example")

    def test_launch_requires_known_app_and_uses_canonical_id(self):
        known = [{"id": "Firefox.desktop", "name": "Firefox"}]
        with (
            mock.patch.object(app_scanner.shutil, "which", return_value="/usr/bin/gtk-launch"),
            mock.patch.object(app_scanner, "discover_apps", return_value=known),
            mock.patch.object(app_scanner.subprocess, "run", return_value=mock.Mock(returncode=0)) as runner,
        ):
            self.assertTrue(app_scanner.launch_app("firefox.desktop"))
        self.assertEqual(runner.call_args.args[0], ["gtk-launch", "Firefox.desktop"])
        self.assertEqual(runner.call_args.kwargs["timeout"], 10)

    def test_launch_rejects_unknown_app_and_handles_timeout(self):
        with (
            mock.patch.object(app_scanner.shutil, "which", return_value="/usr/bin/gtk-launch"),
            mock.patch.object(app_scanner, "discover_apps", return_value=[]),
            mock.patch.object(app_scanner.subprocess, "run") as runner,
        ):
            self.assertFalse(app_scanner.launch_app("not-installed.desktop"))
            runner.assert_not_called()
        with (
            mock.patch.object(app_scanner.shutil, "which", return_value="/usr/bin/gtk-launch"),
            mock.patch.object(app_scanner, "discover_apps", return_value=[{"id": "known.desktop"}]),
            mock.patch.object(app_scanner.subprocess, "run", side_effect=__import__("subprocess").TimeoutExpired("gtk-launch", 10)),
        ):
            self.assertFalse(app_scanner.launch_app("known.desktop"))


if __name__ == "__main__":
    unittest.main()
