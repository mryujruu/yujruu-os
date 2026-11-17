#!/usr/bin/env python3

import json
import re
import subprocess
import sys
from pathlib import Path

OUTPUT_DIR = Path("/tmp/yujruu-dock-previews")


def run(command):
    try:
        return subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=8
        )
    except (subprocess.TimeoutExpired, OSError):
        return None


def safe_name(address):
    return re.sub(r"[^a-zA-Z0-9_-]", "_", str(address))


def capture_windows(app_class):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    result = run(["hyprctl", "clients", "-j"])
    if result is None or result.returncode != 0:
        return

    try:
        clients = json.loads(result.stdout)
    except json.JSONDecodeError:
        return

    for client in clients:
        if not client.get("mapped", False):
            continue

        if client.get("class", "").lower() != app_class.lower():
            continue

        address = client.get("address", "")
        if not address:
            continue

        position = client.get("at", [0, 0])
        size = client.get("size", [0, 0])

        try:
            x, y = map(int, position)
            width, height = map(int, size)
        except (TypeError, ValueError):
            continue

        if width < 50 or height < 50:
            continue

        filename = safe_name(address)
        output = OUTPUT_DIR / f"{filename}.png"
        temporary = OUTPUT_DIR / f"{filename}.tmp.png"

        geometry = f"{x},{y} {width}x{height}"

        screenshot = run([
            "grim",
            "-g",
            geometry,
            str(output)
        ])

        if screenshot is None or screenshot.returncode != 0:
            continue

        resized = run([
            "magick",
            str(output),
            "-thumbnail", "240x240^",
            "-gravity", "center",
            "-extent", "240x240",
            str(temporary)
        ])

        if resized is not None and resized.returncode == 0:
            temporary.replace(output)
        else:
            if temporary.exists():
                temporary.unlink()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(1)

    capture_windows(sys.argv[1])
