
#!/usr/bin/env python3

import configparser
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

def application_dirs(environ=None):
    env = os.environ if environ is None else environ
    home_data = Path(env.get("XDG_DATA_HOME", str(Path.home() / ".local/share"))).expanduser()
    if not home_data.is_absolute():
        home_data = Path.home() / ".local/share"
    raw_system_dirs = env.get("XDG_DATA_DIRS") or "/usr/local/share:/usr/share"
    directories = [home_data / "applications"]
    for raw in raw_system_dirs.split(os.pathsep):
        if raw:
            candidate = Path(raw).expanduser()
            if candidate.is_absolute():
                directories.append(candidate / "applications")
    unique = []
    seen = set()
    for directory in directories:
        key = str(directory)
        if key not in seen:
            seen.add(key)
            unique.append(directory)
    return unique


APP_DIRS = application_dirs()

HIDDEN_VALUES = {"true", "1", "yes"}

INTERNAL_CATEGORIES = {
    "X-XFCE-Toplevel",
    "X-GNOME-Internal",
    "X-KDE-Internal",
}

TERMINAL_PREFERENCE = (
    "kitty",
    "foot",
    "alacritty",
    "wezterm",
    "konsole",
    "gnome-terminal",
    "xfce4-terminal",
    "xterm",
)

HIDDEN_METADATA_PATTERNS = (
    r"\bicon browser\b",
    r"\bbulk rename\b",
    r"\babout (xfce|gnome|kde|plasma)\b",
    r"\bsoftware token\b",
    r"\bsecurid\b",
    r"\bv4l2 test\b",
    r"\bvideo4linux test\b",
    r"\btest utility\b",
    r"\btesting utility\b",
    r"\bdiagnostic utility\b",
    r"\bthunar preferences\b",
    r"\byad settings\b",
    r"\bvideo4linux\b.*\b(capture|utility|viewer)\b",
    r"\bv4l2\b.*\b(capture|utility|viewer)\b",
)

SYSTEM_APP_MATCHES = {
    "volume control",
    "volumecontrol",
    "pavucontrol",
    "flightdeck",
    "hyprmod",
    "pacmangr",
}

PLANET_RULES = {
    "Development": {
        "Development", "IDE", "TextEditor"
    },
    "Gaming": {
        "Game"
    },
    "Internet": {
        "WebBrowser", "Network"
    },
    "System": {
        "System", "FileManager", "TerminalEmulator",
        "Settings", "DesktopSettings", "PackageManager",
        "Mixer", "Security"
    },
    "Media": {
        "Audio", "Video", "Music", "Player", "AudioVideo"
    },
}


def is_true(value):
    return value.strip().lower() in HIDDEN_VALUES


def get_exec_binary(command):
    """Return the executable from a Desktop Entry Exec command.

    Handle the common `env` wrapper and its assignment/unset options without
    mistaking the wrapper itself for the application being launched.
    """
    try:
        parts = shlex.split(command)
    except ValueError:
        return ""

    index = 0
    if parts and Path(parts[0]).name == "env":
        index = 1
        while index < len(parts):
            part = parts[index]
            if part in {"-u", "--unset"}:
                index += 2
                continue
            if part.startswith("--unset=") or part.startswith("-"):
                index += 1
                continue
            if "=" in part and not part.startswith("/"):
                index += 1
                continue
            break

    for part in parts[index:]:
        if part.startswith("%"):
            continue
        if "=" in part and not part.startswith("/"):
            continue
        return Path(part).name

    return ""


def is_hidden_desktop_override(path):
    """A user Hidden/NoDisplay entry must suppress the same system desktop ID."""
    parser = configparser.ConfigParser(interpolation=None, strict=False)
    parser.optionxform = str
    try:
        parser.read(path, encoding="utf-8")
        if not parser.has_section("Desktop Entry"):
            return False
        entry = parser["Desktop Entry"]
        return is_true(entry.get("Hidden", "false")) or is_true(entry.get("NoDisplay", "false"))
    except (OSError, configparser.Error, UnicodeError):
        return False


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

        if is_true(entry.get("Hidden", "false")):
            return None

        if is_true(entry.get("NoDisplay", "false")):
            return None

        name = entry.get("Name", "").strip()
        icon = entry.get("Icon", "").strip()
        executable = entry.get("TryExec", "").strip()
        command = entry.get("Exec", "").strip()

        if not name or not command:
            return None

        if executable and not shutil.which(executable):
            return None

        categories = [
            item for item in entry.get("Categories", "").split(";")
            if item
        ]

        keywords = [
            item for item in entry.get("Keywords", "").split(";")
            if item
        ]

        return {
            "id": path.stem,
            "name": name,
            "genericName": entry.get("GenericName", "").strip(),
            "comment": entry.get("Comment", "").strip(),
            "icon": icon,
            "categories": categories,
            "keywords": keywords,
            "path": str(path),
            "exec": command,
        }

    except (OSError, configparser.Error, UnicodeError):
        return None


