#!/usr/bin/env python3
"""User-owned custom theme presets with validated colors and private atomic storage."""

from __future__ import annotations

import argparse
import json
import os
import tempfile
from pathlib import Path
from typing import Any

try:
    from ..paths import CONFIG_DIR
    from . import tokens
except ImportError:
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from paths import CONFIG_DIR
    from theme import tokens

PRESET_FILE = CONFIG_DIR / "custom-themes.json"
COLOR_KEYS = ("background", "sidebar", "surface", "elevated", "text", "secondary", "muted", "accent")


def _clean_name(name: str) -> str:
    if not isinstance(name, str):
        raise ValueError("Theme name must be text")
    value = name.strip()
    if not value or len(value) > 48 or any(ord(char) < 32 for char in value):
        raise ValueError("Theme name must contain 1–48 printable characters")
    return value


def _normalize_colors(colors: Any) -> dict[str, str]:
    if not isinstance(colors, dict):
        raise ValueError("Theme colors must be an object")
    normalized = {key: tokens._hex(colors.get(key), f"{key} color") for key in COLOR_KEYS}
    tokens.build_tokens("chromatic", chromatic=normalized)
    return normalized


def load_presets(path: Path | None = None) -> list[dict[str, Any]]:
    target = path or PRESET_FILE
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise ValueError(f"Could not read custom themes: {error}") from error
    if not isinstance(data, dict) or type(data.get("version")) is not int or data.get("version") != 1 or not isinstance(data.get("themes"), list):
        raise ValueError("Custom theme file has an unsupported format")
    result = []
    seen = set()
    for item in data["themes"]:
        if not isinstance(item, dict):
            raise ValueError("Custom theme entries must be objects")
        name = _clean_name(item.get("name"))
        key = name.casefold()
        if key in seen:
            raise ValueError("Custom theme names must be unique")
        seen.add(key)
        result.append({"name": name, "colors": _normalize_colors(item.get("colors"))})
    return result


def _write(data: dict[str, Any], path: Path | None = None) -> None:
    target = path or PRESET_FILE
    target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, temporary = tempfile.mkstemp(prefix=".custom-themes.", suffix=".tmp", dir=target.parent, text=True)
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


def save_preset(name: str, colors: dict[str, Any], path: Path | None = None) -> dict[str, Any]:
    clean = _clean_name(name)
    normalized = _normalize_colors(colors)
    data = {"version": 1, "themes": load_presets(path)}
    existing = next((item for item in data["themes"] if item["name"].casefold() == clean.casefold()), None)
    if existing:
        existing["colors"] = normalized
    else:
        data["themes"].append({"name": clean, "colors": normalized})
    _write(data, path)
    return {"name": clean, "colors": normalized}


def delete_preset(name: str, path: Path | None = None) -> None:
    clean = _clean_name(name)
    data = {"version": 1, "themes": load_presets(path)}
    updated = [item for item in data["themes"] if item["name"].casefold() != clean.casefold()]
    if len(updated) == len(data["themes"]):
        raise ValueError("Custom theme was not found")
    data["themes"] = updated
    _write(data, path)


def rename_preset(old_name: str, new_name: str, path: Path | None = None) -> dict[str, Any]:
    old = _clean_name(old_name)
    new = _clean_name(new_name)
    data = {"version": 1, "themes": load_presets(path)}
    item = next((entry for entry in data["themes"] if entry["name"].casefold() == old.casefold()), None)
    if item is None:
        raise ValueError("Custom theme was not found")
    if any(entry is not item and entry["name"].casefold() == new.casefold() for entry in data["themes"]):
        raise ValueError("A custom theme with this name already exists")
    item["name"] = new
    _write(data, path)
    return item


def export_preset(name: str, destination: Path, path: Path | None = None) -> Path:
    clean = _clean_name(name)
    item = next((entry for entry in load_presets(path) if entry["name"].casefold() == clean.casefold()), None)
    if item is None:
        raise ValueError("Custom theme was not found")
    target = destination.expanduser()
    if target.exists():
        raise FileExistsError(f"Refusing to overwrite existing file: {target}")
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".theme-export.", suffix=".tmp", dir=target.parent, text=True)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            os.fchmod(stream.fileno(), 0o600)
            json.dump({"version": 1, **item}, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, target, follow_symlinks=False)
        os.unlink(temporary)
        directory_fd = os.open(target.parent, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    return target


def import_preset(source: Path, path: Path | None = None) -> dict[str, Any]:
    try:
        data = json.loads(source.expanduser().read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise ValueError(f"Could not read theme import: {error}") from error
    if not isinstance(data, dict) or type(data.get("version")) is not int or data.get("version") != 1:
        raise ValueError("Theme import has an unsupported format")
    return save_preset(data.get("name"), data.get("colors"), path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Yujruu custom theme presets")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list")
    save = commands.add_parser("save")
    save.add_argument("name")
    save.add_argument("colors_json")
    delete = commands.add_parser("delete")
    delete.add_argument("name")
    rename = commands.add_parser("rename")
    rename.add_argument("old_name")
    rename.add_argument("new_name")
    export = commands.add_parser("export")
    export.add_argument("name")
    export.add_argument("destination")
    import_command = commands.add_parser("import")
    import_command.add_argument("source")
    args = parser.parse_args()
    try:
        if args.command == "list":
            result = load_presets()
        elif args.command == "save":
            result = save_preset(args.name, json.loads(args.colors_json))
        elif args.command == "delete":
            delete_preset(args.name)
            result = {"deleted": args.name}
        elif args.command == "rename":
            result = rename_preset(args.old_name, args.new_name)
        elif args.command == "export":
            result = {"path": str(export_preset(args.name, Path(args.destination)))}
        else:
            result = import_preset(Path(args.source))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (ValueError, OSError, json.JSONDecodeError) as error:
        import sys
        print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
