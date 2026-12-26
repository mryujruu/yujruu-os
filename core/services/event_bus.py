"""Small in-process event dispatcher using the public IPC event contract."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
import json
import time
import threading
from typing import Any, Callable

from core.ipc.contracts import validate_event


@dataclass(frozen=True)
class CoreEvent:
    name: str
    payload: dict[str, Any]
    sequence: int
    timestamp: float


class EventBus:
    def __init__(self) -> None:
        self._subscribers: dict[str, list[Callable[[CoreEvent], None]]] = defaultdict(list)
        self._sequence = 0
        self._lock = threading.RLock()

    def subscribe(self, name: str, callback: Callable[[CoreEvent], None]) -> Callable[[], None]:
        validate_event(name, {})
        if not callable(callback):
            raise TypeError("Event subscriber must be callable")
        with self._lock:
            self._subscribers[name].append(callback)

        def unsubscribe() -> None:
            with self._lock:
                subscribers = self._subscribers.get(name, [])
                if callback in subscribers:
                    subscribers.remove(callback)
        return unsubscribe

    def publish(self, name: str, payload: dict[str, Any]) -> CoreEvent:
        encoded = validate_event(name, payload)
        with self._lock:
            self._sequence += 1
            event = CoreEvent(name=name, payload=json.loads(encoded), sequence=self._sequence, timestamp=time.time())
            for callback in tuple(self._subscribers.get(name, ())):
                try:
                    callback(event)
                except Exception:
                    # One consumer must not break delivery to other subscribers.
                    continue
            return event
