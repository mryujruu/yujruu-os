
import json
import sys
from pathlib import Path

CONFIG_FILE = Path.home() / "Projects/yujruu-os/core/appearance.json"

DEFAULTS = {
    "accentColor": "#91a9ff",
    "isLight": False,
    "transparency": 0.95,
    "blurAmount": 20
}


def load():
    try:
        if not CONFIG_FILE.exists():
            save(DEFAULTS)
            return DEFAULTS.copy()

        data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))

        if not isinstance(data, dict):
            return DEFAULTS.copy()

        return {**DEFAULTS, **data}

    except (json.JSONDecodeError, OSError):
        return DEFAULTS.copy()


def save(settings):
    current = load()
    current.update(settings)

    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)

    temp_file = CONFIG_FILE.with_suffix(".tmp")
    temp_file.write_text(
        json.dumps(current, indent=4),
        encoding="utf-8"
    )
    temp_file.replace(CONFIG_FILE)


def validate(settings):
    if "accentColor" in settings:
        color = settings["accentColor"]

        if not isinstance(color, str) or len(color) != 7 or not color.startswith("#"):
            raise ValueError("Invalid accent color.")

        int(color[1:], 16)

    if "isLight" in settings:
        if not isinstance(settings["isLight"], bool):
            raise ValueError("isLight must be true or false.")

    if "transparency" in settings:
        value = settings["transparency"]

        if not isinstance(value, (int, float)) or not 0.3 <= value <= 1.0:
            raise ValueError("Transparency must be between 0.3 and 1.0.")

    if "blurAmount" in settings:
        value = settings["blurAmount"]

        if not isinstance(value, (int, float)) or not 0 <= value <= 40:
            raise ValueError("Blur must be between 0 and 40.")


if __name__ == "__main__":
    try:
        if len(sys.argv) == 1:
            print(json.dumps(load(), indent=4))

        elif len(sys.argv) == 3 and sys.argv[1] == "update":
            settings = json.loads(sys.argv[2])

            if not isinstance(settings, dict):
                raise ValueError("Settings must be a JSON object.")

            validate(settings)
            save(settings)
            print("Appearance settings updated.")

        elif len(sys.argv) == 3 and sys.argv[1] == "accent":
            settings = {"accentColor": sys.argv[2]}
            validate(settings)
            save(settings)
            print(f"Accent color updated: {sys.argv[2]}")

        else:
            print("Usage:")
            print("  appearance.py")
            print('  appearance.py update \'{"accentColor":"#ff6699"}\'')
            print('  appearance.py accent "#ff6699"')

    except (ValueError, TypeError, json.JSONDecodeError) as error:
        print(f"Error: {error}")
        sys.exit(1)
