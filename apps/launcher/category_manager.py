#!/usr/bin/env python3
"""Persist launcher application-to-category assignments atomically."""
from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Any

def config_path() -> Path:
    value = os.environ.get("XDG_CONFIG_HOME")
    if value:
        candidate = Path(value).expanduser()
        if candidate.is_absolute():
            return candidate / "yujruu-os" / "launcher" / "app_categories.json"
    return Path.home() / ".config" / "yujruu-os" / "launcher" / "app_categories.json"


CONFIG = config_path()
LEGACY_CONFIG = Path(__file__).resolve().with_name("app_categories.json")
PLANETS = Path(__file__).resolve().with_name("planets.json")


def read_assignments() -> dict[str, str]:
    source = CONFIG if CONFIG.exists() else LEGACY_CONFIG
    try:
        value: Any = json.loads(source.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except (json.JSONDecodeError, OSError) as error:
        raise ValueError(f"Could not read category assignments: {error}") from error

    if not isinstance(value, dict):
        raise ValueError("Category assignments must be a JSON object")

    assignments = {}
    for app_id, category in value.items():
        if not isinstance(app_id, str) or not app_id.strip():
            raise ValueError("Category assignments contain an invalid application ID")
        if not isinstance(category, str) or not category.strip():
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
    if len(sys.argv) != 3:
        print("Usage: category_manager.py APP_ID CATEGORY_NAME", file=sys.stderr)
        return 2

    app_id, category = (value.strip() for value in sys.argv[1:])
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
