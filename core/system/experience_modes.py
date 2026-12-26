#!/usr/bin/env python3
"""Reversible user-session experience modes; never changes protected services."""

from __future__ import annotations

import json
import os
import tempfile
import time
from pathlib import Path
from typing import Any

from core.integrations import desktop
from core.paths import STATE_DIR

STATE_FILE = STATE_DIR / "experience-mode.json"
SCHEMA_VERSION = 1
VALID_MODES = frozenset({"daily", "hybrid-gaming"})


class ExperienceModeError(RuntimeError):
    pass


def _default_state() -> dict[str, Any]:
    return {
        "schemaVersion": SCHEMA_VERSION,
        "mode": "daily",
        "fullExperienceEnabled": True,
        "updatedAt": None,
        "ownedSettings": {},
        "warnings": [],
    }


def _load_state() -> dict[str, Any]:
    if not STATE_FILE.exists():
        return _default_state()
    try:
        data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise ExperienceModeError(f"Cannot read experience-mode state: {error}") from error
    if (
        not isinstance(data, dict)
        or type(data.get("schemaVersion")) is not int
        or data.get("schemaVersion") != SCHEMA_VERSION
        or data.get("mode") not in VALID_MODES
        or type(data.get("fullExperienceEnabled", True)) is not bool
        or not isinstance(data.get("ownedSettings"), dict)
        or not isinstance(data.get("warnings"), list)
    ):
        raise ExperienceModeError("Experience-mode state has an unsupported or invalid schema")
    data.setdefault("fullExperienceEnabled", True)
    return data


def _save_state(data: dict[str, Any]) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(STATE_FILE.parent, 0o700)
    fd, temporary = tempfile.mkstemp(prefix=".experience-mode-", suffix=".tmp", dir=STATE_FILE.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(data, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temporary, 0o600)
        os.replace(temporary, STATE_FILE)
    except Exception:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise


def capabilities() -> dict[str, Any]:
    power = desktop.power_profile_snapshot()
    return {
        "modes": ["daily", "hybrid-gaming"],
        "fullExperienceSwitch": True,
        "powerProfile": power,
        "reversible": True,
        "protectedServicesAreUntouched": True,
    }


def get_mode() -> dict[str, Any]:
    state = _load_state()
    return {
        "mode": state["mode"],
        "fullExperienceEnabled": state["fullExperienceEnabled"],
        "updatedAt": state["updatedAt"],
        "ownedSettings": state["ownedSettings"],
        "warnings": list(state["warnings"]),
    }


def set_full_experience(enabled: bool) -> dict[str, Any]:
    if type(enabled) is not bool:
        raise ValueError("Full Experience Switch state must be a boolean")
    state = _load_state()
    state["fullExperienceEnabled"] = enabled
    state["updatedAt"] = time.time()
    _save_state(state)
    return get_mode()


def _enter_gaming(state: dict[str, Any]) -> dict[str, Any]:
    next_state = _default_state()
    next_state["mode"] = "hybrid-gaming"
    next_state["fullExperienceEnabled"] = state.get("fullExperienceEnabled", True)
    next_state["updatedAt"] = time.time()
    power = desktop.power_profile_snapshot()
    if not power.get("available"):
        next_state["warnings"].append(power.get("reason", "Power profile control is unavailable"))
    else:
        previous = power["current"]
        if previous != "performance":
            try:
                desktop.set_power_profile("performance")
            except Exception as error:
                # If the command changed the value before reporting failure, restore it.
                try:
                    observed = desktop.power_profile_snapshot()
                    if observed.get("available") and observed.get("current") == "performance":
                        desktop.set_power_profile(previous)
                except Exception:
                    pass
                raise ExperienceModeError(f"Could not activate the gaming power profile: {error}") from error
            next_state["ownedSettings"]["powerProfile"] = {
                "previous": previous,
                "applied": "performance",
            }
    try:
        _save_state(next_state)
    except Exception:
        if "powerProfile" in next_state["ownedSettings"]:
            try:
                observed = desktop.power_profile_snapshot()
                if observed.get("available") and observed.get("current") == "performance":
                    desktop.set_power_profile(next_state["ownedSettings"]["powerProfile"]["previous"])
            except Exception:
                pass
        raise
    return get_mode()


def _leave_gaming(state: dict[str, Any]) -> dict[str, Any]:
    owned = state.get("ownedSettings", {})
    power_owned = owned.get("powerProfile")
    warnings: list[str] = []
    if isinstance(power_owned, dict):
        previous = power_owned.get("previous")
        applied = power_owned.get("applied")
        try:
            current = desktop.power_profile_snapshot()
        except Exception as error:
            raise ExperienceModeError(f"Could not inspect the current power profile: {error}") from error
        if current.get("available") and current.get("current") == applied:
            try:
                desktop.set_power_profile(previous)
            except Exception as error:
                raise ExperienceModeError(f"Could not restore the previous power profile: {error}") from error
        elif not current.get("available"):
            warnings.append(current.get("reason", "Could not verify the power profile; left it untouched"))
        else:
            warnings.append("Power profile changed outside Gaming Mode; left the user's newer value untouched")
    next_state = _default_state()
    next_state["fullExperienceEnabled"] = state.get("fullExperienceEnabled", True)
    next_state["updatedAt"] = time.time()
    next_state["warnings"] = warnings
    try:
        _save_state(next_state)
    except Exception:
        if isinstance(power_owned, dict) and current.get("available") and current.get("current") == power_owned.get("previous"):
            try:
                desktop.set_power_profile(power_owned.get("applied"))
            except Exception:
                pass
        raise
    return get_mode()


def set_mode(mode: str) -> dict[str, Any]:
    if not isinstance(mode, str) or mode not in VALID_MODES:
        raise ValueError("Choose daily or hybrid-gaming")
    current = _load_state()
    if current["mode"] == mode:
        return get_mode()
    if mode == "hybrid-gaming":
        return _enter_gaming(current)
    return _leave_gaming(current)
