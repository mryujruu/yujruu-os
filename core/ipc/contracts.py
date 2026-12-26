"""Stable, versioned message contracts for the Yujruu user-session bus."""

from __future__ import annotations

import json
from typing import Any

BUS_NAME = "org.yujruu.Core1"
OBJECT_PATH = "/org/yujruu/Core1"
INTERFACE_NAME = "org.yujruu.Core1.Control"
CONTRACT_VERSION = 1
MAX_EVENT_BYTES = 65_536

EVENT_NAMES = frozenset({
    "org.yujruu.Core1.ExperienceModeChanged",
    "org.yujruu.Core1.SystemStateChanged",
    "org.yujruu.Core1.UpdateStatusChanged",
    "org.yujruu.Core1.DiagnosticsReady",
})


class ContractError(ValueError):
    """An IPC payload does not match the published contract."""


def validate_event(name: str, payload: dict[str, Any]) -> str:
    if not isinstance(name, str) or name not in EVENT_NAMES:
        raise ContractError("Unknown Yujruu event name")
    if not isinstance(payload, dict):
        raise ContractError("Event payload must be a JSON object")
    try:
        encoded = json.dumps(payload, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    except (TypeError, ValueError) as error:
        raise ContractError("Event payload must contain JSON-compatible values") from error
    if len(encoded.encode("utf-8")) > MAX_EVENT_BYTES:
        raise ContractError("Event payload exceeds the size limit")
    return encoded
