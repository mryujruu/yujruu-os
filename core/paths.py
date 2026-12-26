
#!/usr/bin/env python3

import json
import os
import sys
from pathlib import Path


# --------------------------------------------------
# Yujruu OS Installation Paths
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

APPS_DIR = PROJECT_ROOT / "apps"
CORE_DIR = PROJECT_ROOT / "core"
SHELL_DIR = PROJECT_ROOT / "shell"
WALLPAPERS_DIR = PROJECT_ROOT / "wallpapers"


# --------------------------------------------------
# XDG Base Directories
# --------------------------------------------------

def xdg_directory(variable, default):
    value = os.environ.get(variable)

    if value:
        path = Path(value).expanduser()

        if path.is_absolute():
            return path

    return Path.home() / default


CONFIG_HOME = xdg_directory(
    "XDG_CONFIG_HOME",
    ".config"
)

DATA_HOME = xdg_directory(
    "XDG_DATA_HOME",
    ".local/share"
)

CACHE_HOME = xdg_directory(
    "XDG_CACHE_HOME",
    ".cache"
)

STATE_HOME = xdg_directory(
    "XDG_STATE_HOME",
    ".local/state"
)


# --------------------------------------------------
# Yujruu OS User Directories
# --------------------------------------------------

CONFIG_DIR = CONFIG_HOME / "yujruu-os"
DATA_DIR = DATA_HOME / "yujruu-os"
CACHE_DIR = CACHE_HOME / "yujruu-os"
STATE_DIR = STATE_HOME / "yujruu-os"


# --------------------------------------------------
# Configuration Files
# --------------------------------------------------

APPEARANCE_CONFIG = CONFIG_DIR / "appearance.json"

LEGACY_APPEARANCE_CONFIG = (
    CORE_DIR / "appearance.json"
)


# --------------------------------------------------
# Directory Management
# --------------------------------------------------

def ensure_user_directories():
    directories = [
        CONFIG_DIR,
        DATA_DIR,
        CACHE_DIR,
        STATE_DIR,
    ]

    for directory in directories:
        directory.mkdir(
            parents=True,
            exist_ok=True,
            mode=0o700,
        )


# --------------------------------------------------
# Path Information
# --------------------------------------------------

def get_paths():
    return {
        "project_root": PROJECT_ROOT,
        "apps": APPS_DIR,
        "core": CORE_DIR,
        "shell": SHELL_DIR,
        "wallpapers": WALLPAPERS_DIR,
        "config": CONFIG_DIR,
        "data": DATA_DIR,
        "cache": CACHE_DIR,
        "state": STATE_DIR,
        "appearance_config": APPEARANCE_CONFIG,
        "legacy_appearance_config": LEGACY_APPEARANCE_CONFIG,
    }


# --------------------------------------------------
# Command Line Interface
# --------------------------------------------------

if __name__ == "__main__":

    if "--create" in sys.argv:
        ensure_user_directories()
        print("Yujruu OS user directories created.")

    paths = {
        name: str(path)
        for name, path in get_paths().items()
    }

    print(json.dumps(paths, indent=4))
