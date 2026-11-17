from pathlib import Path
import shutil

monitor = Path.home() / "Projects/yujruu-os/core/services_monitor.py"

source = monitor.read_text()

backup = monitor.with_name("services_monitor.py.backup")
shutil.copy2(monitor, backup)

classification = '''

SERVICE_INFO = {
    "NetworkManager.service": ("Essential", "Manages network connections"),
    "firewalld.service": ("Essential", "Protects the system firewall"),
    "dbus-broker.service": ("Essential", "System communication service"),
    "systemd-logind.service": ("Essential", "Manages user sessions and login"),
    "sddm.service": ("Essential", "Graphical login manager"),
    "systemd-udevd.service": ("Essential", "Manages hardware devices"),
    "polkit.service": ("Essential", "Handles system permissions"),
    "avahi-daemon.service": ("Optional", "Discovers devices on the local network"),
    "bluetooth.service": ("Optional", "Manages Bluetooth devices"),
    "cups.service": ("Optional", "Manages printing"),
    "power-profiles-daemon.service": ("System", "Manages power profiles"),
}


def classify_service(name):
    if name.startswith("user@"):
        return "User Session", "Manages the user's desktop session"

    if name in SERVICE_INFO:
        return SERVICE_INFO[name]

    if name.startswith("systemd-"):
        return "System", "Core system management service"

    return "System", "System service; purpose not yet verified"

'''

if "def classify_service(name):" not in source:
    marker = "\ndef collect():"
    if marker not in source:
        raise SystemExit("Could not find collect()")

    source = source.replace(marker, classification + marker, 1)

needle = '''        results.append({
            "name": service,'''

replacement = '''        category, reason = classify_service(service)

        results.append({
            "name": service,
            "category": category,
            "reason": reason,'''

if '"category": category' not in source:
    if needle not in source:
        raise SystemExit("Could not find results section")
    source = source.replace(needle, replacement, 1)

monitor.write_text(source)

print("Service classifications added.")
print("Backup:", backup)
