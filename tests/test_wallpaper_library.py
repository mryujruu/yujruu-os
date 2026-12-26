import json
import tempfile
import threading
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

from core.wallpaper import library


class WallpaperLibraryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "library.json"

    def tearDown(self):
        self.temp.cleanup()

    def test_collections_round_trip_without_duplicate_items(self):
        collection = library.create_collection("Night skies", self.path)
        first = library.add_to_collection(collection["id"], "/tmp/sky.png", self.path)
        second = library.add_to_collection(collection["id"], "/tmp/sky.png", self.path)
        self.assertEqual(first["items"], second["items"])
        self.assertEqual(len(second["items"]), 1)
        self.assertEqual(library.load_library(self.path)["collections"][0]["name"], "Night skies")

    def test_duplicate_collection_names_are_rejected_case_insensitively(self):
        library.create_collection("Nature", self.path)
        with self.assertRaises(ValueError):
            library.create_collection("nature", self.path)

    def test_playlist_order_is_preserved_and_duplicates_removed(self):
        playlist = library.create_playlist("Evening", ["/tmp/a.png", "/tmp/b.png", "/tmp/a.png"], self.path)
        self.assertEqual(playlist["items"], [str(Path("/tmp/a.png").resolve()), str(Path("/tmp/b.png").resolve())])

    def test_schedule_requires_a_non_empty_existing_playlist(self):
        playlist = library.create_playlist("Empty", [], self.path)
        with self.assertRaises(ValueError):
            library.configure_schedule(True, 24, playlist["id"], self.path)

    def test_schedule_due_and_mark_applied(self):
        playlist = library.create_playlist("Rotate", ["/tmp/a.png"], self.path)
        library.configure_schedule(True, 2, playlist["id"], self.path)
        data = library.load_library(self.path)
        due_at = datetime.fromisoformat(data["schedule"]["nextRunAt"])
        self.assertTrue(library.schedule_due(due_at + timedelta(seconds=1), self.path))
        updated = library.mark_schedule_applied(due_at, self.path)
        self.assertEqual(updated["lastAppliedAt"], due_at.isoformat())
        self.assertFalse(library.schedule_due(due_at - timedelta(minutes=1), self.path))

    def test_scheduled_playlist_cannot_be_emptied(self):
        playlist = library.create_playlist("Scheduled", ["/tmp/a.png"], self.path)
        library.configure_schedule(True, 2, playlist["id"], self.path)

        with self.assertRaisesRegex(ValueError, "Cannot empty"):
            library.set_playlist_items(playlist["id"], [], self.path)

        stored = library.load_library(self.path)
        self.assertEqual(stored["playlists"][0]["items"], [str(Path("/tmp/a.png").resolve())])
        self.assertTrue(stored["schedule"]["enabled"])

    def test_equal_quiet_hours_are_rejected_when_loading_library(self):
        data = library._copy_default()
        data["schedule"]["quietHours"] = {"enabled": True, "start": "09:00", "end": "09:00"}
        self.path.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "must be different"):
            library.load_library(self.path)

    def test_library_lock_serializes_mutations(self):
        acquired = threading.Event()
        started = threading.Event()
        def worker():
            started.set()
            with library._library_lock(self.path): acquired.set()
        with library._library_lock(self.path):
            thread = threading.Thread(target=worker)
            thread.start()
            self.assertTrue(started.wait(1))
            self.assertFalse(acquired.wait(0.05))
        self.assertTrue(acquired.wait(1))
        thread.join(timeout=1)

    def test_naive_schedule_timestamps_are_rejected(self):
        data = library._copy_default()
        data["playlists"] = [{"id": "p", "name": "Rotation", "items": ["/tmp/a.png"]}]
        data["schedule"].update({
            "enabled": True,
            "playlistId": "p",
            "nextRunAt": "2026-12-25T12:00:00",
        })
        self.path.write_text(json.dumps(data), encoding="utf-8")

        with self.assertRaisesRegex(ValueError, "timezone-aware"):
            library.load_library(self.path)

    def test_enabled_schedule_must_reference_existing_playlist(self):
        data = library._copy_default()
        data["schedule"].update({
            "enabled": True,
            "playlistId": "missing",
            "nextRunAt": datetime.now(timezone.utc).isoformat(),
        })
        self.path.write_text(json.dumps(data), encoding="utf-8")

        with self.assertRaisesRegex(ValueError, "non-empty existing playlist"):
            library.load_library(self.path)

    def test_schedule_rejects_out_of_range_interval(self):
        with self.assertRaises(ValueError):
            library.configure_schedule(True, 0, None, self.path)

    def test_transition_policy_is_validated_and_persisted(self):
        value = library.set_transition("wipe", 3.5, self.path)
        self.assertEqual(value, {"type": "wipe", "durationSeconds": 3.5})
        with self.assertRaises(ValueError):
            library.set_transition("unsupported", 2, self.path)
        with self.assertRaises(ValueError):
            library.set_transition("fade", 11, self.path)

    def test_schedule_due_respects_paused_state(self):
        playlist = library.create_playlist("Rotation", ["/tmp/a.png"], self.path)
        library.configure_schedule(True, 1, playlist["id"], self.path)
        library.set_schedule_paused(True, self.path)
        self.assertFalse(library.schedule_due(datetime.now(timezone.utc) + timedelta(hours=2), self.path))

    def test_library_file_is_private_and_atomic(self):
        import stat
        library.create_collection("Private", self.path)
        self.assertEqual(stat.S_IMODE(self.path.stat().st_mode), 0o600)
        self.assertEqual(list(self.path.parent.glob("*.tmp")), [])

    def test_collections_and_playlists_can_be_renamed(self):
        collection = library.create_collection("Old collection", self.path)
        playlist = library.create_playlist("Old playlist", ["/tmp/a.png"], self.path)
        self.assertEqual(library.rename_collection(collection["id"], "New collection", self.path)["name"], "New collection")
        self.assertEqual(library.rename_playlist(playlist["id"], "New playlist", self.path)["name"], "New playlist")

    def test_playlist_items_can_be_reordered_without_losing_entries(self):
        playlist = library.create_playlist("Ordered", ["/tmp/a.png", "/tmp/b.png", "/tmp/c.png"], self.path)
        moved = library.move_playlist_item(playlist["id"], 0, 2, self.path)
        self.assertEqual(moved["items"], [str(Path("/tmp/b.png").resolve()), str(Path("/tmp/c.png").resolve()), str(Path("/tmp/a.png").resolve())])

    def test_favorites_and_missing_wallpaper_repair(self):
        with tempfile.TemporaryDirectory() as directory:
            existing = Path(directory) / "present.png"
            missing = Path(directory) / "missing.png"
            existing.write_bytes(b"image")
            collection = library.create_collection("Saved", self.path)
            library.add_to_collection(collection["id"], str(existing), self.path)
            library.add_to_collection(collection["id"], str(missing), self.path)
            library.set_favorite(str(missing), True, self.path)
            self.assertEqual(len(library.find_missing_wallpapers(self.path)), 1)
            result = library.prune_missing_wallpapers(self.path)
            self.assertEqual(result["removed"], 1)
            saved = library.load_library(self.path)
            self.assertEqual(saved["collections"][0]["items"], [str(existing.resolve())])
            self.assertEqual(saved["favorites"], [])

    def test_reconfiguring_schedule_clears_stale_pending_wallpaper(self):
        playlist = library.create_playlist("Original", ["/tmp/one.png"], self.path)
        library.configure_schedule(True, 2, playlist["id"], self.path)
        library.set_pending_wallpaper("/tmp/one.png", self.path)
        replacement = library.create_playlist("Replacement", ["/tmp/two.png"], self.path)
        schedule = library.configure_schedule(True, 4, replacement["id"], self.path)
        self.assertIsNone(schedule["pendingWallpaper"])
        self.assertEqual(schedule["playlistId"], replacement["id"])

    def test_schedule_pause_preserves_rotation_configuration(self):
        playlist = library.create_playlist("Rotation", ["/tmp/a.png"], self.path)
        library.configure_schedule(True, 6, playlist["id"], self.path)
        paused = library.set_schedule_paused(True, self.path)
        self.assertTrue(paused["enabled"])
        self.assertTrue(paused["paused"])
        self.assertEqual(paused["playlistId"], playlist["id"])
        resumed = library.set_schedule_paused(False, self.path)
        self.assertFalse(resumed["paused"])
        self.assertEqual(resumed["playlistId"], playlist["id"])

    def test_quiet_hours_are_validated_and_persisted(self):
        quiet = library.set_quiet_hours(True, "22:30", "07:15", self.path)
        self.assertEqual(quiet, {"enabled": True, "start": "22:30", "end": "07:15"})
        with self.assertRaises(ValueError):
            library.set_quiet_hours(True, "25:00", "07:15", self.path)

    def test_legacy_library_receives_new_schedule_defaults(self):
        data = library._copy_default()
        data["schedule"].pop("paused")
        data["schedule"].pop("quietHours")
        data.pop("favorites")
        self.path.write_text(json.dumps(data), encoding="utf-8")
        loaded = library.load_library(self.path)
        self.assertFalse(loaded["schedule"]["paused"])
        self.assertEqual(loaded["schedule"]["quietHours"]["start"], "22:00")
        self.assertEqual(loaded["favorites"], [])

    def test_wallhaven_search_uses_safe_filter_and_fixed_api(self):
        response = mock.MagicMock()
        response.status = 200
        response.geturl.return_value = library.WALLHAVEN_API
        response.read.return_value = json.dumps({"data": [{
            "id": "abc123",
            "path": "https://w.wallhaven.cc/full/ab/wallhaven-abc123.jpg",
            "thumbs": {"large": "https://th.wallhaven.cc/large/ab/abc123.jpg"},
            "resolution": "1920x1080",
        }]}).encode()
        response.__enter__.return_value = response
        with mock.patch.object(library, "_open_trusted", return_value=response) as open_url:
            results = library.search_wallhaven("mountains")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["purity"], "sfw")
        self.assertIn("purity=100", open_url.call_args.args[0].full_url)

    def test_wallhaven_redirect_handler_rejects_untrusted_hosts_before_following(self):
        handler = library._TrustedRedirectHandler({"w.wallhaven.cc"})
        request = library.urllib.request.Request("https://w.wallhaven.cc/full/image.jpg")
        with self.assertRaisesRegex(ValueError, "untrusted redirect"):
            handler.redirect_request(
                request, None, 302, "Found", {}, "https://127.0.0.1/private"
            )

    def test_wallhaven_import_does_not_overwrite_target_created_after_check(self):
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory)
            target = destination / "wallhaven-abc123.jpg"
            response = mock.MagicMock()
            response.status = 200
            response.geturl.return_value = "https://w.wallhaven.cc/full/ab/wallhaven-abc123.jpg"
            response.headers.get_content_type.return_value = "image/jpeg"
            response.read.return_value = b"image-bytes"
            response.__enter__.return_value = response
            real_link = library.os.link
            def racing_link(source, target_path, **kwargs):
                Path(target_path).write_bytes(b"other process")
                return real_link(source, target_path, **kwargs)
            with mock.patch.object(library, "_open_trusted", return_value=response), mock.patch.object(library.os, "link", side_effect=racing_link):
                with self.assertRaises(FileExistsError):
                    library.download_wallhaven_image("https://w.wallhaven.cc/full/ab/wallhaven-abc123.jpg", destination, wallhaven_id="abc123")
            self.assertEqual(target.read_bytes(), b"other process")

    def test_wallhaven_rejects_untrusted_image_hosts(self):
        with self.assertRaises(ValueError):
            library.download_wallhaven_image("https://example.com/image.jpg", Path(self.temp.name))

    def test_wallhaven_rejects_empty_search(self):
        with self.assertRaises(ValueError):
            library.search_wallhaven("  ")


if __name__ == "__main__":
    unittest.main()
