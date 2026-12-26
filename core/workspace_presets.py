#!/usr/bin/env python3
"""Safe developer workspace preset catalog and non-overwriting folder creation."""
from __future__ import annotations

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
    return [{"id": key, **value} for key, value in PRESETS.items()]


def create_workspace(name: str, preset_id: str, root: Path | None = None) -> dict[str, Any]:
    if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,47}", name):
        raise WorkspaceError("Workspace name must use 1–48 letters, numbers, underscores, or hyphens")
    if preset_id not in PRESETS:
        raise WorkspaceError("Unknown workspace preset")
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
    try:
        for folder in PRESETS[preset_id]["folders"]:
            (target / folder).mkdir(mode=0o700)
        manifest = {
            "schemaVersion": 1,
            "name": name,
            "preset": preset_id,
            "createdAt": int(time.time()),
            "suggestedTools": PRESETS[preset_id]["tools"],
        }
        manifest_path = target / ".yujruu-workspace.json"
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        os.chmod(manifest_path, 0o600)
    except Exception:
        # Remove only the newly created, still-empty workspace tree.
        import shutil
        shutil.rmtree(target, ignore_errors=True)
        raise
    return {"created": True, "path": str(target), "preset": preset_id, "folders": list(PRESETS[preset_id]["folders"])}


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
