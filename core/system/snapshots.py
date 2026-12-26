#!/usr/bin/env python3
"""Explicit Snapper snapshot operations and read-only Btrfs checks.

Snapshot creation and rollback are root-only and require explicit confirmation.
No snapshot deletion, mount, or package installation command is exposed.
"""
from __future__ import annotations

import json
import os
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
    return {"btrfs": shutil.which("btrfs") is not None, "snapper": shutil.which("snapper") is not None, "isRoot": os.geteuid() == 0}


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


def _validate_config(config: str) -> None:
    if not isinstance(config, str) or not config.isascii() or not config.replace("-", "").replace("_", "").isalnum() or len(config) > 32:
        raise SnapshotError("Invalid Snapper configuration name")


def list_snapshots(config: str = "root") -> dict[str, Any]:
    _validate_config(config)
    if not shutil.which("snapper"):
        return {"available": False, "status": "unavailable", "reason": "Snapper is not installed"}
    code, stdout, stderr = _run(["snapper", "-c", config, "list", "--columns", "number,date,description"])
    if code != 0:
        return {"available": True, "status": "not-configured", "error": stderr or stdout}
    lines = [line for line in stdout.splitlines() if line.strip()]
    return {"available": True, "status": "ready" if len(lines) > 2 else "empty", "snapshots": lines[2:] if len(lines) > 2 else []}


def create_snapshot(description: str, config: str = "root", snapshot_type: str = "single", pre_number: int | None = None) -> dict[str, Any]:
    if os.geteuid() != 0:
        raise SnapshotError("Snapshot creation requires an explicitly root-run helper")
    if not isinstance(snapshot_type, str) or snapshot_type not in {"single", "pre", "post"}:
        raise SnapshotError("Snapshot type must be single, pre, or post")
    if not isinstance(description, str) or not description.strip() or len(description) > 120:
        raise SnapshotError("Description must contain 1 to 120 characters")
    if any(ord(char) < 32 for char in description):
        raise SnapshotError("Description contains control characters")
    _validate_config(config)
    if snapshot_type == "post" and (isinstance(pre_number, bool) or not isinstance(pre_number, int) or pre_number < 0):
        raise SnapshotError("Post snapshots require a valid pre-snapshot number")
    if snapshot_type != "post" and pre_number is not None:
        raise SnapshotError("A pre-snapshot number is only valid for post snapshots")
    if not shutil.which("snapper"):
        raise SnapshotError("Snapper is not installed")
    command = ["snapper", "-c", config, "create", "--type", snapshot_type]
    if pre_number is not None:
        command.extend(["--pre-number", str(pre_number)])
    command.extend(["--description", description, "--print-number"])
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
    create.add_argument("--pre-number", type=int)
    rollback = commands.add_parser("rollback")
    rollback.add_argument("number", type=int)
    rollback.add_argument("--config", default="root")
    rollback.add_argument("--confirm")
    args = parser.parse_args()
    try:
        if args.action == "capabilities":
            result = capabilities()
        elif args.action == "filesystem":
            result = filesystem_info(args.path)
        elif args.action == "list":
            result = list_snapshots(args.config)
        elif args.action == "create":
            result = create_snapshot(args.description, args.config, args.type, args.pre_number)
        else:
            result = rollback_snapshot(args.number, args.confirm or "", args.config)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except SnapshotError as error:
        parser.exit(1, f"Error: {error}\n")


def rollback_snapshot(number: int, confirmation: str, config: str = "root") -> dict[str, Any]:
    """Request a Snapper rollback after two explicit safety gates; never reboot."""
    if os.geteuid() != 0:
        raise SnapshotError("Snapshot rollback requires an explicitly root-run authorized helper")
    if isinstance(number, bool) or not isinstance(number, int) or number < 1:
        raise SnapshotError("Snapshot number must be a positive integer")
    _validate_config(config)
    if config != "root":
        raise SnapshotError("Rollback is restricted to the root Snapper configuration")
    expected = f"ROLLBACK ROOT SNAPSHOT {number}"
    if confirmation != expected:
        raise SnapshotError(f"Type the exact confirmation phrase: {expected}")
    filesystem = filesystem_info("/")
    if not filesystem.get("available") or not filesystem.get("supportsBtrfsSnapshots"):
        raise SnapshotError("Root filesystem is not confirmed as Btrfs; rollback refused")
    if not shutil.which("snapper"):
        raise SnapshotError("Snapper is not installed")
    code, stdout, stderr = _run(["snapper", "-c", config, "list", "--columns", "number"], timeout=20)
    if code != 0:
        raise SnapshotError(stderr or stdout or "Could not verify snapshot inventory")
    known = set()
    for line in stdout.splitlines()[2:]:
        fields = line.split()
        if fields and fields[0].isdigit():
            known.add(int(fields[0]))
    if number not in known:
        raise SnapshotError("Requested snapshot does not exist in the selected Snapper configuration")
    code, stdout, stderr = _run(["snapper", "-c", config, "rollback", str(number)], timeout=120)
    if code != 0:
        raise SnapshotError(stderr or stdout or "Snapper rollback request failed")
    return {
        "requested": True,
        "snapshot": number,
        "config": config,
        "message": "Snapper prepared the rollback. Review its output and reboot manually when the system is ready.",
        "output": stdout,
    }


if __name__ == "__main__":
    raise SystemExit(main())
