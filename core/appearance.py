
#!/usr/bin/env python3

import json
import math
import os
import sys
import tempfile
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
    "accentColor": "#AC8FAB",
    "themePreset": "deep-dark",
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

    if "themePreset" in settings:
        if not isinstance(settings["themePreset"], str) or settings["themePreset"] not in {"deep-dark", "midnight", "paper", "chromatic"}:
            raise ValueError("Unknown theme preset.")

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

def _write_theme_tokens(settings):
    if "themePreset" not in settings:
        return

    try:
        try:
            from .theme.tokens import build_tokens, write_tokens
        except ImportError:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            from theme.tokens import build_tokens, write_tokens

        chromatic = settings.get("chromatic")
        accent = settings.get("accentColor")
        preset = settings.get("themePreset", "deep-dark")
        chromatic_active = isinstance(chromatic, dict) and chromatic.get("enabled") is True
        if preset == "chromatic" and chromatic_active and chromatic.get("accent"):
            accent = chromatic.get("accent")
        elif preset == "chromatic" and not chromatic_active:
            # A disabled Chromatic preset must not keep applying stale wallpaper colors.
            preset = "deep-dark"
        write_tokens(build_tokens(
            preset=preset,
            accent=accent,
            is_light=settings.get("isLight", False),
            chromatic=chromatic if chromatic_active else None,
        ))
    except Exception as error:
        print(f"Theme token refresh warning: {error}", file=sys.stderr)


def write_config(settings):
    if not isinstance(settings, dict):
        raise ValueError("Settings must be a JSON object.")

    validate(settings)
    ensure_user_directories()

    config_dir = APPEARANCE_CONFIG.parent
    file_descriptor, temporary_path = tempfile.mkstemp(
        prefix=f".{APPEARANCE_CONFIG.name}.",
        suffix=".tmp",
        dir=config_dir,
        text=True,
    )

    try:
        with os.fdopen(file_descriptor, "w", encoding="utf-8") as stream:
            os.fchmod(stream.fileno(), 0o600)
            json.dump(settings, stream, indent=4)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())

        os.replace(temporary_path, APPEARANCE_CONFIG)

        directory_fd = os.open(
            config_dir,
            os.O_RDONLY | getattr(os, "O_DIRECTORY", 0),
        )
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)

        _write_theme_tokens(settings)

    finally:
        if os.path.exists(temporary_path):
            os.unlink(temporary_path)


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
            settings = read_config(APPEARANCE_CONFIG)
            _write_theme_tokens(settings)
            return settings

        except (OSError, ValueError, json.JSONDecodeError) as error:
            print(
                f"Appearance config warning: {error}",
                file=sys.stderr,
            )
            settings = DEFAULTS.copy()
            _write_theme_tokens(settings)
            return settings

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
