#!/usr/bin/env python3
"""Read-only inspection of the session D-Bus notification name owner."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
from typing import Any


def inspect_notification_owner(shell_pid: int) -> dict[str, Any]:
    if isinstance(shell_pid, bool) or not isinstance(shell_pid, int) or shell_pid <= 0:
        raise ValueError("Quickshell PID must be a positive integer")

    busctl = shutil.which("busctl")
    if not busctl:
        return {
            "available": False,
            "status": "unavailable",
            "reason": "busctl is not installed; notification ownership cannot be inspected",
        }

    try:
        result = subprocess.run(
            [busctl, "--user", "status", "org.freedesktop.Notifications"],
            check=False,
            capture_output=True,
            text=True,
            timeout=3,
        )
    except subprocess.TimeoutExpired:
        return {
            "available": False,
            "status": "unavailable",
            "reason": "Timed out while checking the notification D-Bus owner",
        }
    except OSError as error:
        return {
            "available": False,
            "status": "unavailable",
            "reason": f"Could not inspect the notification D-Bus owner: {error}",
        }

    if result.returncode != 0:
        message = (result.stderr or result.stdout or "").strip()
        normalized = message.lower()
        no_owner = any(
            marker in normalized
            for marker in (
                "not provided by any .service files",
                "does not exist",
                "has no owner",
                "not currently owned",
            )
        )
        if no_owner:
            return {
                "available": True,
                "status": "unowned",
                "registered": False,
                "ownerPid": None,
                "ownerComm": None,
                "reason": "No process currently owns org.freedesktop.Notifications",
            }
        return {
            "available": False,
            "status": "unavailable",
            "reason": message or "busctl could not query the notification D-Bus name",
        }

    output = result.stdout
    pid_match = re.search(r"^\s*PID=(\d+)\s*$", output, re.MULTILINE)
    comm_match = re.search(r"^\s*Comm=(.+?)\s*$", output, re.MULTILINE)
    if not pid_match:
        return {
            "available": False,
            "status": "unknown",
            "reason": "busctl returned owner information without a PID",
        }

    owner_pid = int(pid_match.group(1))
    owner_comm = comm_match.group(1) if comm_match else "unknown"
    owned_by_shell = owner_pid == shell_pid
    return {
        "available": True,
        "status": "owned-by-current-shell" if owned_by_shell else "owned-by-other-process",
        "registered": True,
        "ownedByCurrentShell": owned_by_shell,
        "ownerPid": owner_pid,
        "ownerComm": owner_comm,
        "reason": (
            "The current Yujruu Quickshell process owns the notification D-Bus name"
            if owned_by_shell
            else "Another process owns the notification D-Bus name; it was not stopped or replaced"
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect the session notification D-Bus owner")
    parser.add_argument("--shell-pid", type=int, required=True)
    args = parser.parse_args()
    try:
        result = inspect_notification_owner(args.shell_pid)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result.get("available") else 1


if __name__ == "__main__":
    raise SystemExit(main())
