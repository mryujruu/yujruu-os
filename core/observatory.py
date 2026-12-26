#!/usr/bin/env python3
"""Aggregated system health view; reuses the shared System Monitor source."""
from __future__ import annotations

import json
from typing import Any

from core import system_monitor
from core.hardware import snapshot as hardware_snapshot
from core.system.reliability import collect_diagnostics
from core.performance import compare as compare_performance
from core.security_audit import audit as audit_security


def collect() -> dict[str, Any]:
    stats = system_monitor.get_stats()
    diagnostics = collect_diagnostics()
    failed = diagnostics.get("probes", {}).get("failedUnits", {})
    failed_output = failed.get("output", "") if isinstance(failed, dict) else ""
    failed_lines = [line for line in failed_output.splitlines() if line.strip()]
    return {
        "system": stats,
        "hardware": hardware_snapshot(),
        "diagnostics": diagnostics,
        "performanceBaseline": compare_performance(stats),
        "securityAudit": audit_security(),
        "health": {
            "failedUnitCount": len(failed_lines),
            "cpuAvailable": stats.get("cpu") is not None,
            "memoryAvailable": stats.get("memory") is not None,
            "storageAvailable": stats.get("storage") is not None,
        },
        "sourcePolicy": "System metrics are read from core.system_monitor; Observatory does not create a second collector.",
    }


def main() -> int:
    print(json.dumps(collect(), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
