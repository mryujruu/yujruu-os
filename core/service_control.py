#!/usr/bin/env python3

import sys
import json
import subprocess
from pathlib import Path

DB = Path(__file__).resolve().parent / "services-database.json"

def control_service(action, service):
    if action not in ("start", "stop"):
        raise ValueError("Invalid action")
    if not service.endswith(".service"):
        raise ValueError("Invalid service")

    with open(DB, encoding="utf-8") as file:
        database = json.load(file)

    info = database.get("services", {}).get(service)

    if not info:
        raise ValueError("Unknown service")

    if info.get("category") != "Optional" or info.get("protected") is not False:
        raise PermissionError("Service is protected")

    subprocess.run(
        ["/usr/bin/systemctl", action, service],
        check=True,
        timeout=20
    )

    print("Success")
if __name__ == "__main__":
    try:
        if len(sys.argv) != 3:
            raise ValueError("Usage: service_control.py start|stop service")

        control_service(sys.argv[1], sys.argv[2])

    except Exception as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)
