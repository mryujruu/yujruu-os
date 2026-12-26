#!/usr/bin/env python3
"""User-owned wallpaper collections, playlists, rotation policy, and safe online search."""

from __future__ import annotations

import json
import fcntl
import stat
import os
import tempfile
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from contextlib import contextmanager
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
        "paused": False,
        "intervalHours": 24,
        "playlistId": None,
        "lastAppliedAt": None,
        "nextRunAt": None,
        "pendingWallpaper": None,
        "quietHours": {"enabled": False, "start": "22:00", "end": "08:00"},
    },
    "favorites": [],
    "transition": {"type": "fade", "durationSeconds": 2},
    "sources": {
        "wallhaven": {
            "enabled": False,
            "purity": "100",
        }
    },
}


@contextmanager
def _library_lock(path: Path | None = None):
    target = path or LIBRARY_FILE
    target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(target.parent, 0o700)
    lock_path = target.with_name(target.name + ".lock")
    flags = os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(lock_path, flags, 0o600)
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid():
            raise ValueError("Wallpaper library lock is not a private regular file owned by this user")
        os.fchmod(fd, 0o600)
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        try:
            fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)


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
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise ValueError(f"Could not read wallpaper library: {error}") from error

    if not isinstance(data, dict) or type(data.get("version")) is not int or data.get("version") != 1:
        raise ValueError("Unsupported wallpaper library format")

    for key, expected in (("collections", list), ("playlists", list), ("schedule", dict), ("sources", dict)):
        if not isinstance(data.get(key), expected):
            raise ValueError(f"Wallpaper library field {key!r} is invalid")

    defaults = _copy_default()
    raw_transition = data.get("transition", {})
    if not isinstance(raw_transition, dict):
        raise ValueError("Wallpaper transition settings must be an object")
    data["schedule"] = {**defaults["schedule"], **data["schedule"]}
    data["sources"] = {**defaults["sources"], **data["sources"]}
    data["transition"] = {**defaults["transition"], **raw_transition}
    data.setdefault("favorites", [])
    if not isinstance(data["favorites"], list) or any(not isinstance(item, str) or not item.strip() for item in data["favorites"]):
        raise ValueError("Wallpaper favorites must be an array of non-empty paths")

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
    if not isinstance(schedule.get("enabled"), bool) or not isinstance(schedule.get("paused"), bool):
        raise ValueError("Schedule enabled/paused flags are invalid")
    quiet = schedule.get("quietHours")
    if not isinstance(quiet, dict) or not isinstance(quiet.get("enabled"), bool):
        raise ValueError("Quiet-hours settings are invalid")
    for field in ("start", "end"):
        value = quiet.get(field)
        if not isinstance(value, str) or len(value) != 5 or value[2] != ":":
            raise ValueError("Quiet-hours times must use HH:MM")
        try:
            hour, minute = (int(part) for part in value.split(":"))
        except ValueError as error:
            raise ValueError("Quiet-hours times must use HH:MM") from error
        if not 0 <= hour <= 23 or not 0 <= minute <= 59:
            raise ValueError("Quiet-hours times must use HH:MM")
    if quiet["start"] == quiet["end"]:
        raise ValueError("Quiet-hours start and end times must be different")
    pending_wallpaper = schedule.get("pendingWallpaper")
    if pending_wallpaper is not None and (not isinstance(pending_wallpaper, str) or not pending_wallpaper.strip()):
        raise ValueError("Pending scheduled wallpaper path is invalid")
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

    transition = data["transition"]
    if transition.get("type") not in {"fade", "left", "right", "top", "bottom", "wipe", "wave", "grow", "center", "outer", "any", "random"}:
        raise ValueError("Wallpaper transition type is unsupported")
    duration = transition.get("durationSeconds")
    if isinstance(duration, bool) or not isinstance(duration, (int, float)) or not 0 <= duration <= 10:
        raise ValueError("Wallpaper transition duration must be between 0 and 10 seconds")

    wallhaven = data["sources"].get("wallhaven")
    if wallhaven is not None:
        if not isinstance(wallhaven, dict):
            raise ValueError("Wallhaven source settings are invalid")
        if "enabled" in wallhaven and not isinstance(wallhaven["enabled"], bool):
            raise ValueError("Wallhaven enabled flag is invalid")

    return data


