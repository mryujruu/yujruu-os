import tempfile
import unittest
from pathlib import Path
from unittest import mock

from core import performance, services_monitor
from core.integrations import desktop_layouts
from core.launcher import custom_lists
from core.system import config_backups, experience_modes, recovery
from core.theme import presets
from core.wallpaper import wallpaper


class StateEncodingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.invalid = self.root / "invalid.json"
        self.invalid.write_bytes(b"\xff")

    def tearDown(self):
        self.temp.cleanup()

    def test_experience_mode_reports_invalid_utf8(self):
        with mock.patch.object(experience_modes, "STATE_FILE", self.invalid):
            with self.assertRaises(experience_modes.ExperienceModeError):
                experience_modes._load_state()

    def test_performance_baseline_reports_invalid_utf8(self):
        with mock.patch.object(performance, "BASELINE_FILE", self.invalid):
            with self.assertRaises(performance.PerformanceError):
                performance.compare({"cpu": 10})

    def test_wallpaper_state_uses_safe_default_for_invalid_utf8(self):
        self.assertEqual(wallpaper.load_json(self.invalid, {"default": True}), {"default": True})

    def test_launcher_lists_report_invalid_utf8(self):
        with mock.patch.object(custom_lists, "DATA_FILE", self.invalid):
            with self.assertRaisesRegex(ValueError, "Could not read launcher lists"):
                custom_lists.load_data()

    def test_desktop_layout_reports_invalid_utf8(self):
        with mock.patch.object(desktop_layouts, "config_path", return_value=self.invalid):
            with self.assertRaises(desktop_layouts.LayoutError):
                desktop_layouts.load_state()

    def test_custom_theme_file_reports_invalid_utf8(self):
        with self.assertRaisesRegex(ValueError, "Could not read custom themes"):
            presets.load_presets(self.invalid)

    def test_service_inventory_uses_safe_default_for_invalid_utf8(self):
        with mock.patch.object(services_monitor, "DATABASE_PATH", self.invalid):
            self.assertEqual(services_monitor.load_database(), {"services": {}})

    def test_launcher_lists_reject_boolean_schema_version(self):
        self.invalid.write_text('{"version":true,"lists":[],"last_mode":"cosmic","last_state":{}}', encoding="utf-8")
        with mock.patch.object(custom_lists, "DATA_FILE", self.invalid):
            with self.assertRaisesRegex(ValueError, "Unsupported launcher list data version"):
                custom_lists.load_data()

    def test_desktop_layout_rejects_boolean_schema_version(self):
        self.invalid.write_text('{"version":true}', encoding="utf-8")
        with mock.patch.object(desktop_layouts, "config_path", return_value=self.invalid):
            with self.assertRaises(desktop_layouts.LayoutError):
                desktop_layouts.load_state()

    def test_performance_rejects_boolean_schema_version(self):
        self.invalid.write_text('{"schemaVersion":true,"metrics":{"cpu":1}}', encoding="utf-8")
        with mock.patch.object(performance, "BASELINE_FILE", self.invalid):
            with self.assertRaises(performance.PerformanceError):
                performance.compare({"cpu": 2})

    def test_theme_presets_reject_boolean_schema_version(self):
        self.invalid.write_text('{"version":true,"themes":[]}', encoding="utf-8")
        with self.assertRaises(ValueError):
            presets.load_presets(self.invalid)

    def test_recovery_rejects_boolean_manifest_schema_version(self):
        archive = self.root / "backup.tar.gz"
        manifest = archive.with_suffix(archive.suffix + ".json")
        manifest.write_text('{"schemaVersion":true,"archive":"backup.tar.gz","files":[],"source":"~/.config/test"}', encoding="utf-8")
        with self.assertRaises(recovery.RecoveryError):
            recovery._manifest_for(archive)

    def test_backup_listing_ignores_boolean_manifest_schema_version(self):
        backup_dir = self.root / "backups"
        backup_dir.mkdir()
        (backup_dir / "backup.tar.gz").write_bytes(b"archive")
        (backup_dir / "backup.tar.gz.json").write_text(
            '{"schemaVersion":true,"archive":"backup.tar.gz","name":"Backup","createdAt":"now","fileCount":0,"totalBytes":0}',
            encoding="utf-8",
        )
        with mock.patch.object(config_backups, "BACKUP_DIR", backup_dir):
            self.assertEqual(config_backups.list_backups(), [])

    def test_recovery_manifest_reports_invalid_utf8(self):
        archive = self.root / "backup.tar.gz"
        manifest = archive.with_suffix(archive.suffix + ".json")
        manifest.write_bytes(b"\xff")
        with self.assertRaises(recovery.RecoveryError):
            recovery._manifest_for(archive)


if __name__ == "__main__":
    unittest.main()
