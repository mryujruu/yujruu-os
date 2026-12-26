#!/usr/bin/env python3

import json
import os
import re
import stat
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageOps

def get_output_dir():
    cache_home = os.environ.get("XDG_CACHE_HOME")
    if cache_home:
        candidate = Path(cache_home).expanduser()
        if candidate.is_absolute():
            return candidate / "yujruu-os" / "dock-previews"
    return Path.home() / ".cache" / "yujruu-os" / "dock-previews"


OUTPUT_DIR = get_output_dir()


def run(command):
    try:
        return subprocess.run(command, capture_output=True, text=True, timeout=8)
    except (subprocess.TimeoutExpired, OSError):
        return None


def safe_name(address):
    return re.sub(r"[^a-zA-Z0-9_-]", "_", str(address))


def ensure_private_output_dir():
    if OUTPUT_DIR.is_symlink():
        raise PermissionError(f"Refusing symlinked preview directory: {OUTPUT_DIR}")
    OUTPUT_DIR.mkdir(mode=0o700, parents=True, exist_ok=True)
    info = OUTPUT_DIR.stat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid():
        raise PermissionError(f"Preview directory is not owned by the current user: {OUTPUT_DIR}")
    OUTPUT_DIR.chmod(0o700)


def create_thumbnail(source_path, destination_path):
    try:
        with Image.open(source_path) as source:
            source.load()
            preview = ImageOps.fit(
                source.convert("RGBA"),
                (240, 240),
                method=Image.Resampling.LANCZOS,
            )
            preview.save(destination_path, format="PNG", optimize=True)
        return True
    except (OSError, ValueError, Image.DecompressionBombError):
        return False


def capture_windows(app_class):
    previous_umask = os.umask(0o077)
    try:
        ensure_private_output_dir()
        result = run(["hyprctl", "clients", "-j"])
        if result is None or result.returncode != 0:
            return
        try:
            clients = json.loads(result.stdout)
        except json.JSONDecodeError:
            return
        if not isinstance(clients, list):
            return

        for client in clients:
            if not isinstance(client, dict) or not client.get("mapped", False):
                continue
            window_class = client.get("class", "")
            if not isinstance(window_class, str) or window_class.lower() != app_class.lower():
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
            capture_temporary = OUTPUT_DIR / f"{filename}.capture.png"
            thumbnail_temporary = OUTPUT_DIR / f"{filename}.tmp.png"
            if output.is_symlink() or capture_temporary.is_symlink() or thumbnail_temporary.is_symlink():
                continue
            geometry = f"{x},{y} {width}x{height}"
            try:
                screenshot = run(["grim", "-g", geometry, str(capture_temporary)])
                if screenshot is None or screenshot.returncode != 0:
                    continue
                if create_thumbnail(capture_temporary, thumbnail_temporary):
                    thumbnail_temporary.replace(output)
                    output.chmod(0o600)
            finally:
                for temporary_path in (capture_temporary, thumbnail_temporary):
                    if temporary_path.exists() and not temporary_path.is_symlink():
                        temporary_path.unlink()
    finally:
        os.umask(previous_umask)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(1)
    capture_windows(sys.argv[1])