def save_library(data: dict[str, Any], path: Path | None = None) -> None:
    target = path or LIBRARY_FILE
    if not isinstance(data, dict) or type(data.get("version")) is not int or data.get("version") != 1:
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
    before = len(data["collections"])
    data["collections"] = [item for item in data["collections"] if item["id"] != collection_id]
    if len(data["collections"]) == before:
        raise ValueError("Wallpaper collection was not found")
    save_library(data, path)


def rename_collection(collection_id: str, name: str, path: Path | None = None) -> dict[str, Any]:
    data = load_library(path)
    collection = _find_entry(data["collections"], collection_id)
    clean = _clean_name(name)
    if any(item["id"] != collection_id and item["name"].casefold() == clean.casefold() for item in data["collections"]):
        raise ValueError("A collection with this name already exists")
    collection["name"] = clean
    save_library(data, path)
    return collection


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
    schedule["pendingWallpaper"] = None
    schedule["nextRunAt"] = None
    schedule["paused"] = False
    if enabled:
        schedule["nextRunAt"] = (datetime.now(timezone.utc) + timedelta(hours=interval_hours)).isoformat()
    save_library(data, path)
    return schedule


def set_schedule_paused(paused: bool, path: Path | None = None) -> dict[str, Any]:
    if not isinstance(paused, bool):
        raise ValueError("Paused state must be a boolean")
    data = load_library(path)
    schedule = data["schedule"]
    if paused and not schedule["enabled"]:
        raise ValueError("Enable wallpaper rotation before pausing it")
    if not paused and schedule["enabled"] and not schedule.get("nextRunAt"):
        schedule["nextRunAt"] = (datetime.now(timezone.utc) + timedelta(hours=schedule["intervalHours"])).isoformat()
    schedule["paused"] = paused
    save_library(data, path)
    return schedule


def set_quiet_hours(enabled: bool, start: str, end: str, path: Path | None = None) -> dict[str, Any]:
    if not isinstance(enabled, bool):
        raise ValueError("Quiet-hours enabled flag must be a boolean")
    def valid_time(value: str) -> bool:
        if not isinstance(value, str) or len(value) != 5 or value[2] != ":":
            return False
        try:
            hour, minute = (int(part) for part in value.split(":"))
        except ValueError:
            return False
        return 0 <= hour <= 23 and 0 <= minute <= 59
    if not valid_time(start) or not valid_time(end) or start == end:
        raise ValueError("Quiet hours require two different HH:MM times")
    data = load_library(path)
    data["schedule"]["quietHours"] = {"enabled": enabled, "start": start, "end": end}
    save_library(data, path)
    return data["schedule"]["quietHours"]


def _in_quiet_hours(now: datetime, quiet: dict[str, Any]) -> bool:
    if not quiet.get("enabled"):
        return False
    local = now.astimezone().time()
    start_hour, start_minute = (int(part) for part in quiet["start"].split(":"))
    end_hour, end_minute = (int(part) for part in quiet["end"].split(":"))
    start = start_hour * 60 + start_minute
    end = end_hour * 60 + end_minute
    current = local.hour * 60 + local.minute
    if start < end:
        return start <= current < end
    return current >= start or current < end


def schedule_due(now: datetime | None = None, path: Path | None = None) -> bool:
    schedule = load_library(path)["schedule"]
    if not schedule["enabled"] or schedule.get("paused") or not schedule.get("nextRunAt"):
        return False
    current = now or datetime.now(timezone.utc)
    due = datetime.fromisoformat(schedule["nextRunAt"].replace("Z", "+00:00"))
    return current >= due and not _in_quiet_hours(current, schedule["quietHours"])


