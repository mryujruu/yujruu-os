import tempfile
import unittest
from pathlib import Path
from unittest import mock
from datetime import datetime, timedelta, timezone

from core.wallpaper import scheduler, library


class WallpaperSchedulerTests(unittest.TestCase):
    def test_scheduler_does_nothing_when_not_due(self):
        with mock.patch.object(scheduler.library, "schedule_due", return_value=False):
            result = scheduler.run_once()
        self.assertEqual(result, {"status": "not-due"})

    def test_scheduler_rotates_to_next_existing_playlist_item(self):
        with tempfile.TemporaryDirectory() as directory:
            first = Path(directory) / "first.png"
            second = Path(directory) / "second.png"
            first.write_bytes(b"first")
            second.write_bytes(b"second")
            playlist = {"id": "playlist-1", "items": [str(first), str(second)]}
            data = {
                "schedule": {"playlistId": "playlist-1"},
                "playlists": [playlist],
            }
            with (
                mock.patch.object(scheduler.library, "load_library", return_value=data),
                mock.patch.object(scheduler.library, "schedule_due", return_value=True),
                mock.patch.object(scheduler.wallpaper, "load_state", return_value={"currentWallpaper": str(first)}),
                mock.patch.object(scheduler.wallpaper, "apply_wallpaper", return_value=True) as apply,
                mock.patch.object(scheduler.library, "set_pending_wallpaper") as set_pending,
                mock.patch.object(scheduler.library, "mark_schedule_applied") as mark,
            ):
                result = scheduler.run_once()
            self.assertEqual(result, {"status": "applied", "wallpaper": str(second)})
            set_pending.assert_called_once_with(str(second))
            apply.assert_called_once_with(str(second), update_colors=True)
            mark.assert_called_once()

    def test_scheduler_skips_rotation_during_active_preview(self):
        with mock.patch.object(scheduler.wallpaper, "load_preview", return_value={"active": True}), mock.patch.object(scheduler.library, "schedule_due") as due:
            result = scheduler.run_once()
        self.assertEqual(result, {"status": "preview-active"})
        due.assert_not_called()

    def test_scheduler_recovers_after_wallpaper_applied_before_schedule_mark(self):
        with tempfile.TemporaryDirectory() as directory:
            image = Path(directory) / "next.png"
            image.write_bytes(b"image")
            data = {"schedule": {"playlistId": "p", "pendingWallpaper": str(image)}, "playlists": [{"id": "p", "items": [str(image)]}]}
            with (
                mock.patch.object(scheduler.library, "load_library", return_value=data),
                mock.patch.object(scheduler.library, "schedule_due", return_value=True),
                mock.patch.object(scheduler.wallpaper, "load_preview", return_value=None),
                mock.patch.object(scheduler.wallpaper, "load_state", return_value={"currentWallpaper": str(image)}),
                mock.patch.object(scheduler.wallpaper, "apply_wallpaper") as apply,
                mock.patch.object(scheduler.library, "mark_schedule_applied") as mark,
                mock.patch.object(scheduler.library, "set_pending_wallpaper") as set_pending,
            ):
                result = scheduler.run_once()
            self.assertEqual(result, {"status": "applied", "wallpaper": str(image), "recovered": True})
            apply.assert_not_called()
            set_pending.assert_not_called()
            mark.assert_called_once()

    def test_scheduler_retries_pending_wallpaper_after_crash_before_apply(self):
        with tempfile.TemporaryDirectory() as directory:
            first = Path(directory) / "first.png"
            second = Path(directory) / "second.png"
            first.write_bytes(b"first")
            second.write_bytes(b"second")
            data = {"schedule": {"playlistId": "p", "pendingWallpaper": str(second)}, "playlists": [{"id": "p", "items": [str(first), str(second)]}]}
            with (
                mock.patch.object(scheduler.library, "load_library", return_value=data),
                mock.patch.object(scheduler.library, "schedule_due", return_value=True),
                mock.patch.object(scheduler.wallpaper, "load_preview", return_value=None),
                mock.patch.object(scheduler.wallpaper, "load_state", return_value={"currentWallpaper": str(first)}),
                mock.patch.object(scheduler.wallpaper, "apply_wallpaper", return_value=True) as apply,
                mock.patch.object(scheduler.library, "mark_schedule_applied") as mark,
                mock.patch.object(scheduler.library, "set_pending_wallpaper") as set_pending,
            ):
                result = scheduler.run_once()
            self.assertEqual(result, {"status": "applied", "wallpaper": str(second)})
            apply.assert_called_once_with(str(second), update_colors=True)
            set_pending.assert_not_called()
            mark.assert_called_once()

    def test_scheduler_does_not_advance_schedule_when_apply_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            image = Path(directory) / "one.png"
            image.write_bytes(b"image")
            data = {"schedule": {"playlistId": "p"}, "playlists": [{"id": "p", "items": [str(image)]}]}
            with (
                mock.patch.object(scheduler.library, "load_library", return_value=data),
                mock.patch.object(scheduler.library, "schedule_due", return_value=True),
                mock.patch.object(scheduler.wallpaper, "load_state", return_value={"currentWallpaper": None}),
                mock.patch.object(scheduler.wallpaper, "apply_wallpaper", return_value=False),
                mock.patch.object(scheduler.library, "set_pending_wallpaper"),
                mock.patch.object(scheduler.library, "mark_schedule_applied") as mark,
            ):
                result = scheduler.run_once()
            self.assertEqual(result["status"], "apply-failed")
            mark.assert_not_called()


if __name__ == "__main__":
    unittest.main()
