#!/usr/bin/env python3
"""Explicit, root-only Snapper snapshot creation and read-only Btrfs checks.

No rollback, deletion, mount, or package installation command is exposed.
"""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any


class SnapshotError(RuntimeError):
    pass


def _run(command: list[str], timeout: int = 20) -> tuple[int, str, str]:
    if not command or not shutil.which(command[0]):
        raise SnapshotError(f"Required command unavailable: {command[0] if command else 'unknown'}")
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=timeout, check=False)
    except subprocess.TimeoutExpired as error:
        raise SnapshotError(f"{command[0]} timed out") from error
    except OSError as error:
        raise SnapshotError(f"Cannot execute {command[0]}: {error}") from error
    return result.returncode, result.stdout.strip(), result.stderr.strip()


def capabilities() -> dict[str, Any]:
    return {
        "btrfs": shutil.which("btrfs") is not None,
        "snapper": shutil.which("snapper") is not None,
        "isRoot": hasattr(__import__("os"), "geteuid") and __import__("os").geteuid() == 0,
    }


def filesystem_info(path: str | Path = "/") -> dict[str, Any]:
    if not shutil.which("findmnt"):
        return {"available": False, "reason": "findmnt is not installed"}
    code, stdout, stderr = _run(["findmnt", "-n", "-o", "FSTYPE,SOURCE,TARGET", "--target", str(path)])
    if code != 0:
        return {"available": False, "error": stderr or stdout}
    fields = stdout.split(None, 2)
    if len(fields) != 3:
        return {"available": False, "error": "Unexpected findmnt output"}
    return {"available": True, "filesystem": fields[0], "source": fields[1], "mountpoint": fields[2], "supportsBtrfsSnapshots": fields[0] == "btrfs"}


def list_snapshots(config: str = "root") -> dict[str, Any]:
    if not config.isascii() or not config.replace("-", "").replace("_", "").isalnum() or len(config) > 32:
        raise SnapshotError("Invalid Snapper configuration name")
    if not shutil.which("snapper"):
        return {"available": False, "status": "unavailable", "reason": "Snapper is not installed"}
    code, stdout, stderr = _run(["snapper", "-c", config, "list", "--columns", "number,date,description"])
    if code != 0:
        return {"available": True, "status": "not-configured", "error": stderr or stdout}
    lines = [line for line in stdout.splitlines() if line.strip()]
    return {"available": True, "status": "ready" if len(lines) > 2 else "empty", "snapshots": lines[2:] if len(lines) > 2 else []}


def create_snapshot(description: str, config: str = "root", snapshot_type: str = "single") -> dict[str, Any]:
    if not hasattr(__import__("os"), "geteuid") or __import__("os").geteuid() != 0:
        raise SnapshotError("Snapshot creation requires an explicitly root-run helper")
    if snapshot_type not in {"single", "pre", "post"}:
        raise SnapshotError("Snapshot type must be single, pre, or post")
    if not isinstance(description, str) or not description.strip() or len(description) > 120:
        raise SnapshotError("Description must contain 1 to 120 characters")
    if any(ord(char) < 32 for char in description):
        raise SnapshotError("Description contains control characters")
    if not config.isascii() or not config.replace("-", "").replace("_", "").isalnum() or len(config) > 32:
        raise SnapshotError("Invalid Snapper configuration name")
    if not shutil.which("snapper"):
        raise SnapshotError("Snapper is not installed")
    command = ["snapper", "-c", config, "create", "--type", snapshot_type, "--description", description, "--print-number"]
    code, stdout, stderr = _run(command, timeout=30)
    if code != 0:
        raise SnapshotError(stderr or stdout or "Snapper snapshot creation failed")
    number = stdout.strip().splitlines()[-1] if stdout.strip() else ""
    if not number.isdigit():
        raise SnapshotError("Snapper returned an invalid snapshot number")
    return {"created": True, "number": int(number), "config": config, "type": snapshot_type, "description": description}


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description="Yujruu Btrfs/Snapper snapshot operations")
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("capabilities")
    info = commands.add_parser("filesystem")
    info.add_argument("--path", default="/")
    listing = commands.add_parser("list")
    listing.add_argument("--config", default="root")
    create = commands.add_parser("create")
    create.add_argument("description")
    create.add_argument("--config", default="root")
    create.add_argument("--type", choices=("single", "pre", "post"), default="single")
    args = parser.parse_args()
    try:
        if args.action == "capabilities":
            result = capabilities()
        elif args.action == "filesystem":
            result = filesystem_info(args.path)
        elif args.action == "list":
            result = list_snapshots(args.config)
        else:
            result = create_snapshot(args.description, args.config, args.type)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except SnapshotError as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
