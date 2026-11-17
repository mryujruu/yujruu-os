from pathlib import Path
import shutil

path = Path.home() / "Projects/yujruu-os/apps/settings/main.qml"
source = path.read_text()

backup = path.with_name("main.qml.filter-backup")
shutil.copy2(path, backup)

marker = "    // BACKGROUND SERVICES PAGE SECTION"
start = source.find(marker)

if start == -1:
    raise SystemExit("Services section not found")

section = source[start:]

if "property string serviceFilter" not in source:
    state_marker = "    property var backgroundServices: []"
    source = source.replace(
        state_marker,
        state_marker + '\n    property string serviceFilter: "All"',
        1
    )

buttons = '''
            Row {
                width: parent.width
                spacing: 8

                Repeater {
                    model: ["All", "Essential", "System", "Optional", "User Session"]

                    delegate: Rectangle {
                        width: filterText.implicitWidth + 24
                        height: 32
                        radius: 10
                        color: root.serviceFilter === modelData
                               ? root.accentColor
                               : (root.isLight ? "#e8e8ec" : "#25252d")

                        Text {
                            id: filterText
                            anchors.centerIn: parent
                            text: modelData
                            color: root.serviceFilter === modelData
                                   ? "#ffffff"
                                   : (root.isLight ? "#55555f" : "#ccccd4")
                            font.pixelSize: 11
                        }

                        MouseArea {
                            anchors.fill: parent
                            onClicked: root.serviceFilter = modelData
                        }
                    }
                }
            }
'''

if "root.serviceFilter === modelData" not in source:
    repeater_marker = "            Repeater {"
    pos = source.find(repeater_marker, start)
    if pos == -1:
        raise SystemExit("Services Repeater not found")
    source = source[:pos] + buttons + "\n" + source[pos:]

source = source.replace(
    "model: root.backgroundServices.filter(function(service) {",
    'model: root.backgroundServices.filter(function(service) {\n'
    '                if (root.serviceFilter !== "All" && service.category !== root.serviceFilter)\n'
    '                    return false\n',
    1
)

path.write_text(source)
print("Service filters added.")
print("Backup:", backup)
