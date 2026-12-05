#!/usr/bin/env python3
"""Persist launcher application-to-category assignments atomically."""
from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Any

CONFIG = Path(__file__).resolve().with_name("app_categories.json")


def read_assignments() -> dict[str, str]:
    try:
        value: Any = json.loads(CONFIG.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return {}

    if not isinstance(value, dict):
        return {}

    return {
        str(app_id): str(category)
        for app_id, category in value.items()
        if isinstance(app_id, str)
        and app_id.strip()
        and isinstance(category, str)
        and category.strip()
    }


def write_assignments(assignments: dict[str, str]) -> None:
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary_path = tempfile.mkstemp(
        prefix=".app_categories.",
        suffix=".tmp",
        dir=CONFIG.parent,
        text=True,
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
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

    assignments = read_assignments()
    assignments[app_id] = category
    write_assignments(assignments)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
