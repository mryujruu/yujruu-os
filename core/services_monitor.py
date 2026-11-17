from pathlib import Path

#!/usr/bin/env python3

import subprocess
import json
import time


def run(command):
    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )
    return result.stdout.strip()


def get_services():
    output = run([
        "systemctl", "list-units",
        "--type=service", "--state=running",
        "--no-legend", "--no-pager"
    ])

    services = {
        line.split()[0]
        for line in output.splitlines()
        if line.split()
    }

    database = Path(__file__).resolve().parent / "services-database.json"
    data = json.loads(database.read_text())

    for name, info in data["services"].items():
        if info.get("category") == "Optional":
            services.add(name)

    return sorted(services)

    return [
        line.split()[0]
        for line in output.splitlines()
        if line.split()
    ]


def get_stats(service):
    output = run([
        "systemctl",
        "show",
        service,
   "--property=Description,MemoryCurrent,TasksCurrent,CPUUsageNSec,ActiveState,SubState"
    ])

    stats = {}

    for line in output.splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            stats[key] = value

    return stats



SERVICE_INFO = {
    "NetworkManager.service": ("Essential", "Manages network connections"),
    "firewalld.service": ("Essential", "Protects the system firewall"),
    "dbus-broker.service": ("Essential", "System communication service"),
    "systemd-logind.service": ("Essential", "Manages user sessions and login"),
    "sddm.service": ("Essential", "Graphical login manager"),
    "systemd-udevd.service": ("Essential", "Manages hardware devices"),
    "polkit.service": ("Essential", "Handles system permissions"),
    "avahi-daemon.service": ("Optional", "Discovers devices on the local network"),
    "bluetooth.service": ("Optional", "Manages Bluetooth devices"),
    "cups.service": ("Optional", "Manages printing"),
    "power-profiles-daemon.service": ("System", "Manages power profiles"),
}



def classify_service(name):
    database_path = (
        Path.home() / "Projects/yujruu-os/core/services-database.json"
    )

    try:
        with open(database_path, "r", encoding="utf-8") as file:
            database = json.load(file)

        info = database.get("services", {}).get(name)

        if info:
            return info

    except (OSError, json.JSONDecodeError) as error:
        print("Database warning:", error)

    if name.startswith("user@"):
        return {
            "category": "User Session",
            "description": "User desktop session",
            "reason": "Manages the user's desktop session",
            "protected": True
        }

    return {
        "category": "System",
        "description": "Unknown service",
        "reason": "Service purpose has not been verified",
        "protected": True
    }


def collect():
    services = get_services()

    first = {
        service: get_stats(service)
        for service in services
    }

    time.sleep(1)

    second = {
        service: get_stats(service)
        for service in services
    }

    results = []

    for service in services:
        before = first.get(service, {})
        after = second.get(service, {})

        try:
            memory = int(after.get("MemoryCurrent", "0"))
        except ValueError:
            memory = 0

        try:
            tasks = int(after.get("TasksCurrent", "0"))
        except ValueError:
            tasks = 0

        try:
            cpu_before = int(before.get("CPUUsageNSec", "0"))
            cpu_after = int(after.get("CPUUsageNSec", "0"))
            cpu = max(0, cpu_after - cpu_before) / 10_000_000
        except ValueError:
            cpu = None

        info = classify_service(service)

        results.append({
"name": service,
            "status": after.get("ActiveState", "unknown"),
            "category": info["category"],
            "reason": info["reason"],
            "protected": info.get("protected", True),
            "description": info.get("description") or after.get("Description", service),
            "memoryBytes": memory,
            "memoryMB": round(memory / 1048576, 1),
            "tasks": tasks,
            "cpuPercent": round(cpu, 2) if cpu is not None else None
        })

    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    collect()
