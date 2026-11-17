from pathlib import Path
import shutil

monitor = Path.home() / "Projects/yujruu-os/core/services_monitor.py"
source = monitor.read_text()

backup = monitor.with_name("services_monitor.py.database-backup")
shutil.copy2(monitor, backup)

if "import json" not in source:
    source = "import json\n" + source

start = source.find("def classify_service(name):")
end = source.find("\ndef collect():", start)

if start == -1 or end == -1:
    raise SystemExit("Could not locate classification function.")

new_function = '''
def classify_service(name):
    database_path = (
        Path.home() / "Projects/yujruu-os/core/services-database.json"
    )

    try:
        with open(database_path, "r", encoding="utf-8") as file:
            database = json.load(file)

        info = database.get("services", {}).get(name)

        if info:
            return info

    except (OSError, json.JSONDecodeError) as error:
        print("Database warning:", error)

    if name.startswith("user@"):
        return {
            "category": "User Session",
            "description": "User desktop session",
            "reason": "Manages the user's desktop session",
            "protected": True
        }

    return {
        "category": "System",
        "description": "Unknown service",
        "reason": "Service purpose has not been verified",
        "protected": True
    }

'''

source = source[:start] + new_function + source[end:]

source = source.replace(
    '        category, reason = classify_service(service)',
    '        info = classify_service(service)',
    1
)

source = source.replace(
    '            "category": category,\n'
    '            "reason": reason,',
    '            "category": info["category"],\n'
    '            "reason": info["reason"],\n'
    '            "protected": info.get("protected", True),',
    1
)

source = source.replace(
    '"description": after.get("Description", service),',
    '"description": info.get("description") or after.get("Description", service),',
    1
)

monitor.write_text(source)

print("Service database connected successfully.")
print("Backup:", backup)
