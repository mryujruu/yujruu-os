from pathlib import Path
import shutil

file = Path.home() / "Projects/yujruu-os/apps/settings/main.qml"
source = file.read_text()

backup = file.with_name("main.qml.before-service-cards")
shutil.copy2(file, backup)

source = source.replace(
    "height: 94\n                radius: 12",
    "height: 126\n                radius: 12",
    1
)

old = '''                    Text {
                        width: parent.width
                        text: modelData.description
                        color: root.isLight ? "#777780" : "#9999a5"
                        font.pixelSize: 11
                        elide: Text.ElideRight
                    }'''

new = old + '''

                    Text {
                        width: parent.width
                        text: modelData.category + "  •  " + modelData.reason
                        color: root.accentColor
                        font.pixelSize: 11
                        elide: Text.ElideRight
                    }'''

if "modelData.category + " not in source:
    if old not in source:
        raise SystemExit("Description block not found. No changes made.")
    source = source.replace(old, new, 1)

file.write_text(source)

print("Service cards updated successfully.")
print("Backup:", backup)
