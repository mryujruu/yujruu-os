#!/usr/bin/env python3
"""Guarded interactive system update transaction with Snapper pre/post records.

This command is intentionally root-only, requires an explicit confirmation
flag, refuses non-Btrfs or unconfigured Snapper systems, and never auto-rolls
back. Pacman runs interactively without --noconfirm.
"""
from __future__ import annotations

import fcntl
import json
import os
import stat
import shutil
import subprocess
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from core.system.snapshots import SnapshotError, create_snapshot, filesystem_info


UPDATE_STATE_DIR = Path("/var/lib/yujruu-os")


class UpdateError(RuntimeError):
    pass


def _write_journal(payload: dict[str, Any], state_dir: Path | None = None) -> Path:
    if state_dir is None:
        state_dir = UPDATE_STATE_DIR
    state_dir.mkdir(parents=True, exist_ok=True, mode=0o755)
    os.chmod(state_dir, 0o755)
    directory = state_dir / "updates"
    directory.mkdir(parents=True, exist_ok=True, mode=0o755)
    os.chmod(directory, 0o755)
    destination = directory / "last-transaction.json"
    fd, temporary = tempfile.mkstemp(prefix=".update-", suffix=".tmp", dir=directory)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(payload, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temporary, 0o644)
        os.replace(temporary, destination)
    except Exception:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise
    return destination


@contextmanager
def _exclusive_update_lock():
    UPDATE_STATE_DIR.mkdir(parents=True, exist_ok=True, mode=0o755)
    os.chmod(UPDATE_STATE_DIR, 0o755)
    directory = UPDATE_STATE_DIR / "updates"
    directory.mkdir(parents=True, exist_ok=True, mode=0o755)
    os.chmod(directory, 0o755)
    lock_path = directory / "transaction.lock"
    flags = os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(lock_path, flags, 0o600)
    locked = False
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid():
            raise UpdateError("Update transaction lock is not a regular file owned by the effective user")
        os.fchmod(fd, 0o600)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            locked = True
        except BlockingIOError as error:
            raise UpdateError("Another system update transaction is already running") from error
        yield
    finally:
        if locked:
            fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)


def preflight() -> dict[str, Any]:
    if not shutil.which("pacman"):
        return {"ready": False, "reason": "pacman is not installed"}
    if not shutil.which("snapper"):
        return {"ready": False, "reason": "Snapper is not installed"}
    filesystem = filesystem_info("/")
    if not filesystem.get("available") or not filesystem.get("supportsBtrfsSnapshots"):
        return {"ready": False, "reason": "The root filesystem is not confirmed as Btrfs", "filesystem": filesystem}
    if not os.path.exists("/etc/snapper/configs/root"):
        return {"ready": False, "reason": "Snapper root configuration is missing", "filesystem": filesystem}
    return {"ready": True, "filesystem": filesystem, "snapshotConfig": "root", "packageManager": "pacman", "authorizationAvailable": shutil.which("pkexec") is not None, "terminalAvailable": shutil.which("foot") is not None}


def last_transaction(state_dir: Path = UPDATE_STATE_DIR) -> dict[str, Any]:
    path = state_dir / "updates" / "last-transaction.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"available": False, "status": "none"}
    except (OSError, UnicodeError, json.JSONDecodeError):
        return {"available": True, "status": "journal-corrupt"}
    valid_statuses = {
        "running",
        "completed",
        "failed",
        "interrupted-timeout",
        "interrupted-by-user",
        "failed-to-start",
    }
    if (
        not isinstance(data, dict)
        or type(data.get("schemaVersion")) is not int
        or data.get("schemaVersion") != 1
        or not isinstance(data.get("status"), str)
        or data.get("status") not in valid_statuses
    ):
        return {"available": True, "status": "journal-corrupt"}
    if data.get("status") == "running":
        data["status"] = "interrupted-or-power-loss"
        data["recoveryRequired"] = True
    return {"available": True, "transaction": data}


def _is_root() -> bool:
    return os.geteuid() == 0


def run_update(confirmed: bool = False, timeout: int = 3600) -> dict[str, Any]:
    if not _is_root():
        raise UpdateError("Updates require an explicitly root-run authorized helper")
    if confirmed is not True:
        raise UpdateError("Explicit confirmation is required")
    if not isinstance(timeout, int) or timeout < 60 or timeout > 7200:
        raise UpdateError("Update timeout must be between 60 and 7200 seconds")
    with _exclusive_update_lock():
        status = preflight()
        if not status["ready"]:
            raise UpdateError(status["reason"])
        try:
            before = create_snapshot("Yujruu OS pre-update", "root", "pre")
        except SnapshotError as error:
            raise UpdateError(f"Pre-update snapshot failed; update was not started: {error}") from error

        transaction: dict[str, Any] = {
            "schemaVersion": 1,
            "startedAt": int(time.time()),
            "status": "running",
            "preSnapshot": before["number"],
            "filesystem": status["filesystem"],
        }
        journal = _write_journal(transaction)
        try:
            result = subprocess.run(["pacman", "-Syu"], check=False, timeout=timeout)
            transaction["packageManagerExitCode"] = result.returncode
            transaction["status"] = "completed" if result.returncode == 0 else "failed"
            transaction["finishedAt"] = int(time.time())
        except subprocess.TimeoutExpired:
            transaction["status"] = "interrupted-timeout"
            transaction["finishedAt"] = int(time.time())
        except KeyboardInterrupt:
            transaction["status"] = "interrupted-by-user"
            transaction["finishedAt"] = int(time.time())
        except OSError as error:
            transaction["status"] = "failed-to-start"
            transaction["error"] = str(error)[:500]
            transaction["finishedAt"] = int(time.time())
        try:
            after = create_snapshot("Yujruu OS post-update", "root", "post", pre_number=before["number"])
            transaction["postSnapshot"] = after["number"]
        except SnapshotError as error:
            transaction["postSnapshotError"] = str(error)[:500]
        _write_journal(transaction)
        return {"transaction": transaction, "journal": str(journal)}


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description="Yujruu safe system update coordinator")
    parser.add_argument("--preflight", action="store_true")
    parser.add_argument("--status", action="store_true")
    parser.add_argument("--confirm-system-update", action="store_true")
    args = parser.parse_args()
    try:
        result = last_transaction() if args.status else (preflight() if args.preflight else run_update(confirmed=args.confirm_system_update))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result.get("ready", True) else 1
    except UpdateError as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
