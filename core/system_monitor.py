
import json
import shutil
import time
from pathlib import Path

PROC_STAT = Path("/proc/stat")
MEMINFO = Path("/proc/meminfo")


def read_cpu():
    try:
        def sample():
            line = PROC_STAT.read_text().splitlines()[0]
            values = list(map(int, line.split()[1:]))
            idle = values[3] + values[4]
            # guest and guest_nice are already included in user and nice.
            total = sum(values[:8])
            return idle, total

        idle1, total1 = sample()
        time.sleep(0.5)
        idle2, total2 = sample()

        total_delta = total2 - total1
        idle_delta = idle2 - idle1

        if total_delta <= 0:
            return None

        usage = 100 * (1 - idle_delta / total_delta)
        return round(max(0, min(100, usage)), 1)

    except (OSError, ValueError, IndexError):
        return None


def read_memory():
    try:
        values = {}

        for line in MEMINFO.read_text().splitlines():
            key, value = line.split(":", 1)
            values[key] = int(value.strip().split()[0])

        total = values["MemTotal"]
        available = values["MemAvailable"]
        used = total - available

        return {
            "totalMB": round(total / 1024),
            "usedMB": round(used / 1024),
            "availableMB": round(available / 1024),
            "usagePercent": round(used / total * 100, 1)
        }

    except (OSError, ValueError, KeyError, IndexError):
        return None


def read_storage():
    try:
        usage = shutil.disk_usage(Path.home())

        return {
            "totalGB": round(usage.total / (1024 ** 3), 1),
            "usedGB": round(usage.used / (1024 ** 3), 1),
            "freeGB": round(usage.free / (1024 ** 3), 1),
            "usagePercent": round(
                usage.used / usage.total * 100, 1
            )
        }

    except OSError:
        return None


def get_stats():
    return {
        "cpu": read_cpu(),
        "memory": read_memory(),
        "storage": read_storage(),
        "timestamp": time.time()
    }


if __name__ == "__main__":
    print(json.dumps(get_stats(), indent=4))
