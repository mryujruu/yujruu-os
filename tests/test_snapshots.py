import os
import unittest
from pathlib import Path
from unittest import mock

from core.system import snapshots


class SnapshotTests(unittest.TestCase):
    def test_filesystem_info_reports_btrfs(self):
        with (
            mock.patch.object(snapshots.shutil, "which", return_value="/usr/bin/findmnt"),
            mock.patch.object(snapshots, "_run", return_value=(0, "btrfs /dev/sda2 /", "")),
        ):
            result = snapshots.filesystem_info("/")
        self.assertTrue(result["supportsBtrfsSnapshots"])
        self.assertEqual(result["mountpoint"], "/")

    def test_filesystem_info_handles_missing_findmnt(self):
        with mock.patch.object(snapshots.shutil, "which", return_value=None):
            self.assertFalse(snapshots.filesystem_info()["available"])

    def test_list_snapshots_reports_missing_snapper(self):
        with mock.patch.object(snapshots.shutil, "which", return_value=None):
            result = snapshots.list_snapshots()
        self.assertEqual(result["status"], "unavailable")

    def test_create_requires_root(self):
        with mock.patch.object(snapshots.os, "geteuid", return_value=1000), self.assertRaises(snapshots.SnapshotError):
            snapshots.create_snapshot("before update")

    def test_create_validates_description_and_type(self):
        with (
            mock.patch.object(snapshots.os, "geteuid", return_value=0),
            mock.patch.object(snapshots.shutil, "which", return_value="/usr/bin/snapper"),
            mock.patch.object(snapshots, "_run", return_value=(0, "7", "")) as run,
            self.assertRaises(snapshots.SnapshotError),
        ):
            snapshots.create_snapshot("invalid\ndescription")
        run.assert_not_called()

    def test_post_snapshot_requires_pre_number(self):
        with (
            mock.patch.object(snapshots.os, "geteuid", return_value=0),
            mock.patch.object(snapshots.shutil, "which", return_value="/usr/bin/snapper"),
            mock.patch.object(snapshots, "_run") as run,
            self.assertRaises(snapshots.SnapshotError),
        ):
            snapshots.create_snapshot("after update", snapshot_type="post")
        run.assert_not_called()

    def test_create_snapshot_uses_argument_array_and_returns_number(self):
        with (
            mock.patch.object(snapshots.os, "geteuid", return_value=0),
            mock.patch.object(snapshots.shutil, "which", return_value="/usr/bin/snapper"),
            mock.patch.object(snapshots, "_run", return_value=(0, "42", "")) as run,
        ):
            result = snapshots.create_snapshot("before update")
        self.assertEqual(result["number"], 42)
        self.assertEqual(run.call_args.args[0], ["snapper", "-c", "root", "create", "--type", "single", "--description", "before update", "--print-number"])


    def test_rollback_requires_exact_confirmation(self):
        with (
            mock.patch.object(snapshots.os, "geteuid", return_value=0),
            mock.patch.object(snapshots, "filesystem_info", return_value={"available": True, "supportsBtrfsSnapshots": True}),
            mock.patch.object(snapshots.shutil, "which", return_value="/usr/bin/snapper"),
            mock.patch.object(snapshots, "_run") as run,
            self.assertRaises(snapshots.SnapshotError),
        ):
            snapshots.rollback_snapshot(7, "yes")
        run.assert_not_called()

    def test_rollback_is_restricted_to_root_configuration(self):
        with (
            mock.patch.object(snapshots.os, "geteuid", return_value=0),
            mock.patch.object(snapshots, "_run") as run,
            self.assertRaisesRegex(snapshots.SnapshotError, "restricted to the root"),
        ):
            snapshots.rollback_snapshot(7, "ROLLBACK ROOT SNAPSHOT 7", config="home")
        run.assert_not_called()

    def test_post_snapshot_rejects_boolean_pre_number(self):
        with (
            mock.patch.object(snapshots.os, "geteuid", return_value=0),
            mock.patch.object(snapshots.shutil, "which", return_value="/usr/bin/snapper"),
            mock.patch.object(snapshots, "_run") as run,
            self.assertRaises(snapshots.SnapshotError),
        ):
            snapshots.create_snapshot("after update", snapshot_type="post", pre_number=True)
        run.assert_not_called()

    def test_rollback_refuses_non_btrfs_root(self):
        with (
            mock.patch.object(snapshots.os, "geteuid", return_value=0),
            mock.patch.object(snapshots, "filesystem_info", return_value={"available": True, "supportsBtrfsSnapshots": False}),
            self.assertRaises(snapshots.SnapshotError),
        ):
            snapshots.rollback_snapshot(7, "ROLLBACK ROOT SNAPSHOT 7")

    def test_rollback_checks_snapshot_and_never_reboots(self):
        with (
            mock.patch.object(snapshots.os, "geteuid", return_value=0),
            mock.patch.object(snapshots, "filesystem_info", return_value={"available": True, "supportsBtrfsSnapshots": True}),
            mock.patch.object(snapshots.shutil, "which", return_value="/usr/bin/snapper"),
            mock.patch.object(snapshots, "_run", side_effect=[
                (0, "number\n-------\n7\n8", ""),
                (0, "rollback prepared", ""),
            ]) as run,
        ):
            result = snapshots.rollback_snapshot(7, "ROLLBACK ROOT SNAPSHOT 7")
        self.assertTrue(result["requested"])
        self.assertEqual(run.call_args_list[1].args[0], ["snapper", "-c", "root", "rollback", "7"])


    def test_cli_entrypoint_is_after_rollback_implementation(self):
        source = Path(snapshots.__file__).read_text(encoding="utf-8")
        self.assertLess(source.index("def rollback_snapshot"), source.index('if __name__ == "__main__":'))


if __name__ == "__main__":
    unittest.main()
