import unittest
from unittest import mock

from core import observatory


class ObservatoryTests(unittest.TestCase):
    def test_observatory_reuses_shared_monitor_and_aggregates_health(self):
        stats = {"cpu": 20, "memory": {"usagePercent": 50}, "storage": {"usagePercent": 60}}
        diagnostics = {"probes": {"failedUnits": {"output": "a.service\nb.service"}}}
        with (
            mock.patch.object(observatory.system_monitor, "get_stats", return_value=stats) as monitor,
            mock.patch.object(observatory, "collect_diagnostics", return_value=diagnostics),
            mock.patch.object(observatory, "hardware_snapshot", return_value={"cpu": {"available": True}}),
        ):
            result = observatory.collect()
        monitor.assert_called_once()
        self.assertEqual(result["system"], stats)
        self.assertEqual(result["health"]["failedUnitCount"], 2)
        self.assertIn("does not create a second collector", result["sourcePolicy"])


if __name__ == "__main__":
    unittest.main()
