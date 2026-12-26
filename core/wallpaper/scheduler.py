#!/usr/bin/env python3
"""Small, timer-driven wallpaper rotation worker; no resident daemon is required."""

from __future__ import annotations

import json
import sys
from pathlib import Path

try:
    from . import library, wallpaper
except ImportError:
    PROJECT_ROOT = Path(__file__).resolve().parents[2]
    sys.path.insert(0, str(PROJECT_ROOT))
    from core.wallpaper import library, wallpaper


def run_once() -> dict[str, object]:
    if wallpaper.load_preview():
        return {"status": "preview-active"}
    data = library.load_library()
    if not library.schedule_due():
        return {"status": "not-due"}

    schedule = data["schedule"]
    playlist_id = schedule.get("playlistId")
    playlist = next((item for item in data["playlists"] if item["id"] == playlist_id), None)
    if not playlist or not playlist["items"]:
        return {"status": "invalid-playlist"}

    existing = [str(Path(item).expanduser().resolve()) for item in playlist["items"] if Path(item).expanduser().is_file()]
    if not existing:
        return {"status": "no-existing-wallpapers"}

    pending = schedule.get("pendingWallpaper")
    if pending is not None and pending not in existing:
        library.set_pending_wallpaper(None)
        pending = None

    current = wallpaper.load_state().get("currentWallpaper")
    current_path = str(Path(current).expanduser().resolve()) if current else None
    if pending is None:
        try:
            current_index = existing.index(current_path) if current_path else -1
        except ValueError:
            current_index = -1
        pending = existing[(current_index + 1) % len(existing)]
        library.set_pending_wallpaper(pending)

    # A previous run may have applied the pending item and crashed before marking
    # the schedule complete. Finalize that transaction without advancing again.
    if current_path == pending:
        library.mark_schedule_applied()
        return {"status": "applied", "wallpaper": pending, "recovered": True}

    if not wallpaper.apply_wallpaper(pending, update_colors=True):
        return {"status": "apply-failed", "wallpaper": pending}

    library.mark_schedule_applied()
    return {"status": "applied", "wallpaper": pending}



def main() -> int:
    with library._library_lock():
        result = run_once()
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["status"] in {"not-due", "applied", "preview-active"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
