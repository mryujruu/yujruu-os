#!/usr/bin/env python3
"""Explicit, allowlisted session actions for the Yujruu Session Drawer."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
from typing import Any


class SessionActionError(RuntimeError):
    """A session action is unavailable or failed."""


ACTIONS = {
    "lock": ("loginctl", "lock-session"),
    "logout": ("loginctl", "terminate-session"),
    "suspend": ("systemctl", "suspend"),
    "reboot": ("systemctl", "reboot"),
    "shutdown": ("systemctl", "poweroff"),
}


def _session_id(environ: dict[str, str]) -> str:
    value = environ.get("XDG_SESSION_ID", "").strip()
    return value if re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", value) else ""


def capabilities(environ: dict[str, str] | None = None) -> dict[str, Any]:
    env = os.environ if environ is None else environ
    session_id = _session_id(env)
    loginctl = shutil.which("loginctl")
    systemctl = shutil.which("systemctl")
    return {
        "lock": bool(loginctl and session_id),
        "logout": bool(loginctl and session_id),
        "suspend": bool(systemctl),
        "reboot": bool(systemctl),
        "shutdown": bool(systemctl),
        "sessionIdAvailable": bool(session_id),
    }


def run_action(
    action: str,
    *,
    environ: dict[str, str] | None = None,
    runner=subprocess.run,
) -> dict[str, str]:
    if not isinstance(action, str) or action not in ACTIONS:
        raise ValueError("Choose lock, logout, suspend, reboot, or shutdown")

    env = os.environ if environ is None else environ
    executable, operation = ACTIONS[action]
    path = shutil.which(executable)
    if not path:
        raise SessionActionError(f"Required command is unavailable: {executable}")

    command = [path, operation]
    if action in {"lock", "logout"}:
        session_id = _session_id(env)
        if not session_id:
            raise SessionActionError("The current desktop session ID is unavailable or invalid")
        command.append(session_id)

    try:
        result = runner(
            command,
            check=False,
            capture_output=True,
            text=True,
            timeout=8,
        )
    except subprocess.TimeoutExpired as error:
        raise SessionActionError(f"{action} request timed out") from error
    except OSError as error:
        raise SessionActionError(f"Could not run {executable}: {error}") from error

    if result.returncode != 0:
        message = (result.stderr or result.stdout or "").strip()
        raise SessionActionError(message or f"{action} request failed")

    return {"action": action, "status": "requested"}


def main() -> int:
    parser = argparse.ArgumentParser(description="Yujruu session action adapter")
    subparsers = parser.add_subparsers(dest="action", required=True)
    subparsers.add_parser("snapshot")
    for action in ACTIONS:
        subparsers.add_parser(action)
    args = parser.parse_args()

    try:
        result = capabilities() if args.action == "snapshot" else run_action(args.action)
        print(json.dumps(result, ensure_ascii=False))
        return 0
    except (SessionActionError, ValueError) as error:
        import sys
        print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
