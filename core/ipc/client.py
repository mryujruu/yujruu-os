#!/usr/bin/env python3
"""One-shot client for the documented Yujruu Core user-session D-Bus API."""

from __future__ import annotations

import argparse
import asyncio
import json
from typing import Any

from dbus_next.aio import MessageBus
from dbus_next.constants import BusType

from core.ipc.contracts import BUS_NAME, INTERFACE_NAME, OBJECT_PATH


async def _call(method_name: str, *arguments: str) -> dict[str, Any]:
    bus = await MessageBus(bus_type=BusType.SESSION).connect()
    try:
        introspection = await bus.introspect(BUS_NAME, OBJECT_PATH)
        proxy = bus.get_proxy_object(BUS_NAME, OBJECT_PATH, introspection)
        interface = proxy.get_interface(INTERFACE_NAME)
        method = getattr(interface, method_name)
        raw = await method(*arguments)
        result = json.loads(raw)
        if not isinstance(result, dict):
            raise RuntimeError("Core returned an invalid response object")
        return result
    finally:
        bus.disconnect()


def main() -> int:
    parser = argparse.ArgumentParser(description="Yujruu Core D-Bus client")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("ping")
    commands.add_parser("status")
    commands.add_parser("capabilities")
    switch = commands.add_parser("set-mode")
    switch.add_argument("mode", choices=("daily", "hybrid-gaming"))
    full = commands.add_parser("set-full-experience")
    full.add_argument("state", choices=("on", "off"))
    args = parser.parse_args()

    method_names = {
        "ping": "call_ping",
        "status": "call_get_experience_mode",
        "capabilities": "call_get_capabilities",
        "set-mode": "call_set_experience_mode",
        "set-full-experience": "call_set_full_experience_enabled",
    }
    arguments = (args.mode,) if args.command == "set-mode" else ((args.state == "on",) if args.command == "set-full-experience" else ())
    try:
        result = asyncio.run(_call(method_names[args.command], *arguments))
    except Exception as error:
        parser.exit(1, f"Core D-Bus request failed: {error}\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
