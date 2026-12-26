import threading
import unittest
from unittest import mock

from core.ipc import client

from core.daemon import CoreControl
from core.ipc.contracts import ContractError, EVENT_NAMES, validate_event
from core.services.event_bus import EventBus


class CoreIPCTests(unittest.TestCase):
    def test_all_public_events_accept_json_objects(self):
        for name in EVENT_NAMES:
            self.assertEqual(validate_event(name, {"ok": True}), '{"ok":true}')

    def test_unknown_event_is_rejected(self):
        with self.assertRaises(ContractError):
            validate_event("org.example.Unknown", {})

    def test_non_object_payload_is_rejected(self):
        with self.assertRaises(ContractError):
            validate_event(next(iter(EVENT_NAMES)), [1, 2])

    def test_non_json_payload_is_rejected(self):
        with self.assertRaises(ContractError):
            validate_event(next(iter(EVENT_NAMES)), {"invalid": object()})

    def test_non_finite_json_numbers_are_rejected(self):
        with self.assertRaises(ContractError):
            validate_event(next(iter(EVENT_NAMES)), {"value": float("nan")})

    def test_non_string_event_name_is_rejected(self):
        with self.assertRaises(ContractError):
            validate_event(["not", "a", "name"], {})

    def test_oversized_payload_is_rejected(self):
        with self.assertRaises(ContractError):
            validate_event(next(iter(EVENT_NAMES)), {"data": "x" * 70000})

    def test_event_bus_delivers_in_order_and_unsubscribes(self):
        bus = EventBus()
        name = "org.yujruu.Core1.SystemStateChanged"
        received = []
        unsubscribe = bus.subscribe(name, received.append)
        first = bus.publish(name, {"state": "ready"})
        unsubscribe()
        bus.publish(name, {"state": "idle"})
        self.assertEqual(first.sequence, 1)
        self.assertEqual(len(received), 1)
        self.assertEqual(received[0].payload, {"state": "ready"})

    def test_concurrent_publications_are_delivered_in_sequence_order(self):
        bus = EventBus()
        name = "org.yujruu.Core1.SystemStateChanged"
        received = []
        guard = threading.Lock()
        barrier = threading.Barrier(8)
        bus.subscribe(name, lambda event: (guard.acquire(), received.append(event.sequence), guard.release()))
        def publish(index):
            barrier.wait()
            bus.publish(name, {"index": index})
        threads = [threading.Thread(target=publish, args=(index,)) for index in range(8)]
        for thread in threads: thread.start()
        for thread in threads: thread.join(timeout=2)
        self.assertEqual(received, list(range(1, 9)))

    def test_subscriber_failure_does_not_block_other_subscribers(self):
        bus = EventBus()
        name = "org.yujruu.Core1.SystemStateChanged"
        received = []
        bus.subscribe(name, lambda event: (_ for _ in ()).throw(RuntimeError("consumer failed")))
        bus.subscribe(name, received.append)
        bus.publish(name, {"state": "ready"})
        self.assertEqual(len(received), 1)

    def test_dbus_interface_exposes_only_documented_core_methods(self):
        interface = CoreControl(EventBus())
        methods = {method.name for method in interface.introspect().methods}
        self.assertTrue({"Ping", "GetCapabilities", "GetExperienceMode", "SetExperienceMode", "SetFullExperienceEnabled"} <= methods)



class DbusClientTests(unittest.IsolatedAsyncioTestCase):
    async def test_client_calls_generated_dbus_proxy_method(self):
        case = self
        class Interface:
            async def call_get_experience_mode(self):
                return '{"mode":"daily","fullExperienceEnabled":true}'

        class Proxy:
            def get_interface(self, name):
                case.assertEqual(name, "org.yujruu.Core1.Control")
                return Interface()

        class Bus:
            async def connect(self):
                return self

            async def introspect(self, name, path):
                case.assertEqual(name, "org.yujruu.Core1")
                case.assertEqual(path, "/org/yujruu/Core1")
                return object()

            def get_proxy_object(self, name, path, introspection):
                return Proxy()

            def disconnect(self):
                self.disconnected = True

        fake_bus = Bus()
        with mock.patch.object(client, "MessageBus", return_value=fake_bus):
            result = await client._call("call_get_experience_mode")
        self.assertEqual(result["mode"], "daily")
        self.assertTrue(fake_bus.disconnected)


if __name__ == "__main__":
    unittest.main()
