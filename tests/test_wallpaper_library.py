import json
import tempfile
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

    def test_library_file_is_private_and_atomic(self):
        import stat
        library.create_collection("Private", self.path)
        self.assertEqual(stat.S_IMODE(self.path.stat().st_mode), 0o600)
        self.assertEqual(list(self.path.parent.glob("*.tmp")), [])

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
        with mock.patch.object(library.urllib.request, "urlopen", return_value=response) as open_url:
            results = library.search_wallhaven("mountains")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["purity"], "sfw")
        self.assertIn("purity=100", open_url.call_args.args[0].full_url)

    def test_wallhaven_rejects_untrusted_image_hosts(self):
        with self.assertRaises(ValueError):
            library.download_wallhaven_image("https://example.com/image.jpg", Path(self.temp.name))

    def test_wallhaven_rejects_empty_search(self):
        with self.assertRaises(ValueError):
            library.search_wallhaven("  ")


if __name__ == "__main__":
    unittest.main()
