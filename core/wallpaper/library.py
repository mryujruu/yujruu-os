#!/usr/bin/env python3
"""User-owned wallpaper collections, playlists, rotation policy, and safe online search."""

from __future__ import annotations

import json
import os
import tempfile
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

try:
    from ..paths import DATA_DIR
except ImportError:
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from paths import DATA_DIR

LIBRARY_FILE = DATA_DIR / "wallpaper" / "library.json"
WALLHAVEN_API = "https://wallhaven.cc/api/v1/search"
WALLHAVEN_IMAGE_HOSTS = {"w.wallhaven.cc"}
WALLHAVEN_THUMB_HOSTS = {"th.wallhaven.cc"}
MAX_DOWNLOAD_BYTES = 25 * 1024 * 1024

DEFAULT_DATA: dict[str, Any] = {
    "version": 1,
    "collections": [],
    "playlists": [],
    "schedule": {
        "enabled": False,
        "intervalHours": 24,
        "playlistId": None,
        "lastAppliedAt": None,
        "nextRunAt": None,
    },
    "sources": {
        "wallhaven": {
            "enabled": False,
            "purity": "100",
        }
    },
}


def _copy_default() -> dict[str, Any]:
    return json.loads(json.dumps(DEFAULT_DATA))


def _valid_timestamp(value: Any) -> bool:
    if value is None:
        return True
    if not isinstance(value, str):
        return False
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.tzinfo is not None and parsed.utcoffset() is not None
    except ValueError:
        return False


def load_library(path: Path | None = None) -> dict[str, Any]:
    target = path or LIBRARY_FILE
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return _copy_default()
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(f"Could not read wallpaper library: {error}") from error

    if not isinstance(data, dict) or data.get("version") != 1:
        raise ValueError("Unsupported wallpaper library format")

    for key, expected in (("collections", list), ("playlists", list), ("schedule", dict), ("sources", dict)):
        if not isinstance(data.get(key), expected):
            raise ValueError(f"Wallpaper library field {key!r} is invalid")

    for collection in data["collections"]:
        if not isinstance(collection, dict):
            raise ValueError("Collection entries must be objects")
        if not isinstance(collection.get("id"), str) or not collection["id"].strip():
            raise ValueError("Collection ID is invalid")
        if not isinstance(collection.get("name"), str) or not collection["name"].strip():
            raise ValueError("Collection name is invalid")
        if not isinstance(collection.get("items"), list):
            raise ValueError("Collection items must be an array")
        if any(not isinstance(item, str) or not item.strip() for item in collection["items"]):
            raise ValueError("Collection contains an invalid wallpaper path")

    for playlist in data["playlists"]:
        if not isinstance(playlist, dict):
            raise ValueError("Playlist entries must be objects")
        if not isinstance(playlist.get("id"), str) or not playlist["id"].strip():
            raise ValueError("Playlist ID is invalid")
        if not isinstance(playlist.get("name"), str) or not playlist["name"].strip():
            raise ValueError("Playlist name is invalid")
        if not isinstance(playlist.get("items"), list):
            raise ValueError("Playlist items must be an array")
        if any(not isinstance(item, str) or not item.strip() for item in playlist["items"]):
            raise ValueError("Playlist contains an invalid wallpaper path")

    schedule = data["schedule"]
    if not isinstance(schedule.get("enabled"), bool):
        raise ValueError("Schedule enabled flag is invalid")
    interval = schedule.get("intervalHours")
    if isinstance(interval, bool) or not isinstance(interval, int) or not 1 <= interval <= 168:
        raise ValueError("Schedule interval must be between 1 and 168 hours")
    if not _valid_timestamp(schedule.get("lastAppliedAt")) or not _valid_timestamp(schedule.get("nextRunAt")):
        raise ValueError("Schedule timestamps must be valid timezone-aware ISO 8601 values")

    playlist_id = schedule.get("playlistId")
    if playlist_id is not None and (not isinstance(playlist_id, str) or not playlist_id.strip()):
        raise ValueError("Schedule playlist ID is invalid")
    if schedule["enabled"]:
        if not playlist_id or not schedule.get("nextRunAt"):
            raise ValueError("An enabled schedule requires a playlist and next-run timestamp")
        scheduled_playlist = next((item for item in data["playlists"] if item["id"] == playlist_id), None)
        if scheduled_playlist is None or not scheduled_playlist["items"]:
            raise ValueError("An enabled schedule must reference a non-empty existing playlist")

    wallhaven = data["sources"].get("wallhaven")
    if wallhaven is not None:
        if not isinstance(wallhaven, dict):
            raise ValueError("Wallhaven source settings are invalid")
        if "enabled" in wallhaven and not isinstance(wallhaven["enabled"], bool):
            raise ValueError("Wallhaven enabled flag is invalid")

    return data


