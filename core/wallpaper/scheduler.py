#!/usr/bin/env python3
"""Small, timer-driven wallpaper rotation worker; no resident daemon is required."""

from __future__ import annotations

import json
import sys
from pathlib import Path

try:
    from . import library, wallpaper
except ImportError:
    CORE_DIR = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(CORE_DIR))
    import wallpaper_library as library
    import wallpaper as wallpaper


def run_once() -> dict[str, object]:
    data = library.load_library()
    if not library.schedule_due():
        return {"status": "not-due"}

    playlist_id = data["schedule"].get("playlistId")
    playlist = next((item for item in data["playlists"] if item["id"] == playlist_id), None)
    if not playlist or not playlist["items"]:
        return {"status": "invalid-playlist"}

    current = wallpaper.load_state().get("currentWallpaper")
    existing = [item for item in playlist["items"] if Path(item).expanduser().is_file()]
    if not existing:
        return {"status": "no-existing-wallpapers"}

    try:
        current_index = existing.index(str(Path(current).expanduser().resolve())) if current else -1
    except ValueError:
        current_index = -1
    next_wallpaper = existing[(current_index + 1) % len(existing)]

    if not wallpaper.apply_wallpaper(next_wallpaper, update_colors=True):
        return {"status": "apply-failed", "wallpaper": next_wallpaper}

    library.mark_schedule_applied()
    return {"status": "applied", "wallpaper": next_wallpaper}


def main() -> int:
    result = run_once()
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["status"] in {"not-due", "applied"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
