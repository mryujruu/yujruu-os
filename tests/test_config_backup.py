import hashlib
import json
import tarfile
import tempfile
import unittest
from pathlib import Path

from core.system import config_backup


class ConfigBackupTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.config = self.root / "config"
        self.backups = self.root / "backups"
        self.config.mkdir()
        (self.config / "appearance.json").write_text('{"theme":"dark"}', encoding="utf-8")
        nested = self.config / "nested"
        nested.mkdir()
        (nested / "settings.json").write_text('{"scale":1}', encoding="utf-8")

    def tearDown(self):
        self.temporary.cleanup()

    def test_create_verify_and_restore_round_trip(self):
        created = config_backup.create_backup(self.config, self.backups)
        archive = Path(created["path"])
        self.assertEqual(created["fileCount"], 2)
        self.assertTrue(config_backup.verify_backup(archive)["valid"])

        (self.config / "appearance.json").write_text('{"theme":"light"}', encoding="utf-8")
        result = config_backup.restore_backup(archive, self.config)
        self.assertEqual(result["restoredFiles"], 2)
        self.assertEqual((self.config / "appearance.json").read_text(), '{"theme":"dark"}')
        self.assertEqual((self.config / "nested/settings.json").read_text(), '{"scale":1}')

    def test_backup_skips_symlinks(self):
        outside = self.root / "outside.txt"
        outside.write_text("private", encoding="utf-8")
        (self.config / "linked.txt").symlink_to(outside)
        created = config_backup.create_backup(self.config, self.backups)
        self.assertEqual(created["fileCount"], 2)
        with tarfile.open(created["path"], "r:gz") as archive:
            self.assertNotIn("config/linked.txt", archive.getnames())

    def test_rejects_path_traversal_before_restore(self):
        archive_path = self.root / "malicious.tar.gz"
        payload = b"escape"
        manifest = {"version": 1, "createdAt": 1, "files": [{
            "path": "../escaped.txt",
            "sha256": hashlib.sha256(payload).hexdigest(),
            "size": len(payload),
            "mode": 0o600,
        }]}
        import io
        with tarfile.open(archive_path, "w:gz") as archive:
            data = json.dumps(manifest).encode()
            info = tarfile.TarInfo("manifest.json")
            info.size = len(data)
            archive.addfile(info, io.BytesIO(data))
            member = tarfile.TarInfo("config/../escaped.txt")
            member.size = len(payload)
            archive.addfile(member, io.BytesIO(payload))
        with self.assertRaises(config_backup.BackupError):
            config_backup.restore_backup(archive_path, self.config)
        self.assertFalse((self.root / "escaped.txt").exists())

    def test_rejects_modified_member(self):
        created = config_backup.create_backup(self.config, self.backups)
        archive_path = Path(created["path"])
        replacement = self.root / "replacement.tar.gz"
        import io
        with tarfile.open(archive_path, "r:gz") as source, tarfile.open(replacement, "w:gz") as target:
            for member in source.getmembers():
                stream = source.extractfile(member) if member.isfile() else None
                if member.name == "config/appearance.json":
                    data = b'{"theme":"tampered"}'
                    info = tarfile.TarInfo(member.name)
                    info.size = len(data)
                    target.addfile(info, io.BytesIO(data))
                elif stream is not None:
                    target.addfile(member, stream)
                else:
                    target.addfile(member)
        with self.assertRaises(config_backup.BackupError):
            config_backup.verify_backup(replacement)

    def test_rejects_symlink_destination(self):
        created = config_backup.create_backup(self.config, self.backups)
        target = self.root / "target"
        target.mkdir()
        outside = self.root / "outside"
        outside.mkdir()
        (target / "nested").symlink_to(outside, target_is_directory=True)
        with self.assertRaises(config_backup.BackupError):
            config_backup.restore_backup(created["path"], target)


if __name__ == "__main__":
    unittest.main()