def mark_schedule_applied(now: datetime | None = None, path: Path | None = None) -> dict[str, Any]:
    current = now or datetime.now(timezone.utc)
    data = load_library(path)
    schedule = data["schedule"]
    schedule["lastAppliedAt"] = current.isoformat()
    schedule["nextRunAt"] = (current + timedelta(hours=schedule["intervalHours"])).isoformat() if schedule["enabled"] else None
    schedule["pendingWallpaper"] = None
    save_library(data, path)
    return schedule


def set_pending_wallpaper(wallpaper_path: str | None, path: Path | None = None) -> dict[str, Any]:
    if wallpaper_path is not None:
        if not isinstance(wallpaper_path, str) or not wallpaper_path.strip():
            raise ValueError("Pending wallpaper path is invalid")
        wallpaper_path = str(Path(wallpaper_path).expanduser().resolve())
    data = load_library(path)
    data["schedule"]["pendingWallpaper"] = wallpaper_path
    save_library(data, path)
    return data["schedule"]


def _trusted_https_url(value: Any, allowed_hosts: set[str]) -> bool:
    if not isinstance(value, str):
        return False
    try:
        parsed = urllib.parse.urlparse(value)
        return (
            parsed.scheme == "https"
            and parsed.hostname in allowed_hosts
            and parsed.port in (None, 443)
            and parsed.username is None
            and parsed.password is None
        )
    except ValueError:
        return False


