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
            mock.patch("sys.argv", ["category_manager.py", "app.desktop", "Unknown"]),
        ):
            self.assertEqual(category_manager.main(), 1)
            read_assignments.assert_not_called()
            write_assignments.assert_not_called()


    def test_config_path_uses_absolute_xdg_config_home(self):
        with mock.patch.dict("os.environ", {"XDG_CONFIG_HOME": "/tmp/user-config"}):
            self.assertEqual(
                category_manager.config_path(),
                Path("/tmp/user-config/yujruu-os/launcher/app_categories.json"),
            )

    def test_config_path_ignores_relative_xdg_override(self):
        with mock.patch.dict("os.environ", {"XDG_CONFIG_HOME": "relative-config"}):
            self.assertEqual(
                category_manager.config_path(),
                Path.home() / ".config" / "yujruu-os" / "launcher" / "app_categories.json",
            )

    def test_user_config_overrides_legacy_packaged_defaults(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            user_config = root / "user" / "app_categories.json"
            legacy = root / "legacy" / "app_categories.json"
            user_config.parent.mkdir()
            legacy.parent.mkdir()
            user_config.write_text(json.dumps({"firefox.desktop": "Internet"}), encoding="utf-8")
            legacy.write_text(json.dumps({"firefox.desktop": "Other"}), encoding="utf-8")
            with (
                mock.patch.object(category_manager, "CONFIG", user_config),
                mock.patch.object(category_manager, "LEGACY_CONFIG", legacy),
            ):
                self.assertEqual(category_manager.read_assignments()["firefox.desktop"], "Internet")

    def test_legacy_assignments_are_read_when_user_config_is_missing(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            legacy = root / "legacy.json"
            legacy.write_text(json.dumps({"foot.desktop": "System"}), encoding="utf-8")
            with (
                mock.patch.object(category_manager, "CONFIG", root / "missing.json"),
                mock.patch.object(category_manager, "LEGACY_CONFIG", legacy),
            ):
                self.assertEqual(category_manager.read_assignments(), {"foot.desktop": "System"})

    def test_user_assignments_are_written_with_private_permissions(self):
        with tempfile.TemporaryDirectory() as directory:
            config = Path(directory) / "launcher" / "app_categories.json"
            with mock.patch.object(category_manager, "CONFIG", config):
                category_manager.write_assignments({"foot.desktop": "System"})
            self.assertEqual(config.stat().st_mode & 0o777, 0o600)
            self.assertEqual(json.loads(config.read_text(encoding="utf-8")), {"foot.desktop": "System"})

if __name__ == "__main__":
    unittest.main()
