#!/usr/bin/env python3
"""Read-only update, recovery capability, and diagnostic probes."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from core.paths import STATE_DIR
from typing import Any


class ReliabilityError(RuntimeError):
    pass


def _run(command: list[str], timeout: int = 10) -> tuple[int, str, str]:
    if not command or not shutil.which(command[0]):
        raise ReliabilityError(f"Required command is unavailable: {command[0] if command else 'unknown'}")
    try:
        result = subprocess.run(command, check=False, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired as error:
        raise ReliabilityError(f"{command[0]} timed out") from error
    except OSError as error:
        raise ReliabilityError(f"Could not run {command[0]}: {error}") from error
    return result.returncode, result.stdout.strip(), result.stderr.strip()


def capabilities() -> dict[str, bool]:
    return {
        "checkupdates": shutil.which("checkupdates") is not None,
        "pacman": shutil.which("pacman") is not None,
        "snapper": shutil.which("snapper") is not None,
        "btrfs": shutil.which("btrfs") is not None,
        "systemctl": shutil.which("systemctl") is not None,
        "journalctl": shutil.which("journalctl") is not None,
    }


def check_updates() -> dict[str, Any]:
    if not shutil.which("checkupdates"):
        return {
            "available": False,
            "status": "unavailable",
            "reason": "Install pacman-contrib to use checkupdates.",
            "packages": [],
        }
    code, stdout, stderr = _run(["checkupdates"], timeout=90)
    if code == 2 and not stdout:
        return {"available": True, "status": "up-to-date", "packages": [], "count": 0}
    if code != 0:
        return {
            "available": True,
            "status": "error",
            "packages": [],
            "count": 0,
            "error": stderr or stdout or f"checkupdates exited with code {code}",
        }
    packages = [line.strip() for line in stdout.splitlines() if line.strip()]
    return {"available": True, "status": "updates-available" if packages else "up-to-date", "packages": packages, "count": len(packages)}


def recovery_status() -> dict[str, Any]:
    if not shutil.which("snapper"):
        return {"available": False, "status": "unavailable", "reason": "Snapper is not installed"}
    code, stdout, stderr = _run(["snapper", "-c", "root", "list", "--columns", "number,date,description"], timeout=15)
    if code != 0:
        return {"available": True, "status": "not-configured", "error": stderr or stdout}
    lines = [line for line in stdout.splitlines() if line.strip()]
    return {"available": True, "status": "ready" if len(lines) > 2 else "empty", "snapshots": lines[2:] if len(lines) > 2 else []}


_SECRET_PATTERNS = (
    re.compile(r"(?i)(password|passwd|psk|token|secret|authorization)(\s*[:=]\s*)([^\s,;]+)"),
    re.compile(r"(?i)(wifi|wireless).{0,40}(password|psk)(\s*[:=]\s*)([^\s,;]+)"),
)


def redact_diagnostics(value: str, home: str | None = None) -> str:
    result = value
    result = _SECRET_PATTERNS[0].sub(
        lambda match: match.group(1) + match.group(2) + "[REDACTED]", result
    )
    result = _SECRET_PATTERNS[1].sub(
        lambda match: match.group(1) + match.group(2) + match.group(3) + "[REDACTED]",
        result,
    )
    home_path = str(Path.home()) if home is None else home
    if home_path:
        result = result.replace(home_path, "~")
    return result


def collect_diagnostics() -> dict[str, Any]:
    probes: dict[str, list[str]] = {
        "kernel": ["uname", "-r"],
        "failedUnits": ["systemctl", "--failed", "--no-legend", "--plain"],
        "network": ["nmcli", "general", "status"],
        "audio": ["wpctl", "status"],
        "bluetooth": ["bluetoothctl", "show"],
    }
    results: dict[str, Any] = {"capabilities": capabilities(), "probes": {}}
    for name, command in probes.items():
        if not shutil.which(command[0]):
            results["probes"][name] = {"available": False, "output": ""}
            continue
        try:
            code, stdout, stderr = _run(command, timeout=8)
            results["probes"][name] = {
                "available": True,
                "exitCode": code,
                "output": redact_diagnostics(stdout or stderr),
            }
        except ReliabilityError as error:
            results["probes"][name] = {"available": False, "error": redact_diagnostics(str(error)), "output": ""}
    return results


def export_diagnostics() -> dict[str, str]:
    """Write a sanitized diagnostic bundle under the private XDG state directory."""
    directory = STATE_DIR / "diagnostics"
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(directory, 0o700)
    payload = collect_diagnostics()
    destination = directory / "diagnostics.json"
    fd, temporary = tempfile.mkstemp(prefix=".diagnostics-", suffix=".tmp", dir=directory)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(payload, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temporary, 0o600)
        os.replace(temporary, destination)
    except Exception:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise
    return {"status": "exported", "path": str(destination)}

def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description="Yujruu system reliability probes")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("capabilities")
    commands.add_parser("updates")
    commands.add_parser("recovery")
    commands.add_parser("diagnostics")
    commands.add_parser("export-diagnostics")
    args = parser.parse_args()
    if args.command == "capabilities":
        result = capabilities()
    elif args.command == "updates":
        result = check_updates()
    elif args.command == "recovery":
        result = recovery_status()
    elif args.command == "export-diagnostics":
        result = export_diagnostics()
    else:
        result = collect_diagnostics()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