class _TrustedRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Reject redirects before urllib sends a request to an untrusted host."""

    def __init__(self, allowed_hosts: set[str]) -> None:
        super().__init__()
        self.allowed_hosts = allowed_hosts

    def redirect_request(self, request, fp, code, message, headers, new_url):
        if not _trusted_https_url(new_url, self.allowed_hosts):
            raise ValueError("Wallpaper source attempted an untrusted redirect")
        return super().redirect_request(request, fp, code, message, headers, new_url)


def _open_trusted(request: urllib.request.Request, allowed_hosts: set[str], timeout: int):
    opener = urllib.request.build_opener(_TrustedRedirectHandler(allowed_hosts))
    return opener.open(request, timeout=timeout)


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
    with _open_trusted(request, {"wallhaven.cc"}, timeout) as response:
        if response.status != 200:
            raise RuntimeError(f"Wallpaper source returned HTTP {response.status}")
        if not _trusted_https_url(response.geturl(), {"wallhaven.cc"}):
            raise ValueError("Wallpaper source redirected to an untrusted URL")
        payload = json.loads(response.read(2 * 1024 * 1024).decode("utf-8"))
    if not isinstance(payload, dict) or not isinstance(payload.get("data"), list):
        raise ValueError("Wallpaper source returned an invalid search response")
    results = []
    for item in payload["data"]:
        if not isinstance(item, dict):
            continue
        thumbs = item.get("thumbs")
        thumb = thumbs.get("large") if isinstance(thumbs, dict) else None
        image_url = item.get("path")
        if not _trusted_https_url(image_url, WALLHAVEN_IMAGE_HOSTS):
            continue
        if not _trusted_https_url(thumb, WALLHAVEN_THUMB_HOSTS):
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


def download_wallhaven_image(
    image_url: str,
    destination: Path,
    timeout: int = 20,
    attribution_url: str | None = None,
    wallhaven_id: str | None = None,
) -> Path:
    if not _trusted_https_url(image_url, WALLHAVEN_IMAGE_HOSTS):
        raise ValueError("Only verified Wallhaven image URLs can be imported")
    parsed = urllib.parse.urlparse(image_url)
    destination.mkdir(parents=True, exist_ok=True, mode=0o700)
    suffix = Path(parsed.path).suffix.lower()
    if suffix not in {".jpg", ".jpeg", ".png", ".webp"}:
        raise ValueError("Unsupported image extension")
    filename = Path(parsed.path).name
    if not filename or filename in {".", ".."}:
        raise ValueError("Invalid image filename")
    if wallhaven_id is not None:
        if not isinstance(wallhaven_id, str) or not wallhaven_id.isascii() or not wallhaven_id.isalnum() or len(wallhaven_id) > 24:
            raise ValueError("Invalid Wallhaven image identifier")
    expected_attribution = f"https://wallhaven.cc/w/{wallhaven_id}" if wallhaven_id else None
    if attribution_url is not None:
        if not wallhaven_id or attribution_url != expected_attribution:
            raise ValueError("Wallpaper attribution URL is invalid")
    else:
        attribution_url = expected_attribution

    target = destination / filename
    suffix_number = 2
    while target.exists() or target.with_name(target.name + ".source.json").exists():
        target = destination / f"{Path(filename).stem}-{suffix_number}{suffix}"
        suffix_number += 1

    request = urllib.request.Request(image_url, headers={"User-Agent": "YujruuOS-WallpaperCenter/1.0"})
    with _open_trusted(request, WALLHAVEN_IMAGE_HOSTS, timeout) as response:
        if response.status != 200:
            raise RuntimeError(f"Image download returned HTTP {response.status}")
        if not _trusted_https_url(response.geturl(), WALLHAVEN_IMAGE_HOSTS):
            raise ValueError("Image download redirected to an untrusted URL")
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
        os.link(temporary, target, follow_symlinks=False)
        os.unlink(temporary)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)

    metadata = {
        "version": 1,
        "source": "Wallhaven",
        "sourceUrl": image_url,
        "wallhavenId": wallhaven_id,
        "attributionUrl": attribution_url,
        "importedAt": datetime.now(timezone.utc).isoformat(),
    }
    metadata_target = target.with_name(target.name + ".source.json")
    fd, temporary = tempfile.mkstemp(prefix=".wallpaper-source.", suffix=".tmp", dir=destination, text=True)
    metadata_created = False
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            os.fchmod(stream.fileno(), 0o600)
            json.dump(metadata, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, metadata_target, follow_symlinks=False)
        metadata_created = True
        os.unlink(temporary)
        directory_fd = os.open(destination, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
    except Exception:
        target.unlink(missing_ok=True)
        if metadata_created:
            metadata_target.unlink(missing_ok=True)
        raise
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return target


def rename_playlist(playlist_id: str, name: str, path: Path | None = None) -> dict[str, Any]:
    data = load_library(path)
    playlist = _find_entry(data["playlists"], playlist_id)
    clean = _clean_name(name)
    if any(item["id"] != playlist_id and item["name"].casefold() == clean.casefold() for item in data["playlists"]):
        raise ValueError("A playlist with this name already exists")
    playlist["name"] = clean
    save_library(data, path)
    return playlist


def move_playlist_item(playlist_id: str, source_index: int, target_index: int, path: Path | None = None) -> dict[str, Any]:
    if any(isinstance(value, bool) or not isinstance(value, int) for value in (source_index, target_index)):
        raise ValueError("Playlist positions must be integers")
    data = load_library(path)
    playlist = _find_entry(data["playlists"], playlist_id)
    items = playlist["items"]
    if not 0 <= source_index < len(items) or not 0 <= target_index < len(items):
        raise ValueError("Playlist position is out of range")
    item = items.pop(source_index)
    items.insert(target_index, item)
    save_library(data, path)
    return playlist


def set_favorite(wallpaper_path: str, favorite: bool, path: Path | None = None) -> list[str]:
    if not isinstance(favorite, bool):
        raise ValueError("Favorite state must be a boolean")
    value = str(Path(wallpaper_path).expanduser().resolve())
    data = load_library(path)
    items = data["favorites"]
    if favorite and value not in items:
        items.append(value)
    elif not favorite:
        data["favorites"] = [item for item in items if item != value]
    save_library(data, path)
    return data["favorites"]


def find_missing_wallpapers(path: Path | None = None) -> list[dict[str, str]]:
    data = load_library(path)
    missing: dict[str, set[str]] = {}
    for kind in ("collections", "playlists"):
        for entry in data[kind]:
            for item in entry["items"]:
                if not Path(item).expanduser().is_file():
                    missing.setdefault(item, set()).add(f"{kind[:-1]}:{entry['name']}")
    for item in data["favorites"]:
        if not Path(item).expanduser().is_file():
            missing.setdefault(item, set()).add("favorite")
    return [{"path": item, "usedBy": sorted(owners)} for item, owners in sorted(missing.items())]


def prune_missing_wallpapers(path: Path | None = None) -> dict[str, Any]:
    data = load_library(path)
    missing = {item["path"] for item in find_missing_wallpapers(path)}
    if not missing:
        return {"removed": 0, "paths": []}
    for kind in ("collections", "playlists"):
        for entry in data[kind]:
            entry["items"] = [item for item in entry["items"] if item not in missing]
    data["favorites"] = [item for item in data["favorites"] if item not in missing]
    schedule = data["schedule"]
    if schedule["enabled"]:
        playlist = next((item for item in data["playlists"] if item["id"] == schedule.get("playlistId")), None)
        if playlist is None or not playlist["items"]:
            schedule["enabled"] = False
            schedule["paused"] = False
            schedule["nextRunAt"] = None
    save_library(data, path)
    return {"removed": len(missing), "paths": sorted(missing)}


def delete_playlist(playlist_id: str, path: Path | None = None) -> None:
    data = load_library(path)
    before = len(data["playlists"])
    data["playlists"] = [item for item in data["playlists"] if item["id"] != playlist_id]
    if len(data["playlists"]) == before:
        raise ValueError("Wallpaper playlist was not found")
    if data["schedule"].get("playlistId") == playlist_id:
        data["schedule"]["enabled"] = False
        data["schedule"]["paused"] = False
        data["schedule"]["playlistId"] = None
        data["schedule"]["nextRunAt"] = None
    save_library(data, path)


def set_transition(transition_type: str, duration_seconds: float, path: Path | None = None) -> dict[str, Any]:
    allowed = {"fade", "left", "right", "top", "bottom", "wipe", "wave", "grow", "center", "outer", "any", "random"}
    if transition_type not in allowed:
        raise ValueError("Wallpaper transition type is unsupported")
    if isinstance(duration_seconds, bool) or not isinstance(duration_seconds, (int, float)) or not 0 <= duration_seconds <= 10:
        raise ValueError("Wallpaper transition duration must be between 0 and 10 seconds")
    data = load_library(path)
    data["transition"] = {"type": transition_type, "durationSeconds": float(duration_seconds)}
    save_library(data, path)
    return data["transition"]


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
    collection_rename = commands.add_parser("collection-rename")
    collection_rename.add_argument("collection_id")
    collection_rename.add_argument("name")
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
    playlist_rename = commands.add_parser("playlist-rename")
    playlist_rename.add_argument("playlist_id")
    playlist_rename.add_argument("name")
    playlist_move = commands.add_parser("playlist-move")
    playlist_move.add_argument("playlist_id")
    playlist_move.add_argument("source_index", type=int)
    playlist_move.add_argument("target_index", type=int)
    playlist_set = commands.add_parser("playlist-set")
    playlist_set.add_argument("playlist_id")
    playlist_set.add_argument("items", nargs="*")

    schedule_set = commands.add_parser("schedule-set")
    schedule_set.add_argument("--enabled", action="store_true")
    schedule_set.add_argument("--interval-hours", type=int, default=24)
    schedule_set.add_argument("--playlist-id")
    commands.add_parser("schedule-show")
    transition_set = commands.add_parser("transition-set")
    transition_set.add_argument("--type", default="fade")
    transition_set.add_argument("--duration", type=float, default=2)
    commands.add_parser("transition-show")
    schedule_pause = commands.add_parser("schedule-pause")
    schedule_pause.add_argument("state", choices=("on", "off"))
    quiet_hours = commands.add_parser("quiet-hours")
    quiet_hours.add_argument("--enabled", action="store_true")
    quiet_hours.add_argument("--disabled", action="store_true")
    quiet_hours.add_argument("--start", default="22:00")
    quiet_hours.add_argument("--end", default="08:00")
    commands.add_parser("missing")
    commands.add_parser("prune-missing")
    favorite = commands.add_parser("favorite")
    favorite.add_argument("wallpaper_path")
    favorite.add_argument("state", choices=("on", "off"))

    source_toggle = commands.add_parser("source-toggle")
    source_toggle.add_argument("source_id", choices=("wallhaven",))
    source_toggle.add_argument("enabled", choices=("on", "off"))

    online_search = commands.add_parser("online-search")
    online_search.add_argument("query")
    online_search.add_argument("--page", type=int, default=1)
    online_import = commands.add_parser("online-import")
    online_import.add_argument("url")
    online_import.add_argument("--directory", default=str(Path.home() / "Pictures" / "Wallpapers"))
    online_import.add_argument("--attribution-url")
    online_import.add_argument("--wallhaven-id")

    args = parser.parse_args()
    try:
        with _library_lock():
            if args.command == "list":
                result = load_library()
            elif args.command == "collection-create":
                result = create_collection(args.name)
            elif args.command == "collection-delete":
                delete_collection(args.collection_id)
                result = {"deleted": args.collection_id}
            elif args.command == "collection-rename":
                result = rename_collection(args.collection_id, args.name)
            elif args.command == "collection-add":
                result = add_to_collection(args.collection_id, args.wallpaper_path)
            elif args.command == "collection-remove":
                result = remove_from_collection(args.collection_id, args.wallpaper_path)
            elif args.command == "playlist-create":
                result = create_playlist(args.name, args.items)
            elif args.command == "playlist-delete":
                delete_playlist(args.playlist_id)
                result = {"deleted": args.playlist_id}
            elif args.command == "playlist-rename":
                result = rename_playlist(args.playlist_id, args.name)
            elif args.command == "playlist-move":
                result = move_playlist_item(args.playlist_id, args.source_index, args.target_index)
            elif args.command == "playlist-set":
                result = set_playlist_items(args.playlist_id, args.items)
            elif args.command == "schedule-set":
                result = configure_schedule(args.enabled, args.interval_hours, args.playlist_id)
            elif args.command == "schedule-show":
                result = load_library()["schedule"]
            elif args.command == "transition-set":
                result = set_transition(args.type, args.duration)
            elif args.command == "transition-show":
                result = load_library()["transition"]
            elif args.command == "schedule-pause":
                result = set_schedule_paused(args.state == "on")
            elif args.command == "quiet-hours":
                if args.enabled and args.disabled:
                    raise ValueError("Choose either --enabled or --disabled")
                result = set_quiet_hours(not args.disabled, args.start, args.end)
            elif args.command == "missing":
                result = find_missing_wallpapers()
            elif args.command == "prune-missing":
                result = prune_missing_wallpapers()
            elif args.command == "favorite":
                result = set_favorite(args.wallpaper_path, args.state == "on")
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
                result = {"path": str(download_wallhaven_image(
                    args.url,
                    Path(args.directory).expanduser(),
                    attribution_url=args.attribution_url,
                    wallhaven_id=args.wallhaven_id,
                ))}
            else:
                return 2
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0
    except (ValueError, OSError, RuntimeError) as error:
        print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
