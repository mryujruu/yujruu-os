from pathlib import Path
import shutil

settings = Path.home() / "Projects/yujruu-os/apps/settings/main.qml"
source = settings.read_text()

backup = settings.with_name("main.qml.classification-backup")
shutil.copy2(settings, backup)

start = source.find("// BACKGROUND SERVICES PAGE SECTION")
end = source.find("// ABOUT PAGE", start)

if start == -1 or end == -1:
    raise SystemExit("Could not locate Background Services section.")

section = source[start:end]

# Add category and reason below service description.
needle = "text: modelData.description"

if "modelData.category" not in section:
    pos = section.find(needle)
    if pos == -1:
        raise SystemExit("Could not locate service description.")

    line_end = section.find("\n", pos)
    block_end = section.find("}", line_end)

    insert = '''

                    Text {
                        width: parent.width
                        text: modelData.category
                        color: root.accentColor
                        font.pixelSize: 11
                        font.bold: true
                    }

                    Text {
                        width: parent.width
                        text: modelData.reason
                        color: root.isLight ? "#777780" : "#9999a5"
                        font.pixelSize: 11
                        wrapMode: Text.WordWrap
                    }
'''
    section = section[:block_end + 1] + insert + section[block_end + 1:]

source = source[:start] + section + source[end:]
settings.write_text(source)

print("Service categories UI added.")
print("Backup:", backup)
