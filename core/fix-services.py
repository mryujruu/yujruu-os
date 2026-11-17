
from pathlib import Path
import re
import shutil

path = Path.home() / "Projects/yujruu-os/apps/settings/main.qml"
source = path.read_text()

# Backup
backup = path.with_suffix(".qml.services-backup")
shutil.copy2(path, backup)

# Fix output parsing
source = source.replace(
    'text.trim().split("\\\\n")',
    'text.trim().split("\\n")'
)
source = source.replace(
    'line.trim().split(/\\\\s+/)',
    'line.trim().split(/\\s+/)'
)

# Replace Refresh rectangle with a real button
pattern = re.compile(
    r'''            Rectangle \{
                width: 130
                height: 38
                radius: 10
                color: root\.accentColor

                Text \{
                    anchors\.centerIn: parent
                    text: "Refresh"
                    color: "#17171c"
                    font\.bold: true
                \}

                MouseArea \{
                    anchors\.fill: parent
                    onClicked: root\.refreshServices\(\)
                \}
            \}''',
    re.MULTILINE
)

replacement = '''            Button {
                width: 130
                height: 38
                text: "Refresh"
                onClicked: root.refreshServices()

                background: Rectangle {
                    radius: 10
                    color: root.accentColor
                }

                contentItem: Text {
                    text: parent.text
                    color: "#17171c"
                    font.bold: true
                    horizontalAlignment: Text.AlignHCenter
                    verticalAlignment: Text.AlignVCenter
                }
            }'''

if "onClicked: root.refreshServices()" not in source:
    source, count = pattern.subn(replacement, source, count=1)
    if count != 1:
        shutil.copy2(backup, path)
        raise SystemExit("Could not find Refresh button. Original file restored.")

path.write_text(source)
print("Services UI fixed.")
print(f"Backup: {backup}")
