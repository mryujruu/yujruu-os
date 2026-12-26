#!/usr/bin/env python3
"""Read-only permission audit for Yujruu's XDG user directories."""
from __future__ import annotations

import json
import os
import stat
from pathlib import Path
from typing import Any

from core.paths import CACHE_DIR, CONFIG_DIR, DATA_DIR, STATE_DIR


def audit(paths: tuple[Path, ...] | None = None) -> dict[str, Any]:
    targets = paths or (CONFIG_DIR, DATA_DIR, CACHE_DIR, STATE_DIR)
    results = []
    for path in targets:
        path = Path(path)
        try:
            info = path.lstat()
        except FileNotFoundError:
            results.append({"path": str(path), "status": "missing", "safe": True})
            continue
        except OSError as error:
            results.append({"path": str(path), "status": "error", "safe": False, "reason": str(error)})
            continue
        mode = stat.S_IMODE(info.st_mode)
        is_link = stat.S_ISLNK(info.st_mode)
        owner_ok = info.st_uid == os.getuid()
        is_directory = stat.S_ISDIR(info.st_mode)
        safe = is_directory and not is_link and owner_ok and mode & 0o077 == 0
        results.append({
            "path": str(path),
            "status": "safe" if safe else "review",
            "safe": safe,
            "isDirectory": is_directory,
            "isSymlink": is_link,
            "ownedByCurrentUser": owner_ok,
            "mode": oct(mode),
            "groupOrWorldAccessible": bool(mode & 0o077),
        })
    return {"readOnly": True, "directories": results, "issueCount": sum(not item["safe"] for item in results)}


def main() -> int:
    print(json.dumps(audit(), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
