import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from core.launcher import app_scanner


class ApplicationScannerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="yujruu-app-scan-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.user_apps = self.root / "user"
        self.system_apps = self.root / "system"
        self.user_apps.mkdir()
        self.system_apps.mkdir()

    @staticmethod
    def desktop(name, extra=""):
        return (
            "[Desktop Entry]\n"
            "Type=Application\n"
            f"Name={name}\n"
            "Exec=/usr/bin/example %U\n"
            "Categories=Utility;\n"
            f"{extra}"
        )

    def test_application_directories_follow_xdg_data_home_and_dirs(self):
        dirs = app_scanner.application_dirs({
            "XDG_DATA_HOME": str(self.root / "custom-data"),
            "XDG_DATA_DIRS": os.pathsep.join([str(self.root / "local"), "relative", str(self.root / "system")]),
        })
        self.assertEqual(dirs, [
            self.root / "custom-data" / "applications",
            self.root / "local" / "applications",
            self.root / "system" / "applications",
        ])

    def test_empty_xdg_data_dirs_uses_standard_system_directories(self):
        dirs = app_scanner.application_dirs({"XDG_DATA_HOME": str(self.root / "data"), "XDG_DATA_DIRS": ""})
        self.assertEqual(dirs[1:], [Path("/usr/local/share/applications"), Path("/usr/share/applications")])

    def test_relative_xdg_data_home_uses_default_user_data_directory(self):
        with mock.patch.object(app_scanner.Path, "home", return_value=self.root):
            dirs = app_scanner.application_dirs({"XDG_DATA_HOME": "relative", "XDG_DATA_DIRS": "/usr/share"})
        self.assertEqual(dirs[0], self.root / ".local/share/applications")

    def test_user_desktop_entry_takes_precedence_over_system_entry(self):
        (self.user_apps / "example.desktop").write_text(self.desktop("User Example"), encoding="utf-8")
        (self.system_apps / "example.desktop").write_text(self.desktop("System Example"), encoding="utf-8")
        with mock.patch.object(app_scanner, "APP_DIRS", [self.user_apps, self.system_apps]):
            apps = app_scanner.discover_apps()
        self.assertEqual(len(apps), 1)
        self.assertEqual(apps[0]["name"], "User Example")

    def test_hidden_user_entry_suppresses_matching_system_application(self):
        (self.user_apps / "example.desktop").write_text(
            self.desktop("Example", "Hidden=true\n"), encoding="utf-8"
        )
        (self.system_apps / "example.desktop").write_text(self.desktop("System Example"), encoding="utf-8")
        with mock.patch.object(app_scanner, "APP_DIRS", [self.user_apps, self.system_apps]):
            self.assertEqual(app_scanner.discover_apps(), [])

    def test_nodisplay_user_entry_suppresses_matching_system_application(self):
        (self.user_apps / "example.desktop").write_text(
            self.desktop("Example", "NoDisplay=true\n"), encoding="utf-8"
        )
        (self.system_apps / "example.desktop").write_text(self.desktop("System Example"), encoding="utf-8")
        with mock.patch.object(app_scanner, "APP_DIRS", [self.user_apps, self.system_apps]):
            self.assertEqual(app_scanner.discover_apps(), [])

    def test_invalid_user_entry_does_not_hide_valid_system_application(self):
        (self.user_apps / "example.desktop").write_text("[Desktop Entry]\nType=Application\n", encoding="utf-8")
        (self.system_apps / "example.desktop").write_text(self.desktop("System Example"), encoding="utf-8")
        with mock.patch.object(app_scanner, "APP_DIRS", [self.user_apps, self.system_apps]):
            apps = app_scanner.discover_apps()
        self.assertEqual([item["name"] for item in apps], ["System Example"])

    def test_exec_binary_handles_env_assignments_unset_options_and_field_codes(self):
        self.assertEqual(
            app_scanner.get_exec_binary("env -u GTK_MODULES FOO=bar /usr/bin/example %U"),
            "example",
        )

    def test_exec_binary_handles_env_long_unset_option(self):
        self.assertEqual(
            app_scanner.get_exec_binary("env --unset=GTK_MODULES /usr/bin/example %F"),
            "example",
        )

    def test_launch_rejects_unknown_application_without_running_gtk_launch(self):
        with mock.patch.object(app_scanner, "APP_DIRS", [self.user_apps, self.system_apps]), \
             mock.patch.object(app_scanner.shutil, "which", return_value="/usr/bin/gtk-launch"), \
             mock.patch.object(app_scanner.subprocess, "run") as run:
            self.assertFalse(app_scanner.launch_app("not-installed"))
            run.assert_not_called()

    def test_launch_uses_argv_and_known_desktop_id(self):
        (self.system_apps / "example.desktop").write_text(self.desktop("Example"), encoding="utf-8")
        completed = mock.Mock(returncode=0)
        with mock.patch.object(app_scanner, "APP_DIRS", [self.user_apps, self.system_apps]), \
             mock.patch.object(app_scanner.shutil, "which", return_value="/usr/bin/gtk-launch"), \
             mock.patch.object(app_scanner.subprocess, "run", return_value=completed) as run:
            self.assertTrue(app_scanner.launch_app("example"))
        self.assertEqual(run.call_args.args[0], ["gtk-launch", "example"])


if __name__ == "__main__":
    unittest.main()
