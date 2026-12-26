#!/usr/bin/env python3
"""Read-only, privacy-conscious hardware inventory for Hardware Center."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

from core.system_monitor import read_memory


class HardwareError(RuntimeError):
    pass


def _run(command: list[str], timeout: int = 8) -> tuple[int, str, str]:
    if not command or not shutil.which(command[0]):
        raise HardwareError(f"Required utility unavailable: {command[0] if command else 'unknown'}")
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=timeout, check=False)
    except subprocess.TimeoutExpired as error:
        raise HardwareError(f"{command[0]} timed out") from error
    except OSError as error:
        raise HardwareError(f"Could not run {command[0]}: {error}") from error
    return result.returncode, result.stdout.strip(), result.stderr.strip()


def _read_dmi(name: str) -> str | None:
    allowed = {"sys_vendor", "product_name", "board_vendor", "board_name", "bios_vendor", "bios_version", "bios_date"}
    if name not in allowed:
        raise ValueError("Unsupported DMI field")
    try:
        value = (Path("/sys/class/dmi/id") / name).read_text(encoding="utf-8").strip()
    except OSError:
        return None
    return value[:160] or None


def cpu_info() -> dict[str, Any]:
    if not shutil.which("lscpu"):
        return {"available": False, "reason": "lscpu is not installed"}
    code, stdout, stderr = _run(["lscpu", "--json"])
    if code != 0:
        return {"available": False, "error": stderr or stdout}
    try:
        entries = json.loads(stdout).get("lscpu", [])
        values = {str(item.get("field", "")).rstrip(":"): str(item.get("data", "")).strip() for item in entries}
    except (json.JSONDecodeError, AttributeError, TypeError):
        return {"available": False, "error": "lscpu returned invalid JSON"}
    keys = ("Model name", "Architecture", "CPU(s)", "Thread(s) per core", "Core(s) per socket", "Socket(s)", "CPU max MHz")
    return {"available": True, "details": {key: values[key] for key in keys if key in values}}


def memory_info() -> dict[str, Any] | None:
    """Reuse the shared System Monitor memory collector."""
    return read_memory()


def storage_info() -> dict[str, Any]:
    if not shutil.which("lsblk"):
        return {"available": False, "reason": "lsblk is not installed"}
    code, stdout, stderr = _run(["lsblk", "--json", "--bytes", "--output", "NAME,SIZE,TYPE,FSTYPE,MOUNTPOINT,MODEL"])
    if code != 0:
        return {"available": False, "error": stderr or stdout}
    try:
        devices = json.loads(stdout).get("blockdevices", [])
    except (json.JSONDecodeError, AttributeError):
        return {"available": False, "error": "lsblk returned invalid JSON"}

    def clean(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
        result = []
        for item in items:
            if not isinstance(item, dict):
                continue
            result.append({
                "name": str(item.get("name") or "")[:80],
                "sizeBytes": int(item.get("size") or 0),
                "type": str(item.get("type") or "")[:32],
                "filesystem": str(item.get("fstype") or "")[:32],
                "mountpoint": str(item.get("mountpoint") or "")[:240],
                "model": str(item.get("model") or "")[:160],
                "children": clean(item.get("children") or []),
            })
        return result
    return {"available": True, "devices": clean(devices)}


def graphics_info() -> dict[str, Any]:
    if not shutil.which("lspci"):
        return {"available": False, "reason": "lspci is not installed"}
    code, stdout, stderr = _run(["lspci", "-mm"])
    if code != 0:
        return {"available": False, "error": stderr or stdout}
    lines = [line.strip() for line in stdout.splitlines() if any(token in line.lower() for token in ("vga compatible controller", "3d controller", "display controller"))]
    return {"available": True, "controllers": lines[:16]}


def snapshot() -> dict[str, Any]:
    dmi = {key: _read_dmi(key) for key in ("sys_vendor", "product_name", "board_vendor", "board_name", "bios_vendor", "bios_version", "bios_date")}
    return {
        "firmware": {key: value for key, value in dmi.items() if value},
        "cpu": cpu_info(),
        "memory": memory_info(),
        "graphics": graphics_info(),
        "storage": storage_info(),
        "privacy": {"serialNumbersCollected": False, "macAddressesCollected": False},
    }


def main() -> int:
    print(json.dumps(snapshot(), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
