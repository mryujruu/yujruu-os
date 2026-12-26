
#!/usr/bin/env python3

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path


DATABASE_PATH = Path(__file__).resolve().parent / "services-database.json"
SYSTEMCTL = shutil.which("systemctl") or "/usr/bin/systemctl"
SERVICE_PATTERN = re.compile(r"^[A-Za-z0-9_.@:-]+\.service$")


def load_database():
    try:
        with DATABASE_PATH.open(encoding="utf-8") as file:
            database = json.load(file)

    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise RuntimeError(f"Cannot load services database: {error}") from error

    if not isinstance(database, dict):
        raise RuntimeError("Invalid services database format")

    services = database.get("services")

    if not isinstance(services, dict):
        raise RuntimeError("Invalid services database: missing services")

    return services


def validate_service_name(service):
    if not isinstance(service, str):
        raise ValueError("Service name must be text")

    if len(service) > 255 or not SERVICE_PATTERN.fullmatch(service):
        raise ValueError("Invalid service name")


def get_service_info(service, services):
    info = services.get(service)

    if not isinstance(info, dict):
        raise ValueError("Unknown service")

    if (
        info.get("category") != "Optional"
        or info.get("protected") is not False
    ):
        raise PermissionError("Service is protected")

    return info


def verify_service_exists(service):
    try:
        result = subprocess.run(
            [
                SYSTEMCTL,
                "show",
                service,
                "--property=LoadState",
                "--value"
            ],
            capture_output=True,
            text=True,
            timeout=10,
            check=False
        )

    except subprocess.TimeoutExpired as error:
        raise RuntimeError("Timed out while checking service") from error

    except OSError as error:
        raise RuntimeError(f"Cannot execute systemctl: {error}") from error

    if result.returncode != 0 or result.stdout.strip() != "loaded":
        raise ValueError("Service is not installed or not loaded")


def control_service(action, service):
    if action not in ("start", "stop"):
        raise ValueError("Invalid action. Use start or stop")

    validate_service_name(service)

    services = load_database()
    get_service_info(service, services)

    verify_service_exists(service)

    try:
        result = subprocess.run(
            [SYSTEMCTL, action, service],
            capture_output=True,
            text=True,
            timeout=20,
            check=False
        )

    except subprocess.TimeoutExpired as error:
        raise RuntimeError("Service operation timed out") from error

    except OSError as error:
        raise RuntimeError(f"Cannot execute systemctl: {error}") from error

    if result.returncode != 0:
        message = result.stderr.strip() or result.stdout.strip()
        raise RuntimeError(message or "systemctl operation failed")

    print(f"Success: {action} {service}")


if __name__ == "__main__":
    try:
        if len(sys.argv) != 3:
            raise ValueError(
                "Usage: service_control.py start|stop service.service"
            )

        control_service(sys.argv[1], sys.argv[2])

    except (ValueError, PermissionError, RuntimeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)
