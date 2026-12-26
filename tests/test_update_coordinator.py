import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from core.system import update_coordinator


class UpdateCoordinatorTests(unittest.TestCase):
    def test_preflight_rejects_missing_pacman(self):
        with mock.patch.object(update_coordinator.shutil, "which", return_value=None):
            result = update_coordinator.preflight()
        self.assertFalse(result["ready"])
        self.assertIn("pacman", result["reason"])

    def test_preflight_requires_btrfs(self):
        with (
            mock.patch.object(update_coordinator.shutil, "which", return_value="/usr/bin/tool"),
            mock.patch.object(update_coordinator, "filesystem_info", return_value={"available": True, "supportsBtrfsSnapshots": False}),
        ):
            result = update_coordinator.preflight()
        self.assertFalse(result["ready"])
        self.assertIn("Btrfs", result["reason"])


    def test_preflight_reports_authorization_and_terminal_capabilities(self):
        with (
            mock.patch.object(update_coordinator.shutil, "which", side_effect=lambda name: f"/usr/bin/{name}"),
            mock.patch.object(update_coordinator, "filesystem_info", return_value={"available": True, "supportsBtrfsSnapshots": True}),
            mock.patch.object(update_coordinator.os.path, "exists", return_value=True),
        ):
            result = update_coordinator.preflight()
        self.assertTrue(result["ready"])
        self.assertTrue(result["authorizationAvailable"])
        self.assertTrue(result["terminalAvailable"])

    def test_run_update_requires_root_and_confirmation(self):
        with mock.patch.object(update_coordinator.os, "geteuid", return_value=1000), self.assertRaises(update_coordinator.UpdateError):
            update_coordinator.run_update(confirmed=True)
        with mock.patch.object(update_coordinator, "_is_root", return_value=True), self.assertRaises(update_coordinator.UpdateError):
            update_coordinator.run_update(confirmed=False)

    def test_update_lock_rejects_file_owned_by_another_user(self):
        import stat
        from types import SimpleNamespace
        with tempfile.TemporaryDirectory() as temporary, mock.patch.object(update_coordinator, "UPDATE_STATE_DIR", Path(temporary)):
            fake_info = SimpleNamespace(st_mode=stat.S_IFREG | 0o600, st_uid=os.geteuid() + 1)
            with mock.patch.object(update_coordinator.os, "fstat", return_value=fake_info):
                with self.assertRaisesRegex(update_coordinator.UpdateError, "owned by the effective user"):
                    with update_coordinator._exclusive_update_lock():
                        self.fail("An unowned update lock must not be accepted")

    def test_update_lock_keeps_journal_directory_readable(self):
        import stat
        with tempfile.TemporaryDirectory() as temporary, mock.patch.object(update_coordinator, "UPDATE_STATE_DIR", Path(temporary)):
            with update_coordinator._exclusive_update_lock():
                directory = Path(temporary) / "updates"
                lock_file = directory / "transaction.lock"
                self.assertEqual(stat.S_IMODE(Path(temporary).stat().st_mode), 0o755)
                self.assertEqual(stat.S_IMODE(directory.stat().st_mode), 0o755)
                self.assertEqual(stat.S_IMODE(lock_file.stat().st_mode), 0o600)

    def test_invalid_utf8_journal_is_reported_as_corrupt(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "updates"
            directory.mkdir()
            (directory / "last-transaction.json").write_bytes(b"\xff")
            result = update_coordinator.last_transaction(Path(temporary))
            self.assertEqual(result, {"available": True, "status": "journal-corrupt"})

    def test_exclusive_update_lock_rejects_concurrent_transaction(self):
        with tempfile.TemporaryDirectory() as temporary, mock.patch.object(update_coordinator, "UPDATE_STATE_DIR", Path(temporary)):
            with update_coordinator._exclusive_update_lock():
                with self.assertRaisesRegex(update_coordinator.UpdateError, "already running"):
                    with update_coordinator._exclusive_update_lock():
                        pass

    def test_update_creates_pre_and_post_snapshots_and_journal(self):
        with tempfile.TemporaryDirectory() as temporary:
            state = Path(temporary)
            with (
                mock.patch.object(update_coordinator, "_is_root", return_value=True),
                mock.patch.object(update_coordinator, "preflight", return_value={"ready": True, "filesystem": {"filesystem": "btrfs"}}),
                mock.patch.object(update_coordinator, "create_snapshot", side_effect=[
                    {"number": 11}, {"number": 12},
                ]) as snapshot,
                mock.patch.object(update_coordinator.subprocess, "run", return_value=subprocess.CompletedProcess(["pacman"], 0)),
                mock.patch.object(update_coordinator, "UPDATE_STATE_DIR", state),
            ):
                result = update_coordinator.run_update(confirmed=True)
            self.assertEqual(snapshot.call_count, 2)
            self.assertEqual(result["transaction"]["status"], "completed")
            self.assertEqual(result["transaction"]["preSnapshot"], 11)
            self.assertEqual(result["transaction"]["postSnapshot"], 12)
            journal = Path(result["journal"])
            self.assertTrue(journal.is_file())
            self.assertEqual(journal.stat().st_mode & 0o777, 0o644)
            self.assertEqual(journal.parent.stat().st_mode & 0o777, 0o755)
            self.assertEqual(state.stat().st_mode & 0o777, 0o755)

    def test_update_timeout_is_recorded_and_post_snapshot_attempted(self):
        with tempfile.TemporaryDirectory() as temporary:
            with (
                mock.patch.object(update_coordinator, "_is_root", return_value=True),
                mock.patch.object(update_coordinator, "preflight", return_value={"ready": True, "filesystem": {}}),
                mock.patch.object(update_coordinator, "create_snapshot", side_effect=[{"number": 1}, {"number": 2}]) as snapshot,
                mock.patch.object(update_coordinator.subprocess, "run", side_effect=subprocess.TimeoutExpired(["pacman"], 3600)),
                mock.patch.object(update_coordinator, "UPDATE_STATE_DIR", Path(temporary)),
            ):
                result = update_coordinator.run_update(confirmed=True)
            self.assertEqual(result["transaction"]["status"], "interrupted-timeout")
            self.assertEqual(snapshot.call_count, 2)

    def test_running_journal_is_reported_as_interrupted_after_restart(self):
        import json
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "updates"
            directory.mkdir()
            (directory / "last-transaction.json").write_text(json.dumps({"schemaVersion": 1, "status": "running", "preSnapshot": 9}), encoding="utf-8")
            result = update_coordinator.last_transaction(Path(temporary))
        self.assertEqual(result["transaction"]["status"], "interrupted-or-power-loss")
        self.assertTrue(result["transaction"]["recoveryRequired"])

    def test_valid_json_with_invalid_journal_shape_is_reported_corrupt(self):
        import json
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "updates"
            directory.mkdir()
            (directory / "last-transaction.json").write_text(json.dumps(["not", "an", "object"]), encoding="utf-8")
            result = update_coordinator.last_transaction(Path(temporary))
        self.assertEqual(result, {"available": True, "status": "journal-corrupt"})

    def test_update_journal_with_non_string_status_is_reported_corrupt(self):
        import json
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "updates"
            directory.mkdir()
            (directory / "last-transaction.json").write_text(
                json.dumps({"schemaVersion": 1, "status": ["running"]}),
                encoding="utf-8",
            )
            result = update_coordinator.last_transaction(Path(temporary))
        self.assertEqual(result, {"available": True, "status": "journal-corrupt"})

    def test_keyboard_interrupt_is_recorded(self):
        with tempfile.TemporaryDirectory() as temporary:
            with (
                mock.patch.object(update_coordinator, "_is_root", return_value=True),
                mock.patch.object(update_coordinator, "preflight", return_value={"ready": True, "filesystem": {}}),
                mock.patch.object(update_coordinator, "create_snapshot", side_effect=[{"number": 1}, {"number": 2}]),
                mock.patch.object(update_coordinator.subprocess, "run", side_effect=KeyboardInterrupt),
                mock.patch.object(update_coordinator, "UPDATE_STATE_DIR", Path(temporary)),
            ):
                result = update_coordinator.run_update(confirmed=True)
        self.assertEqual(result["transaction"]["status"], "interrupted-by-user")

    def test_pre_snapshot_failure_prevents_package_manager(self):
        with tempfile.TemporaryDirectory() as temporary:
            with (
                mock.patch.object(update_coordinator, "_is_root", return_value=True),
                mock.patch.object(update_coordinator, "UPDATE_STATE_DIR", Path(temporary)),
                mock.patch.object(update_coordinator, "preflight", return_value={"ready": True, "filesystem": {}}),
                mock.patch.object(update_coordinator, "create_snapshot", side_effect=update_coordinator.SnapshotError("snapper failed")),
                mock.patch.object(update_coordinator.subprocess, "run") as package_manager,
                self.assertRaises(update_coordinator.UpdateError),
            ):
                update_coordinator.run_update(confirmed=True)
        package_manager.assert_not_called()


if __name__ == "__main__":
    unittest.main()
