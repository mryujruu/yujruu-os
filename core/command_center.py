#!/usr/bin/env python3
"""Searchable catalog of supported Yujruu actions; never executes arbitrary input."""
from __future__ import annotations

import argparse
import json
from typing import Any

ACTIONS: tuple[dict[str, str], ...] = (
    {"id": "open-launcher", "title": "Open App Launcher", "description": "Search and launch installed applications.", "category": "Desktop"},
    {"id": "open-settings", "title": "Open Settings", "description": "Configure appearance, devices, and system preferences.", "category": "Desktop"},
    {"id": "open-wallpaper", "title": "Open Wallpaper Center", "description": "Browse and manage wallpapers.", "category": "Personalization"},
    {"id": "system-status", "title": "System Status", "description": "View shared CPU, memory, and storage metrics.", "category": "System"},
    {"id": "hardware-summary", "title": "Hardware Summary", "description": "Inspect CPU, graphics, storage, and firmware information.", "category": "Hardware"},
    {"id": "diagnostics", "title": "Run Diagnostics", "description": "Collect privacy-filtered system diagnostics.", "category": "System"},
    {"id": "check-updates", "title": "Check for Updates", "description": "Check package updates without installing them.", "category": "Maintenance"},
    {"id": "open-screenshot", "title": "Screenshot Tool", "description": "Capture a screen or selected region.", "category": "Utilities"},
    {"id": "open-clipboard", "title": "Clipboard Manager", "description": "Review manually saved clipboard entries.", "category": "Utilities"},
    {"id": "performance-baseline", "title": "Capture Performance Baseline", "description": "Save a user-triggered baseline from shared system metrics.", "category": "Performance"},
    {"id": "performance-compare", "title": "Compare Performance Baseline", "description": "Compare current shared metrics with the saved baseline.", "category": "Performance"},
    {"id": "security-audit", "title": "Audit User Directory Permissions", "description": "Run a read-only check of Yujruu XDG directory permissions.", "category": "Security"},
    {"id": "developer-toolsets", "title": "Developer Toolsets", "description": "Inspect optional developer tool availability.", "category": "Development"},
    {"id": "workspace-presets", "title": "Developer Workspace Presets", "description": "Create a non-overwriting project folder from a preset.", "category": "Development"},
)


def search(query: str = "", limit: int = 20) -> list[dict[str, str]]:
    if not isinstance(query, str):
        raise ValueError("Search query must be text")
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 50:
        raise ValueError("Result limit must be between 1 and 50")
    needle = query.strip().casefold()
    results = []
    for item in ACTIONS:
        haystack = " ".join(item.values()).casefold()
        if not needle or needle in haystack:
            results.append(dict(item))
        if len(results) >= limit:
            break
    return results


def resolve(action_id: str) -> dict[str, str]:
    for item in ACTIONS:
        if item["id"] == action_id:
            return dict(item)
    raise ValueError("Unknown Command Center action")


def main() -> int:
    parser = argparse.ArgumentParser(description="Search Yujruu Command Center actions")
    parser.add_argument("query", nargs="?", default="")
    args = parser.parse_args()
    print(json.dumps(search(args.query), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
