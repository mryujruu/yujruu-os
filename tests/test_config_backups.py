import json
import os
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from core.system import config_backups


class ConfigBackupTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.home = self.root / "home"
        self.home.mkdir()
        self.source = self.home / ".config" / "sample"
        self.source.mkdir(parents=True)
        (self.source / "settings.ini").write_text("theme=dark\n", encoding="utf-8")
        self.backup_dir = self.root / "state" / "backups" / "config"
        self.state_dir = self.root / "state"

    def _patch_paths(self):
        return mock.patch.multiple(
            config_backups,
            HOME=self.home.resolve(),
            BACKUP_DIR=self.backup_dir,
            STATE_DIR=self.state_dir,
        )

    def test_create_backup_writes_private_archive_and_manifest(self):
        with self._patch_paths():
            result = config_backups.create_backup(self.source)
        archive = Path(result["archive"])
        manifest = json.loads(Path(result["manifest"]).read_text(encoding="utf-8"))
        self.assertTrue(archive.is_file())
        self.assertEqual(archive.stat().st_mode & 0o777, 0o600)
        self.assertEqual(manifest["fileCount"], 1)
        self.assertEqual(manifest["files"][0]["path"], "settings.ini")

    def test_manifest_write_failure_removes_archive_and_temporary_files(self):
        with self._patch_paths():
            real_link = os.link
            calls = 0
            def fail_manifest_link(source, target, **kwargs):
                nonlocal calls
                calls += 1
                if calls == 2:
                    raise OSError("manifest install failed")
                return real_link(source, target, **kwargs)
            with mock.patch.object(config_backups.os, "link", side_effect=fail_manifest_link):
                with self.assertRaisesRegex(OSError, "manifest install failed"):
                    config_backups.create_backup(self.source)
            self.assertEqual(list(self.backup_dir.glob("*.tar.gz")), [])
            self.assertEqual(list(self.backup_dir.glob("*.tmp")), [])

    def test_backup_rejects_path_outside_home(self):
        outside = self.root / "outside"
        outside.mkdir()
        with self._patch_paths(), self.assertRaises(config_backups.BackupError):
            config_backups.create_backup(outside)

    def test_backup_rejects_home_itself(self):
        with self._patch_paths(), self.assertRaises(config_backups.BackupError):
            config_backups.create_backup(self.home)

    def test_list_backups_ignores_invalid_manifests(self):
        with self._patch_paths():
            self.backup_dir.mkdir(parents=True)
            invalid_manifests = {
                "malformed.tar.gz.json": "{",
                "array.tar.gz.json": "[]",
                "null.tar.gz.json": "null",
                "string.tar.gz.json": '"not-a-manifest"',
                "number.tar.gz.json": "42",
                "missing-fields.tar.gz.json": json.dumps({
                    "schemaVersion": 1,
                    "archive": "missing-fields.tar.gz",
                }),
                "negative-count.tar.gz.json": json.dumps({
                    "schemaVersion": 1,
                    "name": "invalid",
                    "createdAt": "20261226",
                    "archive": "negative-count.tar.gz",
                    "fileCount": -1,
                    "totalBytes": 0,
                }),
            }
            for filename, content in invalid_manifests.items():
                (self.backup_dir / filename).write_text(content, encoding="utf-8")

            self.assertEqual(config_backups.list_backups(), [])

    def test_list_backups_rejects_manifest_archive_path_traversal(self):
        with self._patch_paths():
            self.backup_dir.mkdir(parents=True)
            outside = self.root / "outside.tar.gz"
            outside.write_bytes(b"not a backup")
            manifest = {
                "schemaVersion": 1,
                "name": "invalid",
                "createdAt": "20261226",
                "archive": "../outside.tar.gz",
                "fileCount": 1,
                "totalBytes": 1,
            }
            (self.backup_dir / "escape.tar.gz.json").write_text(json.dumps(manifest), encoding="utf-8")
            self.assertEqual(config_backups.list_backups(), [])

    def test_restore_stages_files_without_touching_live_source(self):
        with self._patch_paths():
            result = config_backups.create_backup(self.source)
            staged = config_backups.stage_restore(result["archive"])
        restored = Path(staged["stagingDirectory"]) / "settings.ini"
        self.assertEqual(restored.read_text(encoding="utf-8"), "theme=dark\n")
        self.assertEqual((self.source / "settings.ini").read_text(encoding="utf-8"), "theme=dark\n")
        self.assertEqual(staged["status"], "staged-for-review")

    def test_restore_rejects_archive_outside_managed_directory(self):
        external = self.root / "external.tar.gz"
        external.write_bytes(b"not an archive")
        with self._patch_paths(), self.assertRaises(config_backups.BackupError):
            config_backups.stage_restore(external)

    def test_restore_rejects_path_traversal_archive(self):
        with self._patch_paths():
            self.backup_dir.mkdir(parents=True)
            archive = self.backup_dir / "malicious.tar.gz"
            with tarfile.open(archive, "w:gz") as bundle:
                info = tarfile.TarInfo("../escape")
                info.size = 1
                import io
                bundle.addfile(info, io.BytesIO(b"x"))
            with self.assertRaises(config_backups.BackupError):
                config_backups.stage_restore(archive)
            self.assertFalse((self.root / "escape").exists())

    def test_backup_name_is_sanitized_and_empty_name_rejected(self):
        self.assertEqual(config_backups._safe_name("my backup!?"), "mybackup")
        with self.assertRaises(config_backups.BackupError):
            config_backups._safe_name("...")

    def test_symlink_files_are_not_followed(self):
        target = self.home / "secret.txt"
        target.write_text("private", encoding="utf-8")
        (self.source / "linked-secret").symlink_to(target)
        with self._patch_paths():
            result = config_backups.create_backup(self.source)
            with tarfile.open(result["archive"], "r:gz") as bundle:
                self.assertEqual(bundle.getnames(), ["settings.ini"])

    def test_apply_restore_requires_explicit_confirmation(self):
        with self._patch_paths(), self.assertRaises(config_backups.BackupError):
            config_backups.apply_staged_restore(self.root, self.source, confirmed=False)

    def test_apply_restore_merges_files_and_creates_pre_restore_backup(self):
        target = self.home / ".config" / "target"
        target.mkdir(parents=True)
        (target / "settings.ini").write_text("theme=light\n", encoding="utf-8")
        with self._patch_paths():
            result = config_backups.create_backup(self.source)
            staged = config_backups.stage_restore(result["archive"])
            applied = config_backups.apply_staged_restore(staged["stagingDirectory"], target, confirmed=True)
        self.assertEqual((target / "settings.ini").read_text(encoding="utf-8"), "theme=dark\n")
        self.assertEqual(applied["status"], "restored")
        self.assertEqual(applied["restoredFiles"], 1)
        self.assertIsNotNone(applied["preRestoreBackup"])
        self.assertTrue(Path(applied["preRestoreBackup"]["archive"]).is_file())

    def test_apply_restore_rejects_destination_outside_home(self):
        outside = self.root / "outside"
        outside.mkdir()
        with self._patch_paths(), self.assertRaises(config_backups.BackupError):
            config_backups.apply_staged_restore(self.root, outside, confirmed=True)

    def test_apply_restore_rejects_unmanaged_staging_directory(self):
        with self._patch_paths(), self.assertRaises(config_backups.BackupError):
            config_backups.apply_staged_restore(self.root, self.source, confirmed=True)


if __name__ == "__main__":
    unittest.main()
