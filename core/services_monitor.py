
#!/usr/bin/env python3

import json
import shutil
import subprocess
import sys
import time
from pathlib import Path


DATABASE_PATH = Path(__file__).resolve().parent / "services-database.json"
WARNINGS = []

IGNORED_PREFIXES = (
    "systemd-",
    "dracut-",
    "initrd-",
    "modprobe@",
)


def run(command, timeout=10):
    if not command or not shutil.which(command[0]):
        raise RuntimeError(f"Required command is unavailable: {command[0] if command else 'unknown'}")

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False
        )
    except subprocess.TimeoutExpired as error:
        raise RuntimeError(f"{command[0]} timed out") from error
    except OSError as error:
        raise RuntimeError(f"Cannot execute {command[0]}: {error}") from error

    if result.returncode != 0:
        message = result.stderr.strip() or result.stdout.strip() or f"{command[0]} failed"
        raise RuntimeError(message)

    return result.stdout.strip()


def load_database():
    try:
        data = json.loads(DATABASE_PATH.read_text(encoding="utf-8"))

        if isinstance(data, dict) and isinstance(data.get("services"), dict):
            return data

    except (OSError, UnicodeError, json.JSONDecodeError):
        pass

    return {"services": {}}


def get_installed_services():
    output = run([
        "systemctl",
        "list-unit-files",
        "--type=service",
        "--no-legend",
        "--no-pager"
    ])

    services = set()

    for line in output.splitlines():
        parts = line.split()

        if len(parts) >= 2 and parts[0].endswith(".service"):
            services.add(parts[0])

    return services


def get_active_services():
    output = run([
        "systemctl",
        "list-units",
        "--type=service",
        "--state=running",
        "--no-legend",
        "--no-pager"
    ])

    return {
        line.split()[0]
        for line in output.splitlines()
        if line.split() and line.split()[0].endswith(".service")
    }


def should_include(service, database, installed, active):
    if service.startswith("user@"):
        return False

    info = database.get("services", {}).get(service)

    if info and service in installed:
        return True

    if service in active:
        return not service.startswith(IGNORED_PREFIXES)

    return False


def get_services(database):
    installed = get_installed_services()
    active = get_active_services()

    services = {
        service
        for service in installed | active
        if should_include(service, database, installed, active)
    }

    return sorted(services)


def get_stats(service):
    try:
        output = run([
            "systemctl",
            "show",
            service,
            "--property=Description,MemoryCurrent,TasksCurrent,CPUUsageNSec,ActiveState,SubState"
        ])
    except RuntimeError as error:
        WARNINGS.append(f"{service}: {error}")
        return {"_error": str(error)}

    stats = {}

    for line in output.splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            stats[key] = value

    return stats


def classify_service(name, database):
    info = database.get("services", {}).get(name)

    if isinstance(info, dict):
        return {
            "category": info.get("category", "System"),
            "description": info.get("description", "Unknown service"),
            "reason": info.get("reason", "Service purpose has not been verified"),
            "protected": info.get("protected", True)
        }

    return {
        "category": "System",
        "description": "System service",
        "reason": "Active system service not yet documented in the service database",
        "protected": True
    }


def safe_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def collect():
    WARNINGS.clear()
    database = load_database()
    services = get_services(database)

    first = {}
    first_times = {}

    for service in services:
        first[service] = get_stats(service)
        first_times[service] = time.monotonic_ns()

    time.sleep(1)

    second = {}
    second_times = {}

    for service in services:
        second[service] = get_stats(service)
        second_times[service] = time.monotonic_ns()

    results = []

    for service in services:
        before = first.get(service, {})
        after = second.get(service, {})

        memory = safe_int(after.get("MemoryCurrent"))
        tasks = safe_int(after.get("TasksCurrent"))

        metrics_error = after.get("_error")
        if metrics_error:
            memory = None
            tasks = None

        cpu_before = safe_int(before.get("CPUUsageNSec"))
        cpu_after = safe_int(after.get("CPUUsageNSec"))

        cpu = None

        elapsed_ns = second_times[service] - first_times[service]

        if (
            cpu_before is not None
            and cpu_after is not None
            and elapsed_ns > 0
        ):
            cpu = max(0, cpu_after - cpu_before) / elapsed_ns * 100

        info = classify_service(service, database)
        description = info.get("description")
        if not description or description == "System service":
            description = after.get("Description") or service

        results.append({
            "name": service,
            "status": after.get("ActiveState", "unknown"),
            "category": info["category"],
            "reason": info["reason"],
            "protected": info["protected"],
            "description": description,
            "memoryBytes": memory,
            "memoryMB": round(memory / 1048576, 1) if memory is not None else None,
            "tasks": tasks,
            "metricsError": metrics_error,
            "cpuPercent": round(cpu, 2) if cpu is not None else None
        })

    if WARNINGS:
        print("Some service details could not be read: " + "; ".join(WARNINGS), file=sys.stderr)

    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    try:
        collect()
    except RuntimeError as error:
        print(f"Service inventory unavailable: {error}", file=sys.stderr)
        raise SystemExit(1)
