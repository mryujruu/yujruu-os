#!/usr/bin/env python3
"""User-triggered performance baselines built only from shared System Monitor data."""
from __future__ import annotations

import json
import math
import os
import tempfile
import time
from pathlib import Path
from typing import Any

from core.paths import STATE_DIR
from core.system_monitor import get_stats

BASELINE_FILE = STATE_DIR / "performance" / "baseline.json"
METRICS = ("cpu", "memory", "storage")


class PerformanceError(RuntimeError):
    pass


def _finite_metric(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    try:
        number = float(value)
    except (OverflowError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _metric_values(stats: dict[str, Any]) -> dict[str, float]:
    values: dict[str, float] = {}
    for name in METRICS:
        raw = stats.get(name)
        if name in ("memory", "storage") and isinstance(raw, dict):
            raw = raw.get("usagePercent")
        number = _finite_metric(raw)
        if number is not None:
            values[name] = number
    return values


def capture_baseline(stats: dict[str, Any] | None = None) -> dict[str, Any]:
    sample = get_stats() if stats is None else stats
    values = _metric_values(sample)
    if not values:
        raise PerformanceError("No shared system metrics are currently available")
    directory = BASELINE_FILE.parent
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(directory, 0o700)
    payload = {"schemaVersion": 1, "capturedAt": int(time.time()), "metrics": values}
    fd, temporary = tempfile.mkstemp(prefix=".baseline-", suffix=".tmp", dir=directory)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(payload, stream, indent=2, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temporary, 0o600)
        os.replace(temporary, BASELINE_FILE)
    except Exception:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise
    return payload


def compare(stats: dict[str, Any] | None = None) -> dict[str, Any]:
    try:
        baseline = json.loads(BASELINE_FILE.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"available": False, "reason": "No baseline has been captured"}
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise PerformanceError(f"Cannot read performance baseline: {error}") from error
    if not isinstance(baseline, dict) or type(baseline.get("schemaVersion")) is not int or baseline.get("schemaVersion") != 1 or not isinstance(baseline.get("metrics"), dict):
        raise PerformanceError("Performance baseline has an invalid schema")
    baseline_values = {name: _finite_metric(value) for name, value in baseline["metrics"].items()}
    if any(name not in METRICS or value is None for name, value in baseline_values.items()):
        raise PerformanceError("Performance baseline contains invalid metric values")
    current = get_stats() if stats is None else stats
    values = _metric_values(current)
    differences = {
        name: round(values[name] - previous, 1)
        for name, previous in baseline_values.items()
        if name in values
    }
    return {"available": True, "capturedAt": baseline.get("capturedAt"), "baseline": baseline["metrics"], "current": values, "differencePercentagePoints": differences}


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description="Yujruu shared-monitor performance baseline")
    parser.add_argument("action", choices=("capture", "compare"))
    args = parser.parse_args()
    try:
        result = capture_baseline() if args.action == "capture" else compare()
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except PerformanceError as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
