#!/usr/bin/env python3
"""Wayland screenshot helper using grim/slurp with safe output handling."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any


class ScreenshotError(RuntimeError):
    pass


def capabilities() -> dict[str, bool]:
    return {"grim": shutil.which("grim") is not None, "slurp": shutil.which("slurp") is not None, "wl-copy": shutil.which("wl-copy") is not None}


def capture(mode: str = "fullscreen", copy_to_clipboard: bool = False, output_dir: Path | None = None) -> dict[str, Any]:
    if mode not in {"fullscreen", "region"}:
        raise ScreenshotError("Choose fullscreen or region")
    if not shutil.which("grim"):
        raise ScreenshotError("grim is not installed")
    if mode == "region" and not shutil.which("slurp"):
        raise ScreenshotError("slurp is required for region capture")
    destination = Path(output_dir) if output_dir else Path.home() / "Pictures" / "Screenshots"
    destination.mkdir(parents=True, exist_ok=True, mode=0o700)
    if destination.is_symlink() or not destination.is_dir():
        raise ScreenshotError("Screenshot destination must be a regular directory")
    stamp = time.strftime("%Y%m%d-%H%M%S", time.localtime())
    output = destination / f"yujruu-{stamp}-{time.time_ns()}.png"
    command = ["grim"]
    if mode == "region":
        try:
            selection = subprocess.run(["slurp"], capture_output=True, text=True, timeout=30, check=False)
        except (subprocess.TimeoutExpired, OSError) as error:
            raise ScreenshotError(f"Region selection failed: {error}") from error
        geometry = selection.stdout.strip()
        if selection.returncode != 0 or not geometry:
            return {"captured": False, "cancelled": True}
        if len(geometry) > 128 or any(ord(char) < 32 for char in geometry):
            raise ScreenshotError("Region selector returned invalid geometry")
        command.extend(["-g", geometry])
    command.append(str(output))
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=30, check=False)
    except (subprocess.TimeoutExpired, OSError) as error:
        raise ScreenshotError(f"Screenshot capture failed: {error}") from error
    if result.returncode != 0 or not output.is_file():
        output.unlink(missing_ok=True)
        raise ScreenshotError(result.stderr.strip() or "grim did not create the screenshot")
    with output.open("rb") as image_file:
        signature = image_file.read(8)
    if signature != b"\x89PNG\r\n\x1a\n":
        output.unlink(missing_ok=True)
        raise ScreenshotError("grim output is not a valid PNG file")
    os.chmod(output, 0o600)
    copied = False
    warning = None
    if copy_to_clipboard:
        if not shutil.which("wl-copy"):
            warning = "Screenshot saved, but wl-copy is unavailable"
        else:
            try:
                result = subprocess.run(["wl-copy", "--type", "image/png"], input=output.read_bytes(), capture_output=True, timeout=10, check=False)
                copied = result.returncode == 0
                if not copied:
                    warning = result.stderr.decode("utf-8", "replace")[:300] or "Clipboard copy failed"
            except (subprocess.TimeoutExpired, OSError) as error:
                warning = f"Screenshot saved, but clipboard copy failed: {error}"
    return {"captured": True, "path": str(output), "mode": mode, "copiedToClipboard": copied, "warning": warning}


def main() -> int:
    parser = argparse.ArgumentParser(description="Yujruu Wayland screenshot tool")
    parser.add_argument("mode", choices=("fullscreen", "region"), nargs="?", default="fullscreen")
    parser.add_argument("--copy", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(capture(args.mode, args.copy), ensure_ascii=False, indent=2))
        return 0
    except ScreenshotError as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
