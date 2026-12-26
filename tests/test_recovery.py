import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from core.system import config_backups, recovery


class RecoveryWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="yujruu-recovery-test-")
        self.root = Path(self.temp.name)
        self.home = self.root / "home"
        self.home.mkdir()
        self.backups = self.root / "state" / "backups" / "config"
        self.state = self.root / "state"
        self.patches = (
            mock.patch.object(config_backups, "HOME", self.home.resolve()),
            mock.patch.object(config_backups, "BACKUP_DIR", self.backups),
            mock.patch.object(config_backups, "STATE_DIR", self.state),
        )
        for patcher in self.patches:
            patcher.start()

    def tearDown(self):
        for patcher in reversed(self.patches):
            patcher.stop()
        self.temp.cleanup()

    def make_backup(self):
        source = self.home / ".config" / "yujruu-os"
        source.mkdir(parents=True)
        (source / "settings.json").write_text('{"theme":"deep-dark"}', encoding="utf-8")
        return source, config_backups.create_backup(source)

    def test_stage_review_and_apply_restore_with_explicit_confirmation(self):
        source, backup = self.make_backup()
        (source / "settings.json").write_text('{"theme":"paper"}', encoding="utf-8")

        staged = recovery.stage_backup(backup["archive"])
        self.assertEqual(staged["suggestedDestination"], str(source))
        self.assertEqual(staged["fileCount"], 1)

        review = recovery.inspect_conflicts(staged["stagingDirectory"], source)
        self.assertEqual(review["replaceCount"], 1)
        self.assertEqual(review["newCount"], 0)
        self.assertEqual(review["files"][0]["status"], "replace")

        confirmation = (
            f"RESTORE {Path(staged['stagingDirectory']).name} "
            f"TO {source.relative_to(self.home).as_posix()}"
        )
        result = recovery.apply_reviewed_restore(
            staged["stagingDirectory"], source, confirmation
        )

        self.assertEqual(result["status"], "restored")
        self.assertEqual(result["restoredFiles"], 1)
        self.assertEqual(
            (source / "settings.json").read_text(encoding="utf-8"),
            '{"theme":"deep-dark"}',
        )
        self.assertIsNotNone(result["preRestoreBackup"])

    def test_restore_requires_exact_confirmation(self):
        source, backup = self.make_backup()
        staged = recovery.stage_backup(backup["archive"])
        with self.assertRaises(recovery.RecoveryError):
            recovery.apply_reviewed_restore(
                staged["stagingDirectory"], source, "yes"
            )

    def test_manifest_hash_mismatch_is_rejected_before_restore(self):
        _, backup = self.make_backup()
        manifest_path = Path(backup["manifest"])
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["files"][0]["sha256"] = "0" * 64
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

        with self.assertRaisesRegex(recovery.RecoveryError, "integrity check"):
            recovery.stage_backup(backup["archive"])

    def test_restore_destination_outside_home_is_rejected(self):
        source, backup = self.make_backup()
        staged = recovery.stage_backup(backup["archive"])
        outside = self.root / "outside"
        outside.mkdir()
        with self.assertRaisesRegex(recovery.RecoveryError, "inside the current user's home"):
            recovery.inspect_conflicts(staged["stagingDirectory"], outside)


    def test_restore_destination_rejects_parent_traversal(self):
        _, backup = self.make_backup()
        staged = recovery.stage_backup(backup["archive"])
        outside = self.root / "outside"
        outside.mkdir()
        traversal = self.home / ".." / "outside"
        with self.assertRaisesRegex(recovery.RecoveryError, "unsafe path components"):
            recovery.inspect_conflicts(staged["stagingDirectory"], traversal)

    def test_restore_review_rejects_missing_parent_directories(self):
        _, backup = self.make_backup()
        staged = recovery.stage_backup(backup["archive"])
        destination = self.home / "missing-parent" / "restored"
        with self.assertRaisesRegex(recovery.RecoveryError, "parent directory must already exist"):
            recovery.inspect_conflicts(staged["stagingDirectory"], destination)

    def test_restore_allows_a_direct_subdirectory_of_home(self):
        _, backup = self.make_backup()
        staged = recovery.stage_backup(backup["archive"])
        destination = self.home / "restored"
        confirmation = f"RESTORE {Path(staged['stagingDirectory']).name} TO restored"
        result = recovery.apply_reviewed_restore(staged["stagingDirectory"], destination, confirmation)
        self.assertEqual(result["status"], "restored")
        self.assertEqual((destination / "settings.json").read_text(encoding="utf-8"), '{"theme":"deep-dark"}')


if __name__ == "__main__":
    unittest.main()