def should_hide_app(app):
    categories = set(app["categories"])

    if categories & INTERNAL_CATEGORIES:
        return True

    identity = " ".join((
        app["id"],
        app["name"],
        app["genericName"],
        app["comment"],
        *app["keywords"],
    )).casefold()

    for pattern in HIDDEN_METADATA_PATTERNS:
        if re.search(pattern, identity):
            return True

    # Hide terminal helper components, not real terminal applications.
    if "TerminalEmulator" in categories:
        app_words = set(re.findall(r"[a-z0-9]+", identity))

        if app_words & {"client", "server"}:
            return True

    return False


def classify_app(app):
    categories = set(app["categories"])
    app_id = app["id"].lower()
    name = app["name"].lower()
    generic_name = app["genericName"].lower()

    identity = " ".join((
        app_id,
        name,
        generic_name
    ))

    if any(match in identity for match in SYSTEM_APP_MATCHES):
        return "System"

    if categories & PLANET_RULES["Development"]:
        return "Development"

    if "Game" in categories or "steam" in app_id:
        return "Gaming"

    if categories & PLANET_RULES["Internet"]:
        return "Internet"

    if categories & PLANET_RULES["System"]:
        return "System"

    if any(word in identity for word in (
        "terminal",
        "file manager",
        "settings",
        "package manager",
        "volume control",
        "mixer",
        "system monitor",
        "system settings",
        "flightdeck",
        "hyprmod",
        "pacmangr",
    )):
        return "System"

    if categories & PLANET_RULES["Media"]:
        return "Media"

    return "Other"


def choose_primary_terminal(apps):
    terminals = [
        app for app in apps
        if "TerminalEmulator" in app["categories"]
        and not should_hide_app(app)
    ]

    for preferred in TERMINAL_PREFERENCE:
        for app in terminals:
            binary = get_exec_binary(app["exec"])

            if (
                app["id"].casefold() == preferred
                or binary.casefold() == preferred
            ):
                if shutil.which(preferred):
                    return app["id"].casefold()

    return None


def discover_apps():
    apps = {}
    hidden_user_overrides = set()

    # User desktop entries take precedence, including explicit Hidden/NoDisplay
    # tombstones that suppress the matching system desktop entry.
    for directory_index, directory in enumerate(APP_DIRS):
        if not directory.is_dir():
            continue

        for path in sorted(directory.glob("*.desktop")):
            app_id = path.stem.casefold()
            if app_id in apps or app_id in hidden_user_overrides:
                continue

            if directory_index == 0 and is_hidden_desktop_override(path):
                hidden_user_overrides.add(app_id)
                continue

            app = read_desktop_file(path)
            if app is None or should_hide_app(app):
                continue

            apps[app_id] = app

    app_list = list(apps.values())
    primary_terminal = choose_primary_terminal(app_list)

    visible_apps = []

    for app in app_list:
        if "TerminalEmulator" in app["categories"]:
            if app["id"].casefold() != primary_terminal:
                continue

        app["planet"] = classify_app(app)
        app.pop("exec", None)

        visible_apps.append(app)

    return sorted(
        visible_apps,
        key=lambda app: (
            app["planet"],
            app["name"].casefold()
        )
    )


def launch_app(app_id):
    if not shutil.which("gtk-launch"):
        return False

    known_apps = discover_apps()

    if not any(
        app["id"].casefold() == app_id.casefold()
        for app in known_apps
    ):
        return False

    result = subprocess.run(
        ["gtk-launch", app_id],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False
    )

    return result.returncode == 0


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "launch":
        if len(sys.argv) < 3:
            print("Missing application ID", file=sys.stderr)
            raise SystemExit(1)

        success = launch_app(sys.argv[2])
        raise SystemExit(0 if success else 1)

    print(json.dumps(
        discover_apps(),
        ensure_ascii=False,
        indent=2
    ))


if __name__ == "__main__":
    main()
