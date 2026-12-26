#!/usr/bin/env python3
"""Optional developer toolset catalog and capability detection; no package installation."""
from __future__ import annotations

import json
import shutil
from typing import Any

TOOLSETS: dict[str, dict[str, Any]] = {
    "web": {"title": "Web Development", "description": "Editors, runtimes, and browser tooling.", "tools": ["node", "npm", "pnpm", "git", "code"]},
    "python": {"title": "Python Development", "description": "Python interpreter, package manager, and test tooling.", "tools": ["python3", "pip", "pytest", "ruff"]},
    "rust": {"title": "Rust Development", "description": "Rust compiler, Cargo, and formatter.", "tools": ["rustc", "cargo", "rustfmt"]},
    "cpp": {"title": "C/C++ Development", "description": "Compiler, build system, and debugger.", "tools": ["gcc", "g++", "cmake", "gdb"]},
    "electronics": {"title": "Electronics", "description": "Circuit design and embedded development tools.", "tools": ["arduino-cli", "platformio", "kicad-cli", "openocd"]},
}


def inventory() -> list[dict[str, Any]]:
    result = []
    for key, item in TOOLSETS.items():
        detected = [tool for tool in item["tools"] if shutil.which(tool)]
        result.append({
            "id": key,
            "title": item["title"],
            "description": item["description"],
            "tools": [{"name": tool, "available": tool in detected} for tool in item["tools"]],
            "availableCount": len(detected),
            "totalCount": len(item["tools"]),
        })
    return result


def get_toolset(toolset_id: str) -> dict[str, Any]:
    for item in inventory():
        if item["id"] == toolset_id:
            return item
    raise ValueError("Unknown developer toolset")


if __name__ == "__main__":
    print(json.dumps(inventory(), ensure_ascii=False, indent=2))
