#!/usr/bin/env python3

import json
import subprocess
import sys


def get_windows():
    try:
        result = subprocess.run(
            ["hyprctl", "clients", "-j"],
            capture_output=True,
            text=True,
            check=True,
            timeout=3
        )

        clients = json.loads(result.stdout)
        windows = []

        for client in clients:
            if not client.get("mapped", False):
                continue

            app_class = client.get("class", "").strip()

            if not app_class:
                continue

            windows.append({
                "class": app_class,
                "title": client.get("title", ""),
                "workspace": client.get("workspace", {}).get("name", ""),
                "address": client.get("address", ""),
                "focusHistoryID": client.get("focusHistoryID", -1),
                "active": client.get("focusHistoryID") == 0
            })

        windows.sort(key=lambda window: window["focusHistoryID"])

        return windows

    except (subprocess.SubprocessError, json.JSONDecodeError, OSError) as error:
        print(f"Window monitor error: {error}", file=sys.stderr)
        return []


if __name__ == "__main__":
    print(json.dumps(get_windows(), ensure_ascii=False))