def save_library(data: dict[str, Any], path: Path | None = None) -> None:
    target = path or LIBRARY_FILE
    if not isinstance(data, dict) or data.get("version") != 1:
        raise ValueError("Refusing to save an invalid wallpaper library")
    target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, temporary = tempfile.mkstemp(prefix=".wallpaper-library.", suffix=".tmp", dir=target.parent, text=True)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            os.fchmod(stream.fileno(), 0o600)
            json.dump(data, stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, target)
        directory_fd = os.open(target.parent, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def _clean_name(name: str) -> str:
    if not isinstance(name, str):
        raise ValueError("Name must be text")
    value = name.strip()
    if not value or len(value) > 64:
        raise ValueError("Name must contain between 1 and 64 characters")
    if any(ord(char) < 32 for char in value):
        raise ValueError("Name contains unsupported control characters")
    return value


def _find_entry(entries: list[dict[str, Any]], entry_id: str) -> dict[str, Any]:
    for entry in entries:
        if entry["id"] == entry_id:
            return entry
    raise ValueError("Wallpaper collection or playlist was not found")


def create_collection(name: str, path: Path | None = None) -> dict[str, Any]:
    data = load_library(path)
    clean = _clean_name(name)
    if any(item["name"].casefold() == clean.casefold() for item in data["collections"]):
        raise ValueError("A collection with this name already exists")
    import uuid
    item = {"id": uuid.uuid4().hex[:12], "name": clean, "items": [], "createdAt": datetime.now(timezone.utc).isoformat()}
    data["collections"].append(item)
    save_library(data, path)
    return item


def delete_collection(collection_id: str, path: Path | None = None) -> None:
    data = load_library(path)
    data["collections"] = [item for item in data["collections"] if item["id"] != collection_id]
    save_library(data, path)


def add_to_collection(collection_id: str, wallpaper_path: str, path: Path | None = None) -> dict[str, Any]:
    value = str(Path(wallpaper_path).expanduser().resolve())
    data = load_library(path)
    collection = _find_entry(data["collections"], collection_id)
    if value not in collection["items"]:
        collection["items"].append(value)
    save_library(data, path)
    return collection


def remove_from_collection(collection_id: str, wallpaper_path: str, path: Path | None = None) -> dict[str, Any]:
    value = str(Path(wallpaper_path).expanduser().resolve())
    data = load_library(path)
    collection = _find_entry(data["collections"], collection_id)
    collection["items"] = [item for item in collection["items"] if item != value]
    save_library(data, path)
    return collection


def create_playlist(name: str, items: list[str] | None = None, path: Path | None = None) -> dict[str, Any]:
    data = load_library(path)
    clean = _clean_name(name)
    if any(item["name"].casefold() == clean.casefold() for item in data["playlists"]):
        raise ValueError("A playlist with this name already exists")
    normalized = []
    for item in items or []:
        value = str(Path(item).expanduser().resolve())
        if value not in normalized:
            normalized.append(value)
    import uuid
    playlist = {"id": uuid.uuid4().hex[:12], "name": clean, "items": normalized, "createdAt": datetime.now(timezone.utc).isoformat()}
    data["playlists"].append(playlist)
    save_library(data, path)
    return playlist


def set_playlist_items(playlist_id: str, items: list[str], path: Path | None = None) -> dict[str, Any]:
    if not isinstance(items, list) or any(not isinstance(item, str) or not item.strip() for item in items):
        raise ValueError("Playlist items must be non-empty wallpaper paths")
    normalized = []
    for item in items:
        value = str(Path(item).expanduser().resolve())
        if value not in normalized:
            normalized.append(value)
    data = load_library(path)
    playlist = _find_entry(data["playlists"], playlist_id)
    schedule = data["schedule"]
    if schedule["enabled"] and schedule.get("playlistId") == playlist_id and not normalized:
        raise ValueError("Cannot empty a playlist while wallpaper rotation is enabled")
    playlist["items"] = normalized
    save_library(data, path)
    return playlist


def configure_schedule(enabled: bool, interval_hours: int, playlist_id: str | None, path: Path | None = None) -> dict[str, Any]:
    if not isinstance(enabled, bool):
        raise ValueError("Schedule enabled must be a boolean")
    if isinstance(interval_hours, bool) or not isinstance(interval_hours, int) or not 1 <= interval_hours <= 168:
        raise ValueError("Schedule interval must be between 1 and 168 hours")
    data = load_library(path)
    if enabled and playlist_id is None:
        raise ValueError("Choose a playlist before enabling wallpaper rotation")
    if playlist_id is not None:
        playlist = _find_entry(data["playlists"], playlist_id)
        if enabled and not playlist["items"]:
            raise ValueError("Cannot schedule an empty playlist")
    schedule = data["schedule"]
    schedule["enabled"] = enabled
    schedule["intervalHours"] = interval_hours
    schedule["playlistId"] = playlist_id
    schedule["nextRunAt"] = None
    if enabled:
        schedule["nextRunAt"] = (datetime.now(timezone.utc) + timedelta(hours=interval_hours)).isoformat()
    save_library(data, path)
    return schedule


def schedule_due(now: datetime | None = None, path: Path | None = None) -> bool:
    schedule = load_library(path)["schedule"]
    if not schedule["enabled"] or not schedule.get("nextRunAt"):
        return False
    current = now or datetime.now(timezone.utc)
    due = datetime.fromisoformat(schedule["nextRunAt"].replace("Z", "+00:00"))
    return current >= due


def mark_schedule_applied(now: datetime | None = None, path: Path | None = None) -> dict[str, Any]:
    current = now or datetime.now(timezone.utc)
    data = load_library(path)
    schedule = data["schedule"]
    schedule["lastAppliedAt"] = current.isoformat()
    schedule["nextRunAt"] = (current + timedelta(hours=schedule["intervalHours"])).isoformat() if schedule["enabled"] else None
    save_library(data, path)
    return schedule


def search_wallhaven(query: str, page: int = 1, timeout: int = 12) -> list[dict[str, Any]]:
    if not isinstance(query, str) or not query.strip() or len(query) > 120:
        raise ValueError("Search query must contain between 1 and 120 characters")
    if isinstance(page, bool) or not isinstance(page, int) or not 1 <= page <= 100:
        raise ValueError("Page must be between 1 and 100")
    params = urllib.parse.urlencode({"q": query.strip(), "purity": "100", "page": page, "sorting": "relevance"})
    request = urllib.request.Request(
        f"{WALLHAVEN_API}?{params}",
        headers={"User-Agent": "YujruuOS-WallpaperCenter/1.0", "Accept": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        if response.status != 200:
            raise RuntimeError(f"Wallpaper source returned HTTP {response.status}")
        if urllib.parse.urlparse(response.geturl()).hostname != "wallhaven.cc":
            raise ValueError("Wallpaper source redirected to an untrusted host")
        payload = json.loads(response.read(2 * 1024 * 1024).decode("utf-8"))
    results = []
    for item in payload.get("data", []):
        if not isinstance(item, dict):
            continue
        thumb = item.get("thumbs", {}).get("large")
        image_url = item.get("path")
        if not isinstance(image_url, str) or urllib.parse.urlparse(image_url).scheme != "https":
            continue
        host = urllib.parse.urlparse(image_url).hostname
        if host not in WALLHAVEN_IMAGE_HOSTS:
            continue
        thumb_host = urllib.parse.urlparse(thumb).hostname if isinstance(thumb, str) else None
        if thumb_host not in WALLHAVEN_THUMB_HOSTS:
            thumb = ""
        results.append({
            "id": str(item.get("id", "")),
            "name": f"Wallhaven {item.get('id', '')}",
            "url": image_url,
            "thumbnail": thumb if isinstance(thumb, str) and thumb.startswith("https://") else "",
            "resolution": str(item.get("resolution", "")),
            "source": "Wallhaven",
            "purity": "sfw",
            "attributionUrl": f"https://wallhaven.cc/w/{item.get('id', '')}",
        })
    return results


def download_wallhaven_image(image_url: str, destination: Path, timeout: int = 20) -> Path:
    parsed = urllib.parse.urlparse(image_url)
    if parsed.scheme != "https" or parsed.hostname not in WALLHAVEN_IMAGE_HOSTS:
        raise ValueError("Only verified Wallhaven image URLs can be imported")
    destination.mkdir(parents=True, exist_ok=True, mode=0o700)
    suffix = Path(parsed.path).suffix.lower()
    if suffix not in {".jpg", ".jpeg", ".png", ".webp"}:
        raise ValueError("Unsupported image extension")
    filename = Path(parsed.path).name
    if not filename or filename in {".", ".."}:
        raise ValueError("Invalid image filename")
    target = destination / filename
    request = urllib.request.Request(image_url, headers={"User-Agent": "YujruuOS-WallpaperCenter/1.0"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        if response.status != 200:
            raise RuntimeError(f"Image download returned HTTP {response.status}")
        if urllib.parse.urlparse(response.geturl()).hostname not in WALLHAVEN_IMAGE_HOSTS:
            raise ValueError("Image download redirected to an untrusted host")
        content_type = response.headers.get_content_type()
        if not content_type.startswith("image/"):
            raise ValueError("Wallpaper source did not return an image")
        payload = response.read(MAX_DOWNLOAD_BYTES + 1)
    if len(payload) > MAX_DOWNLOAD_BYTES:
        raise ValueError("Wallpaper image exceeds the 25 MiB import limit")
    fd, temporary = tempfile.mkstemp(prefix=".wallpaper-download.", suffix=suffix, dir=destination)
    try:
        with os.fdopen(fd, "wb") as stream:
            os.fchmod(stream.fileno(), 0o600)
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, target)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return target


def delete_playlist(playlist_id: str, path: Path | None = None) -> None:
    data = load_library(path)
    data["playlists"] = [item for item in data["playlists"] if item["id"] != playlist_id]
    if data["schedule"].get("playlistId") == playlist_id:
        data["schedule"]["enabled"] = False
        data["schedule"]["playlistId"] = None
        data["schedule"]["nextRunAt"] = None
    save_library(data, path)


def set_source_enabled(source_id: str, enabled: bool, path: Path | None = None) -> dict[str, Any]:
    if source_id != "wallhaven":
        raise ValueError("Unknown wallpaper source")
    if not isinstance(enabled, bool):
        raise ValueError("Source enabled flag must be a boolean")
    data = load_library(path)
    data["sources"].setdefault("wallhaven", {"purity": "100"})
    data["sources"]["wallhaven"]["enabled"] = enabled
    data["sources"]["wallhaven"]["purity"] = "100"
    save_library(data, path)
    return data["sources"]["wallhaven"]


def main() -> int:
    import argparse
    import sys

    parser = argparse.ArgumentParser(description="Yujruu Wallpaper Library")
    commands = parser.add_subparsers(dest="command", required=True)

    commands.add_parser("list")

    collection_create = commands.add_parser("collection-create")
    collection_create.add_argument("name")
    collection_delete = commands.add_parser("collection-delete")
    collection_delete.add_argument("collection_id")
    collection_add = commands.add_parser("collection-add")
    collection_add.add_argument("collection_id")
    collection_add.add_argument("wallpaper_path")
    collection_remove = commands.add_parser("collection-remove")
    collection_remove.add_argument("collection_id")
    collection_remove.add_argument("wallpaper_path")

    playlist_create = commands.add_parser("playlist-create")
    playlist_create.add_argument("name")
    playlist_create.add_argument("items", nargs="*")
    playlist_delete = commands.add_parser("playlist-delete")
    playlist_delete.add_argument("playlist_id")
    playlist_set = commands.add_parser("playlist-set")
    playlist_set.add_argument("playlist_id")
    playlist_set.add_argument("items", nargs="*")

    schedule_set = commands.add_parser("schedule-set")
    schedule_set.add_argument("--enabled", action="store_true")
    schedule_set.add_argument("--interval-hours", type=int, default=24)
    schedule_set.add_argument("--playlist-id")
    commands.add_parser("schedule-show")

    source_toggle = commands.add_parser("source-toggle")
    source_toggle.add_argument("source_id", choices=("wallhaven",))
    source_toggle.add_argument("enabled", choices=("on", "off"))

    online_search = commands.add_parser("online-search")
    online_search.add_argument("query")
    online_search.add_argument("--page", type=int, default=1)
    online_import = commands.add_parser("online-import")
    online_import.add_argument("url")
    online_import.add_argument("--directory", default=str(Path.home() / "Pictures" / "Wallpapers"))

    args = parser.parse_args()
    try:
        if args.command == "list":
            result = load_library()
        elif args.command == "collection-create":
            result = create_collection(args.name)
        elif args.command == "collection-delete":
            delete_collection(args.collection_id)
            result = {"deleted": args.collection_id}
        elif args.command == "collection-add":
            result = add_to_collection(args.collection_id, args.wallpaper_path)
        elif args.command == "collection-remove":
            result = remove_from_collection(args.collection_id, args.wallpaper_path)
        elif args.command == "playlist-create":
            result = create_playlist(args.name, args.items)
        elif args.command == "playlist-delete":
            delete_playlist(args.playlist_id)
            result = {"deleted": args.playlist_id}
        elif args.command == "playlist-set":
            result = set_playlist_items(args.playlist_id, args.items)
        elif args.command == "schedule-set":
            result = configure_schedule(args.enabled, args.interval_hours, args.playlist_id)
        elif args.command == "schedule-show":
            result = load_library()["schedule"]
        elif args.command == "source-toggle":
            result = set_source_enabled(args.source_id, args.enabled == "on")
        elif args.command == "online-search":
            source = load_library()["sources"].get("wallhaven", {})
            if source.get("enabled") is not True:
                raise ValueError("Enable the Wallhaven source before searching online")
            result = search_wallhaven(args.query, args.page)
        elif args.command == "online-import":
            source = load_library()["sources"].get("wallhaven", {})
            if source.get("enabled") is not True:
                raise ValueError("Enable the Wallhaven source before importing online images")
            result = {"path": str(download_wallhaven_image(args.url, Path(args.directory).expanduser()))}
        else:
            return 2
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (ValueError, OSError, RuntimeError) as error:
        print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
