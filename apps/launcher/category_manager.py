#!/usr/bin/env python3
"""Persist launcher application-to-category assignments atomically."""
from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Any

def config_path(environ: dict[str, str] | None = None) -> Path:
    env = os.environ if environ is None else environ
    raw = env.get("XDG_CONFIG_HOME", "").strip()
    base = Path(raw).expanduser() if raw and Path(raw).expanduser().is_absolute() else Path.home() / ".config"
    return base / "yujruu-os" / "app_categories.json"


CONFIG = config_path()
PLANETS = Path(__file__).resolve().with_name("planets.json")


def read_assignments() -> dict[str, str]:
    try:
        value: Any = json.loads(CONFIG.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except (json.JSONDecodeError, OSError) as error:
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


def write_assignments(assignments: dict[str, str]) -> None:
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
