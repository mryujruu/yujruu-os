import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from apps.launcher import category_manager


class LauncherCategoryTests(unittest.TestCase):
    def test_reads_categories_from_launcher_planets_file(self):
        self.assertEqual(
            category_manager.allowed_categories(),
            {"Development", "Internet", "Gaming", "Media", "System", "Other"},
        )

    def test_category_store_uses_xdg_config_home(self):
        result = category_manager.config_path({"XDG_CONFIG_HOME": "/tmp/yujruu-config"})
        self.assertEqual(result, Path("/tmp/yujruu-config/yujruu-os/app_categories.json"))

    def test_category_store_defaults_to_user_config_when_xdg_path_is_relative(self):
        with mock.patch.object(category_manager.Path, "home", return_value=Path("/home/tester")):
            result = category_manager.config_path({"XDG_CONFIG_HOME": "relative-config"})
        self.assertEqual(result, Path("/home/tester/.config/yujruu-os/app_categories.json"))

    def test_assignments_are_written_with_private_directory_and_file_modes(self):
        import stat
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "config" / "yujruu-os" / "app_categories.json"
            with mock.patch.object(category_manager, "CONFIG", target):
                category_manager.write_assignments({"firefox.desktop": "Internet"})
            self.assertEqual(stat.S_IMODE(target.parent.stat().st_mode), 0o700)
            self.assertEqual(stat.S_IMODE(target.stat().st_mode), 0o600)
            self.assertEqual(json.loads(target.read_text(encoding="utf-8")), {"firefox.desktop": "Internet"})

    def test_reads_legacy_packaged_assignments_when_user_config_is_missing(self):
        with tempfile.TemporaryDirectory() as directory:
            user_config = Path(directory) / "user" / "app_categories.json"
            legacy_config = Path(directory) / "legacy" / "app_categories.json"
            legacy_config.parent.mkdir()
            legacy_config.write_text(json.dumps({"firefox.desktop": "Internet"}), encoding="utf-8")
            with (
                mock.patch.object(category_manager, "CONFIG", user_config),
                mock.patch.object(category_manager, "LEGACY_CONFIG", legacy_config),
            ):
                self.assertEqual(
                    category_manager.read_assignments(),
                    {"firefox.desktop": "Internet"},
                )

    def test_user_assignments_take_precedence_over_legacy_packaged_assignments(self):
        with tempfile.TemporaryDirectory() as directory:
            user_config = Path(directory) / "user" / "app_categories.json"
            legacy_config = Path(directory) / "legacy" / "app_categories.json"
            user_config.parent.mkdir()
            legacy_config.parent.mkdir()
            user_config.write_text(json.dumps({"firefox.desktop": "Media"}), encoding="utf-8")
            legacy_config.write_text(json.dumps({"firefox.desktop": "Internet"}), encoding="utf-8")
            with (
                mock.patch.object(category_manager, "CONFIG", user_config),
                mock.patch.object(category_manager, "LEGACY_CONFIG", legacy_config),
            ):
                self.assertEqual(
                    category_manager.read_assignments(),
                    {"firefox.desktop": "Media"},
                )

    def test_rejects_malformed_category_definitions(self):
        with tempfile.TemporaryDirectory() as directory:
            planets = Path(directory) / "planets.json"
            planets.write_text(json.dumps({"planets": [{"id": "missing-name"}]}), encoding="utf-8")
            with mock.patch.object(category_manager, "PLANETS", planets):
                with self.assertRaises(ValueError):
                    category_manager.allowed_categories()

    def test_rejects_unknown_category_before_writing(self):
        with (
            mock.patch.object(category_manager, "allowed_categories", return_value={"Development"}),
            mock.patch.object(category_manager, "read_assignments") as read_assignments,
            mock.patch.object(category_manager, "write_assignments") as write_assignments,
            mock.patch("sys.argv", ["category_manager.py", "set", "app.desktop", "Unknown"]),
        ):
            self.assertEqual(category_manager.main(), 1)
            read_assignments.assert_not_called()
            write_assignments.assert_not_called()


if __name__ == "__main__":
    unittest.main()
