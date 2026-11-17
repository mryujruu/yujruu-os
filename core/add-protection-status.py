from pathlib import Path
import shutil

path = Path.home() / "Projects/yujruu-os/apps/settings/main.qml"
source = path.read_text()

backup = path.with_name("main.qml.protection-backup")
shutil.copy2(path, backup)

old_height = '''                height: 126
                radius: 12'''

new_height = '''                height: 148
                radius: 12'''

if old_height not in source:
    raise SystemExit("Service card height not found.")

source = source.replace(old_height, new_height, 1)

marker = '''                    Text {
                        width: parent.width
                        text: "CPU: " +'''

protection = '''                    Text {
                        width: parent.width
                        text: modelData.protected
                              ? "Protected • System changes restricted"
                              : "Not Protected • Optional service"
                        color: root.secondaryTextColor
                        font.pixelSize: 10
                        font.bold: true
                    }

'''

if "System changes restricted" not in source:
    if marker not in source:
        raise SystemExit("Resource information section not found.")

    source = source.replace(marker, protection + marker, 1)

path.write_text(source)

print("Protection status added successfully.")
print("Backup:", backup)
