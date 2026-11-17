
#!/usr/bin/env python3

import configparser
import json
import os
import shutil
import subprocess
from pathlib import Path

APP_DIRS = [
    Path("/usr/share/applications"),
    Path.home() / ".local/share/applications",
]

HIDDEN_VALUES = {"true", "1", "yes"}


def read_desktop_file(path):
    parser = configparser.ConfigParser(
        interpolation=None,
        strict=False
    )
    parser.optionxform = str

    try:
        parser.read(path, encoding="utf-8")

        if not parser.has_section("Desktop Entry"):
            return None

        entry = parser["Desktop Entry"]

        if entry.get("Type", "Application") != "Application":
            return None

        if entry.get("Hidden", "false").lower() in HIDDEN_VALUES:
            return None

        if entry.get("NoDisplay", "false").lower() in HIDDEN_VALUES:
            return None

        if entry.get("Terminal", "false").lower() in HIDDEN_VALUES:
            pass

        name = entry.get("Name", "").strip()
        exec_command = entry.get("Exec", "").strip()
        icon = entry.get("Icon", "").strip()
        categories = entry.get("Categories", "")

        if not name or not exec_command:
            return None

        try_exec = entry.get("TryExec", "").strip()
        if try_exec and not shutil.which(try_exec):
            return None

        return {
            "id": path.stem,
            "name": name,
            "icon": icon,
            "exec": exec_command,
            "categories": [
                item for item in categories.split(";") if item
            ],
            "path": str(path),
        }

    except (OSError, configparser.Error, UnicodeError):
        return None


def classify_app(app):
    categories = set(app["categories"])
    app_id = app["id"].lower()
    name = app["name"].lower()

    if categories & {"Development", "IDE", "TextEditor"}:
        return "Development"

    if categories & {"Game"} or "steam" in app_id:
        return "Gaming"

    if categories & {"WebBrowser", "Network"}:
        return "Internet"

    if categories & {"Audio", "Video", "Music", "Player"}:
        return "Media"

    if categories & {"FileManager", "System"}:
        return "System"

    if any(word in name for word in ("terminal", "file manager")):
        return "System"

    return "Other"


def discover_apps():
    apps = {}
    seen_names = set()

    for directory in APP_DIRS:
        if not directory.is_dir():
            continue

        for path in sorted(directory.glob("*.desktop")):
            app = read_desktop_file(path)

            if not app:
                continue

            app_id = app["id"].lower()
            name_key = app["name"].casefold()

            # Ignore duplicate desktop entries.
            if app_id in apps or name_key in seen_names:
                continue

            seen_names.add(name_key)
            app["planet"] = classify_app(app)
            apps[app_id] = app

    return sorted(
        apps.values(),
        key=lambda app: (app["planet"], app["name"].casefold())
    )


def launch_app(app_id):
    if not shutil.which("gtk-launch"):
        return False

    result = subprocess.run(
        ["gtk-launch", app_id],
        check=False
    )

    return result.returncode == 0


def main():
    apps = discover_apps()

    if len(os.sys.argv) > 1 and os.sys.argv[1] == "launch":
        if len(os.sys.argv) < 3:
            raise SystemExit("Missing application ID")

        success = launch_app(os.sys.argv[2])
        raise SystemExit(0 if success else 1)

    print(json.dumps(apps, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
