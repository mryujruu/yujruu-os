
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
            timeout=5,
        )

        clients = json.loads(result.stdout)
        windows = []

        for client in clients:
            if not client.get("mapped", False):
                continue

            app_class = client.get("class", "").strip()
            if not app_class:
                continue

            position = client.get("at", [0, 0])
            size = client.get("size", [0, 0])

            windows.append({
                "class": app_class,
                "title": client.get("title", ""),
                "address": client.get("address", ""),
                "workspace": client.get("workspace", {}).get("name", ""),
                "focused": client.get("focusHistoryID", -1) == 0,
                "focusHistoryID": client.get("focusHistoryID", 9999),
                "x": position[0],
                "y": position[1],
                "width": size[0],
                "height": size[1],
            })

        print(json.dumps(windows))

    except Exception as error:
        print(json.dumps({"error": str(error)}))
        sys.exit(1)


if __name__ == "__main__":
    get_windows()
