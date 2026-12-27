#!/usr/bin/env python3
"""Persist launcher application-to-category assignments atomically."""
from __future__ import annotations

import json
import fcntl
import stat
import os
import sys
import tempfile
from pathlib import Path
from contextlib import contextmanager
from typing import Any

def config_path(environ: dict[str, str] | None = None) -> Path:
    env = os.environ if environ is None else environ
    raw = env.get("XDG_CONFIG_HOME", "").strip()
    base = Path(raw).expanduser() if raw and Path(raw).expanduser().is_absolute() else Path.home() / ".config"
    return base / "yujruu-os" / "app_categories.json"


CONFIG = config_path()
# Read-only compatibility source for assignments shipped beside the older launcher.
# New writes always target the user's XDG config path above.
LEGACY_CONFIG = Path(__file__).resolve().with_name("app_categories.json")
PLANETS = Path(__file__).resolve().with_name("planets.json")


def read_assignments() -> dict[str, str]:
    # Preserve assignments from older packaged launcher layouts when the user
    # has not created an XDG-owned copy yet. The fallback is read-only.
    source = CONFIG if CONFIG.exists() else LEGACY_CONFIG
    try:
        value: Any = json.loads(source.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except (json.JSONDecodeError, UnicodeError, OSError) as error:
        raise ValueError(f"Could not read category assignments: {error}") from error

    if not isinstance(value, dict):
        raise ValueError("Category assignments must be a JSON object")

    assignments = {}
    allowed = allowed_categories()
    for app_id, category in value.items():
        if not isinstance(app_id, str) or not app_id.strip():
            raise ValueError("Category assignments contain an invalid application ID")
        if not isinstance(category, str) or category not in allowed:
            raise ValueError(f"Category assignment for {app_id!r} is invalid")
        assignments[app_id] = category
    return assignments


def allowed_categories() -> set[str]:
    try:
        data = json.loads(PLANETS.read_text(encoding="utf-8"))
        planets = data["planets"]
        names = {item["name"] for item in planets if isinstance(item, dict)}
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as error:
        raise ValueError(f"Could not load launcher categories: {error}") from error
    if not names or any(not isinstance(name, str) or not name.strip() for name in names):
        raise ValueError("Launcher category definitions are invalid")
    return names


@contextmanager
def _assignments_lock():
    CONFIG.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(CONFIG.parent, 0o700)
    lock_path = CONFIG.with_name(CONFIG.name + ".lock")
    flags = os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(lock_path, flags, 0o600)
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid():
            raise ValueError("Category assignment lock is not a private regular file owned by this user")
        os.fchmod(fd, 0o600)
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        try:
            fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)


def write_assignments(assignments: dict[str, str]) -> None:
    if not isinstance(assignments, dict):
        raise ValueError("Category assignments must be an object")
    allowed = allowed_categories()
    for app_id, category in assignments.items():
        if not isinstance(app_id, str) or not app_id.strip() or not isinstance(category, str) or category not in allowed:
            raise ValueError("Category assignments contain an invalid application or category")
    CONFIG.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(CONFIG.parent, 0o700)
    fd, temporary_path = tempfile.mkstemp(
        prefix=".app_categories.",
        suffix=".tmp",
        dir=CONFIG.parent,
        text=True,
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            os.fchmod(stream.fileno(), 0o600)
            json.dump(assignments, stream, ensure_ascii=False, indent=2, sort_keys=True)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary_path, CONFIG)
    finally:
        if os.path.exists(temporary_path):
            os.unlink(temporary_path)


def main() -> int:
    arguments = sys.argv[1:]
    if arguments == ["list"]:
        try:
            print(json.dumps(read_assignments(), ensure_ascii=False, indent=2))
            return 0
        except (ValueError, OSError) as error:
            print(str(error), file=sys.stderr)
            return 1

    if len(arguments) != 3 or arguments[0] != "set":
        print("Usage: category_manager.py list | set APP_ID CATEGORY_NAME", file=sys.stderr)
        return 2

    _, app_id, category = arguments
    app_id, category = app_id.strip(), category.strip()
    if not app_id or not category:
        print("App ID and category must not be empty.", file=sys.stderr)
        return 2

    try:
        with _assignments_lock():
            if category not in allowed_categories():
                raise ValueError(f"Unknown launcher category: {category}")
            assignments = read_assignments()
            assignments[app_id] = category
            write_assignments(assignments)
    except (ValueError, OSError) as error:
        print(str(error), file=sys.stderr)
        return 1
    return 0



if __name__ == "__main__":
    raise SystemExit(main())
