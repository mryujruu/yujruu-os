#!/usr/bin/env python3
"""Permission-conscious adapters for NetworkManager, PipeWire, BlueZ, and Hyprland."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from typing import Any


class IntegrationError(RuntimeError):
    """A desktop integration command failed or returned invalid data."""


def _run(command: list[str], timeout: int = 5) -> str:
    if not command or not shutil.which(command[0]):
        raise IntegrationError(f"Required command is unavailable: {command[0] if command else 'unknown'}")
    try:
        result = subprocess.run(
            command,
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired as error:
        raise IntegrationError(f"{command[0]} timed out") from error
    except OSError as error:
        raise IntegrationError(f"Could not run {command[0]}: {error}") from error
    if result.returncode != 0:
        message = result.stderr.strip() or result.stdout.strip() or f"{command[0]} failed"
        raise IntegrationError(message)
    return result.stdout.strip()


def capabilities() -> dict[str, bool]:
    return {
        "networkManager": shutil.which("nmcli") is not None,
        "pipeWire": shutil.which("wpctl") is not None,
        "bluez": shutil.which("bluetoothctl") is not None,
        "hyprland": shutil.which("hyprctl") is not None,
        "powerProfiles": shutil.which("powerprofilesctl") is not None,
        "brightness": shutil.which("brightnessctl") is not None,
    }


def network_snapshot() -> dict[str, Any]:
    if not shutil.which("nmcli"):
        return {"available": False, "reason": "NetworkManager CLI (nmcli) is not installed"}
    radio = _run(["nmcli", "radio", "wifi"])
    devices = _run(["nmcli", "-t", "--escape", "no", "-f", "DEVICE,TYPE,STATE,CONNECTION", "device", "status"])
    parsed = []
    for line in devices.splitlines():
        fields = line.split(":", 3)
        if len(fields) == 4:
            parsed.append({"device": fields[0], "type": fields[1], "state": fields[2], "connection": fields[3]})
    return {"available": True, "wifiEnabled": radio.lower() == "enabled", "devices": parsed}


def audio_snapshot() -> dict[str, Any]:
    if not shutil.which("wpctl"):
        return {"available": False, "reason": "PipeWire control utility (wpctl) is not installed"}
    result: dict[str, Any] = {"available": True}
    for kind, target in (("output", "@DEFAULT_AUDIO_SINK@"), ("input", "@DEFAULT_AUDIO_SOURCE@")):
        try:
            output = _run(["wpctl", "get-volume", target])
            match = re.search(r"Volume:\s*([0-9]+(?:\.[0-9]+)?)", output)
            if not match:
                raise IntegrationError(f"Could not parse default audio {kind} volume")
            result[kind] = {
                "volume": min(1.5, max(0.0, float(match.group(1)))),
                "muted": "[MUTED]" in output.upper(),
            }
        except IntegrationError as error:
            result[kind] = {"available": False, "reason": str(error)}
    return result



def audio_devices() -> dict[str, Any]:
    """Return the current PipeWire sink/source inventory and default markers."""
    if not shutil.which("wpctl"):
        return {"available": False, "reason": "PipeWire control utility (wpctl) is not installed", "sinks": [], "sources": []}
    output = _run(["wpctl", "status", "-n"])
    devices: dict[str, list[dict[str, Any]]] = {"sinks": [], "sources": []}
    section: str | None = None
    for line in output.splitlines():
        header = re.search(r"\b(Sinks|Sources):\s*$", line.strip())
        if header:
            section = "sinks" if header.group(1) == "Sinks" else "sources"
            continue
        if re.search(r"\b(?:Filters|Streams|Devices):\s*$", line.strip()):
            section = None
            continue
        if section is None:
            continue
        match = re.match(r"^\s*[│├└─]*\s*(\*)?\s*(\d+)\.\s+(.+?)\s*$", line)
        if not match:
            continue
        identifier = int(match.group(2))
        if identifier <= 0 or identifier > 2_147_483_647:
            continue
        name = match.group(3).strip()
        if name:
            devices[section].append({
                "id": identifier,
                "name": name,
                "default": bool(match.group(1)),
            })
    return {"available": True, **devices}


def set_audio_device(kind: str, device_id: int) -> dict[str, Any]:
    if kind not in {"output", "input"}:
        raise ValueError("Audio device kind must be output or input")
    if isinstance(device_id, bool) or not isinstance(device_id, int) or not 1 <= device_id <= 2_147_483_647:
        raise ValueError("Audio device ID is invalid")
    devices = audio_devices()
    if not devices.get("available"):
        raise IntegrationError(devices.get("reason", "PipeWire device inventory is unavailable"))
    collection = "sinks" if kind == "output" else "sources"
    if not any(item["id"] == device_id for item in devices[collection]):
        raise ValueError("Choose a device ID returned by the current PipeWire inventory")
    _run(["wpctl", "set-default", str(device_id)])
    updated = audio_devices()
    if not any(item["id"] == device_id and item["default"] for item in updated.get(collection, [])):
        raise IntegrationError("PipeWire did not confirm the requested default audio device")
    return updated


def bluetooth_snapshot() -> dict[str, Any]:
    if not shutil.which("bluetoothctl"):
        return {"available": False, "reason": "BlueZ control utility (bluetoothctl) is not installed"}
    details = _run(["bluetoothctl", "show"])
    powered = re.search(r"^\s*Powered:\s*(yes|no)\s*$", details, re.MULTILINE | re.IGNORECASE)
    discovering = re.search(r"^\s*Discovering:\s*(yes|no)\s*$", details, re.MULTILINE | re.IGNORECASE)
    devices_output = _run(["bluetoothctl", "devices"])
    devices = []
    for line in devices_output.splitlines():
        match = re.match(r"^Device\s+([0-9A-Fa-f:]{17})\s+(.+)$", line)
        if match:
            devices.append({"address": match.group(1), "name": match.group(2)})
    return {
        "available": True,
        "powered": powered.group(1).lower() == "yes" if powered else False,
        "discovering": discovering.group(1).lower() == "yes" if discovering else False,
        "devices": devices,
    }


def power_profile_snapshot() -> dict[str, Any]:
    if not shutil.which("powerprofilesctl"):
        return {
            "available": False,
            "reason": "Power Profiles control utility (powerprofilesctl) is not installed",
        }
    try:
        profile = _run(["powerprofilesctl", "get"])
    except IntegrationError as error:
        return {"available": False, "reason": str(error)}
    if profile not in {"balanced", "performance", "power-saver"}:
        return {
            "available": False,
            "reason": f"Unsupported active power profile: {profile or 'empty response'}",
        }
    return {
        "available": True,
        "current": profile,
        "profiles": ["balanced", "performance", "power-saver"],
    }


def set_power_profile(profile: str) -> dict[str, Any]:
    if not isinstance(profile, str) or profile not in {"balanced", "performance", "power-saver"}:
        raise ValueError("Choose balanced, performance, or power-saver")
    _run(["powerprofilesctl", "set", profile])
    result = power_profile_snapshot()
    if not result.get("available"):
        raise IntegrationError(result.get("reason", "Could not verify the active power profile"))
    if result.get("current") != profile:
        raise IntegrationError("Power profile command completed but the requested profile is not active")
    return result


def brightness_snapshot() -> dict[str, Any]:
    if not shutil.which("brightnessctl"):
        return {"available": False, "reason": "Brightness control is unavailable: install or configure brightnessctl"}
    output = _run(["brightnessctl", "-m"])
    for line in output.splitlines():
        fields = line.split(",")
        if len(fields) >= 5:
            try:
                current, maximum = int(fields[2]), int(fields[3])
                percent_match = re.search(r"(\d+)%", fields[4])
                percent = int(percent_match.group(1)) if percent_match else round(current * 100 / maximum)
                if maximum <= 0:
                    raise ValueError("invalid maximum")
                return {"available": True, "device": fields[1], "current": current, "maximum": maximum, "percent": min(100, max(0, percent))}
            except (ValueError, ZeroDivisionError):
                continue
    raise IntegrationError("Could not parse brightnessctl output")


def set_brightness(percent: int) -> dict[str, Any]:
    if isinstance(percent, bool) or not isinstance(percent, int) or not 0 <= percent <= 100:
        raise ValueError("Brightness must be an integer between 0 and 100")
    _run(["brightnessctl", "set", f"{percent}%"])
    result = brightness_snapshot()
    if not result.get("available") or abs(result["percent"] - percent) > 2:
        raise IntegrationError(result.get("reason", "Could not verify the requested brightness"))
    return result


def hyprland_snapshot() -> dict[str, Any]:
    if not shutil.which("hyprctl"):
        return {"available": False, "reason": "Hyprland control utility (hyprctl) is not installed"}
    try:
        monitors = json.loads(_run(["hyprctl", "-j", "monitors"]))
        workspaces = json.loads(_run(["hyprctl", "-j", "workspaces"]))
        clients = json.loads(_run(["hyprctl", "-j", "clients"]))
    except json.JSONDecodeError as error:
        raise IntegrationError("Hyprland returned invalid JSON") from error
    if not all(isinstance(value, list) for value in (monitors, workspaces, clients)):
        raise IntegrationError("Hyprland returned an unexpected data structure")
    return {
        "available": True,
        "monitors": monitors,
        "workspaces": workspaces,
        "clients": clients,
    }


def set_wifi_enabled(enabled: bool) -> dict[str, Any]:
    if not isinstance(enabled, bool):
        raise ValueError("Wi-Fi state must be a boolean")
    _run(["nmcli", "radio", "wifi", "on" if enabled else "off"])
    return network_snapshot()


def set_audio_volume(kind: str, volume: float) -> dict[str, Any]:
    if kind not in {"output", "input"}:
        raise ValueError("Audio target must be output or input")
    if isinstance(volume, bool) or not isinstance(volume, (int, float)) or not 0 <= volume <= 1.5:
        raise ValueError("Volume must be between 0 and 1.5")
    target = "@DEFAULT_AUDIO_SINK@" if kind == "output" else "@DEFAULT_AUDIO_SOURCE@"
    _run(["wpctl", "set-volume", target, f"{float(volume):.2f}"])
    return audio_snapshot()


def set_audio_muted(kind: str, muted: bool) -> dict[str, Any]:
    if kind not in {"output", "input"} or not isinstance(muted, bool):
        raise ValueError("Audio target or mute state is invalid")
    target = "@DEFAULT_AUDIO_SINK@" if kind == "output" else "@DEFAULT_AUDIO_SOURCE@"
    _run(["wpctl", "set-mute", target, "1" if muted else "0"])
    return audio_snapshot()


def set_bluetooth_powered(powered: bool) -> dict[str, Any]:
    if not isinstance(powered, bool):
        raise ValueError("Bluetooth power state must be a boolean")
    _run(["bluetoothctl", "power", "on" if powered else "off"])
    return bluetooth_snapshot()


def get_layout() -> str:
    raw = _run(["hyprctl", "getoption", "general:layout", "-j"])
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as error:
        raise IntegrationError("Hyprland returned invalid layout data") from error
    layout = data.get("str")
    if layout not in {"dwindle", "master"}:
        raise IntegrationError(f"Current layout is not a supported Yujruu preset: {layout}")
    return layout


def set_layout(layout: str) -> dict[str, str]:
    if layout not in {"dwindle", "master"}:
        raise ValueError("Choose one of the supported layouts: dwindle or master")
    previous = get_layout()
    _run(["hyprctl", "keyword", "general:layout", layout])
    return {"previous": previous, "current": layout}


def snapshot() -> dict[str, Any]:
    result: dict[str, Any] = {"capabilities": capabilities(), "integrations": {}}
    readers = {
        "network": network_snapshot,
        "audio": audio_snapshot,
        "audioDevices": audio_devices,
        "bluetooth": bluetooth_snapshot,
        "hyprland": hyprland_snapshot,
        "powerProfiles": power_profile_snapshot,
        "brightness": brightness_snapshot,
    }
    for name, reader in readers.items():
        try:
            result["integrations"][name] = reader()
        except IntegrationError as error:
            result["integrations"][name] = {"available": False, "error": str(error)}
    return result


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description="Yujruu desktop integration adapter")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("snapshot")

    wifi = commands.add_parser("wifi")
    wifi.add_argument("state", choices=("on", "off"))

    volume = commands.add_parser("audio-volume")
    volume.add_argument("kind", choices=("output", "input"))
    volume.add_argument("value", type=float)

    commands.add_parser("audio-devices")
    audio_device = commands.add_parser("audio-device-set")
    audio_device.add_argument("kind", choices=("output", "input"))
    audio_device.add_argument("device_id", type=int)

    mute = commands.add_parser("audio-mute")
    mute.add_argument("kind", choices=("output", "input"))
    mute.add_argument("state", choices=("on", "off"))

    bluetooth = commands.add_parser("bluetooth")
    bluetooth.add_argument("state", choices=("on", "off"))

    commands.add_parser("layout-get")
    layout = commands.add_parser("layout-set")
    layout.add_argument("name", choices=("dwindle", "master"))

    commands.add_parser("power-profile-get")
    profile_set = commands.add_parser("power-profile-set")
    profile_set.add_argument("profile", choices=("balanced", "performance", "power-saver"))
    brightness = commands.add_parser("brightness-set")
    brightness.add_argument("percent", type=int)

    args = parser.parse_args()
    try:
        if args.command == "snapshot":
            result = snapshot()
        elif args.command == "wifi":
            result = set_wifi_enabled(args.state == "on")
        elif args.command == "audio-volume":
            result = set_audio_volume(args.kind, args.value)
        elif args.command == "audio-devices":
            result = audio_devices()
        elif args.command == "audio-device-set":
            result = set_audio_device(args.kind, args.device_id)
        elif args.command == "brightness-set":
            result = set_brightness(args.percent)
        elif args.command == "audio-mute":
            result = set_audio_muted(args.kind, args.state == "on")
        elif args.command == "bluetooth":
            result = set_bluetooth_powered(args.state == "on")
        elif args.command == "layout-get":
            result = {"current": get_layout()}
        elif args.command == "layout-set":
            result = set_layout(args.name)
        elif args.command == "power-profile-get":
            result = power_profile_snapshot()
        elif args.command == "power-profile-set":
            result = set_power_profile(args.profile)
        else:
            return 2
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (IntegrationError, ValueError) as error:
        import sys
        print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
