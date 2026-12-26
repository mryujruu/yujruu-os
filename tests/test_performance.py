import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from core import performance


class PerformanceTests(unittest.TestCase):
    def test_capture_baseline_uses_supplied_shared_stats(self):
        stats = {"cpu": 20.0, "memory": {"usagePercent": 40.0}, "storage": {"usagePercent": 50.0}}
        with tempfile.TemporaryDirectory() as temporary:
            with mock.patch.object(performance, "BASELINE_FILE", Path(temporary) / "baseline.json"):
                result = performance.capture_baseline(stats)
                self.assertEqual(result["metrics"]["cpu"], 20.0)
                self.assertEqual(json.loads(performance.BASELINE_FILE.read_text())["metrics"]["memory"], 40.0)

    def test_compare_reports_percentage_point_differences(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "baseline.json"
            path.write_text(json.dumps({"schemaVersion": 1, "capturedAt": 1, "metrics": {"cpu": 20, "memory": 30}}))
            with mock.patch.object(performance, "BASELINE_FILE", path):
                result = performance.compare({"cpu": 25, "memory": {"usagePercent": 28}})
        self.assertEqual(result["differencePercentagePoints"], {"cpu": 5.0, "memory": -2.0})

    def test_compare_without_baseline_is_explicit(self):
        with tempfile.TemporaryDirectory() as temporary, mock.patch.object(performance, "BASELINE_FILE", Path(temporary) / "missing.json"):
            self.assertFalse(performance.compare({})["available"])

    def test_non_finite_and_boolean_metrics_are_ignored(self):
        values = performance._metric_values({
            "cpu": float("nan"),
            "memory": {"usagePercent": True},
            "storage": {"usagePercent": float("inf")},
        })
        self.assertEqual(values, {})

    def test_compare_rejects_non_finite_baseline_values(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "baseline.json"
            path.write_text('{"schemaVersion":1,"capturedAt":1,"metrics":{"cpu":NaN}}', encoding="utf-8")
            with mock.patch.object(performance, "BASELINE_FILE", path), self.assertRaises(performance.PerformanceError):
                performance.compare({"cpu": 20})

    def test_capture_rejects_empty_metrics(self):
        with self.assertRaises(performance.PerformanceError):
            performance.capture_baseline({})


if __name__ == "__main__":
    unittest.main()
