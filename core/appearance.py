
#!/usr/bin/env python3

import json
import math
import sys
from pathlib import Path

try:
    from .paths import (
        APPEARANCE_CONFIG,
        LEGACY_APPEARANCE_CONFIG,
        ensure_user_directories,
    )
except ImportError:
    from paths import (
        APPEARANCE_CONFIG,
        LEGACY_APPEARANCE_CONFIG,
        ensure_user_directories,
    )


DEFAULTS = {
    "accentColor": "#91a9ff",
    "isLight": False,
    "transparency": 0.95,
    "blurAmount": 20,
}


# --------------------------------------------------
# Validation
# --------------------------------------------------

def validate(settings):
    if not isinstance(settings, dict):
        raise ValueError("Settings must be a JSON object.")

    if "accentColor" in settings:
        color = settings["accentColor"]

        if (
            not isinstance(color, str)
            or len(color) != 7
            or not color.startswith("#")
        ):
            raise ValueError("Invalid accent color.")

        try:
            int(color[1:], 16)
        except ValueError:
            raise ValueError("Accent color must be hexadecimal.")

    if "isLight" in settings:
        if not isinstance(settings["isLight"], bool):
            raise ValueError("isLight must be true or false.")

    for key, minimum, maximum, label in (
        ("transparency", 0.3, 1.0, "Transparency"),
        ("blurAmount", 0, 40, "Blur"),
    ):
        if key in settings:
            value = settings[key]

            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
                or not minimum <= value <= maximum
            ):
                raise ValueError(
                    f"{label} must be between {minimum} and {maximum}."
                )


# --------------------------------------------------
# File Operations
# --------------------------------------------------

def write_config(settings):
    ensure_user_directories()

    temp_file = APPEARANCE_CONFIG.with_name(
        APPEARANCE_CONFIG.name + ".tmp"
    )

    try:
        temp_file.write_text(
            json.dumps(settings, indent=4),
            encoding="utf-8",
        )

        temp_file.replace(APPEARANCE_CONFIG)

    finally:
        if temp_file.exists():
            temp_file.unlink()


def read_config(path):
    data = json.loads(path.read_text(encoding="utf-8"))

    if not isinstance(data, dict):
        raise ValueError("Appearance configuration must be an object.")

    validate(data)

    return {
        **DEFAULTS,
        **data,
    }


# --------------------------------------------------
# Load and Migration
# --------------------------------------------------

def load():
    ensure_user_directories()

    # Prefer the new XDG configuration.
    if APPEARANCE_CONFIG.exists():
        try:
            return read_config(APPEARANCE_CONFIG)

        except (OSError, ValueError, json.JSONDecodeError) as error:
            print(
                f"Appearance config warning: {error}",
                file=sys.stderr,
            )
            return DEFAULTS.copy()

    # Migrate the existing project configuration.
    if LEGACY_APPEARANCE_CONFIG.exists():
        try:
            settings = read_config(LEGACY_APPEARANCE_CONFIG)
            write_config(settings)

            print(
                "Appearance settings migrated to XDG config.",
                file=sys.stderr,
            )

            return settings

        except (OSError, ValueError, json.JSONDecodeError) as error:
            print(
                f"Legacy appearance config warning: {error}",
                file=sys.stderr,
            )

    # First run: create default configuration.
    settings = DEFAULTS.copy()
    write_config(settings)

    return settings


# --------------------------------------------------
# Save
# --------------------------------------------------

def save(settings):
    if not isinstance(settings, dict):
        raise ValueError("Settings must be a JSON object.")

    validate(settings)

    current = load()
    current.update(settings)

    validate(current)
    write_config(current)

    return current


# --------------------------------------------------
# Command Line Interface
# --------------------------------------------------

def print_usage():
    print("Usage:")
    print("  appearance.py")
    print('  appearance.py update \'{"accentColor":"#ff6699"}\'')
    print('  appearance.py accent "#ff6699"')


if __name__ == "__main__":
    try:
        if len(sys.argv) == 1:
            print(json.dumps(load(), indent=4))

        elif len(sys.argv) == 3 and sys.argv[1] == "update":
            settings = json.loads(sys.argv[2])
            updated = save(settings)

            print("Appearance settings updated.")
            print(json.dumps(updated, indent=4))

        elif len(sys.argv) == 3 and sys.argv[1] == "accent":
            updated = save({
                "accentColor": sys.argv[2]
            })

            print("Accent color updated.")
            print(json.dumps(updated, indent=4))

        else:
            print_usage()
            sys.exit(1)

    except (ValueError, TypeError, json.JSONDecodeError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)
