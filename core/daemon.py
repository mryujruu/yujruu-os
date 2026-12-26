#!/usr/bin/env python3
"""On-demand Yujruu user-session Core daemon on the D-Bus session bus."""

from __future__ import annotations

import asyncio
import json
import logging

from dbus_next import DBusError
from dbus_next.aio import MessageBus
from dbus_next.constants import BusType
from dbus_next.service import ServiceInterface, method, signal

from core.ipc.contracts import (
    BUS_NAME,
    CONTRACT_VERSION,
    EVENT_NAMES,
    INTERFACE_NAME,
    OBJECT_PATH,
)
from core.services.event_bus import CoreEvent, EventBus
from core.system import experience_modes

LOG = logging.getLogger("yujruu.core")


class CoreControl(ServiceInterface):
    def __init__(self, events: EventBus) -> None:
        super().__init__(INTERFACE_NAME)
        self.events = events
        for name in EVENT_NAMES:
            events.subscribe(name, self._publish_signal)

    def _publish_signal(self, event: CoreEvent) -> None:
        self.EventPublished(event.name, json.dumps(event.payload, ensure_ascii=False))

    @method()
    def Ping(self) -> "s":
        return json.dumps({"status": "ok", "contractVersion": CONTRACT_VERSION})

    @method()
    def GetCapabilities(self) -> "s":
        return json.dumps({
            "contractVersion": CONTRACT_VERSION,
            "experienceModes": experience_modes.capabilities(),
        }, ensure_ascii=False)

    @method()
    def GetExperienceMode(self) -> "s":
        return json.dumps(experience_modes.get_mode(), ensure_ascii=False)

    @method()
    def SetExperienceMode(self, mode: "s") -> "s":
        try:
            result = experience_modes.set_mode(mode)
        except (ValueError, experience_modes.ExperienceModeError) as error:
            raise DBusError("org.yujruu.Core1.Error.ModeChangeFailed", str(error)) from error
        self.events.publish("org.yujruu.Core1.ExperienceModeChanged", result)
        return json.dumps(result, ensure_ascii=False)

    @method()
    def SetFullExperienceEnabled(self, enabled: "b") -> "s":
        try:
            result = experience_modes.set_full_experience(enabled)
        except (ValueError, experience_modes.ExperienceModeError) as error:
            raise DBusError("org.yujruu.Core1.Error.FullExperienceChangeFailed", str(error)) from error
        self.events.publish("org.yujruu.Core1.SystemStateChanged", result)
        return json.dumps(result, ensure_ascii=False)

    @signal()
    def EventPublished(self, name: "s", payload: "s") -> "ss":
        return [name, payload]


async def serve() -> None:
    events = EventBus()
    interface = CoreControl(events)
    bus = await MessageBus(bus_type=BusType.SESSION).connect()
    bus.export(OBJECT_PATH, interface)
    await bus.request_name(BUS_NAME)
    LOG.info("Yujruu Core is available on the user session bus")
    try:
        await asyncio.Future()
    finally:
        bus.disconnect()


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    try:
        asyncio.run(serve())
    except KeyboardInterrupt:
        return 0
    except Exception:
        LOG.exception("Yujruu Core daemon failed")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
