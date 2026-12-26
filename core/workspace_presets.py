#!/usr/bin/env python3
"""Safe developer workspace preset catalog and non-overwriting folder creation."""
from __future__ import annotations

import copy
import json
import os
import re
import time
from pathlib import Path
from typing import Any

PRESETS: dict[str, dict[str, Any]] = {
    "web": {"title": "Web Project", "tools": ["node", "npm", "git"], "folders": ["src", "public", "docs"]},
    "python": {"title": "Python Project", "tools": ["python3", "pip", "pytest"], "folders": ["src", "tests", "docs"]},
    "rust": {"title": "Rust Project", "tools": ["rustc", "cargo"], "folders": ["src", "tests", "docs"]},
    "cpp": {"title": "C/C++ Project", "tools": ["gcc", "cmake", "gdb"], "folders": ["src", "include", "tests", "docs"]},
    "electronics": {"title": "Electronics Project", "tools": ["kicad-cli", "arduino-cli", "openocd"], "folders": ["hardware", "firmware", "docs"]},
}


class WorkspaceError(RuntimeError):
    pass


def list_presets() -> list[dict[str, Any]]:
    return copy.deepcopy([{"id": key, **value} for key, value in PRESETS.items()])


def create_workspace(name: str, preset_id: str, root: Path | None = None) -> dict[str, Any]:
    if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,47}", name):
        raise WorkspaceError("Workspace name must use 1–48 letters, numbers, underscores, or hyphens")
    if not isinstance(preset_id, str) or preset_id not in PRESETS:
        raise WorkspaceError("Unknown workspace preset")
    preset = copy.deepcopy(PRESETS[preset_id])
    folders = preset.get("folders")
    tools = preset.get("tools")
    if (not isinstance(folders, list) or not folders
            or any(not isinstance(folder, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,47}", folder) for folder in folders)):
        raise WorkspaceError("Workspace preset contains an unsafe folder name")
    if not isinstance(tools, list) or any(not isinstance(tool, str) or not tool.strip() for tool in tools):
        raise WorkspaceError("Workspace preset contains invalid tool suggestions")
    home = Path.home().resolve()
    parent = Path(root) if root is not None else home / "Projects"
    if not parent.is_absolute():
        parent = home / parent
    resolved_candidate = parent.resolve(strict=False)
    if resolved_candidate == home or home not in resolved_candidate.parents:
        raise WorkspaceError("Workspace root must be inside the current user's home directory")
    if parent.is_symlink():
        raise WorkspaceError("Workspace root must not be a symlink")
    parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    resolved_parent = parent.resolve(strict=True)
    target = resolved_parent / name
    try:
        target.mkdir(mode=0o700)
    except FileExistsError as error:
        raise WorkspaceError("Workspace already exists; existing files were not changed") from error
    created_directories: list[Path] = []
    manifest_path = target / ".yujruu-workspace.json"
    manifest_created = False
    try:
        for folder in folders:
            directory = target / folder
            directory.mkdir(mode=0o700)
            created_directories.append(directory)
        manifest = {
            "schemaVersion": 1,
            "name": name,
            "preset": preset_id,
            "createdAt": int(time.time()),
            "suggestedTools": tools,
        }
        with manifest_path.open("x", encoding="utf-8") as stream:
            manifest_created = True
            stream.write(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(manifest_path, 0o600)
    except Exception:
        if manifest_created:
            manifest_path.unlink(missing_ok=True)
        for directory in reversed(created_directories):
            try:
                directory.rmdir()
            except OSError:
                pass
        try:
            target.rmdir()
        except OSError:
            pass
        raise
    return {"created": True, "path": str(target), "preset": preset_id, "folders": list(folders)}


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description="Yujruu developer workspace presets")
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("list")
    create = commands.add_parser("create")
    create.add_argument("name")
    create.add_argument("preset", choices=tuple(PRESETS))
    create.add_argument("--root", type=Path)
    args = parser.parse_args()
    try:
        result = list_presets() if args.action == "list" else create_workspace(args.name, args.preset, args.root)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except WorkspaceError as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
