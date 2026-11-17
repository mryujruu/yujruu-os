from pathlib import Path
import shutil

file = Path.home() / "Projects/yujruu-os/apps/settings/main.qml"
source = file.read_text()

backup = file.with_name("main.qml.before-filters")
shutil.copy2(file, backup)

if "property string serviceFilter:" not in source:
    marker = 'property var backgroundServices: []'
    if marker not in source:
        raise SystemExit("Could not find backgroundServices property")

    source = source.replace(
        marker,
        marker + '\n    property string serviceFilter: "All"',
        1
    )

old_model = '''        Repeater {
            model: root.backgroundServices

            delegate: Rectangle {'''

new_model = '''        Row {
            width: parent.width
            spacing: 7

            Repeater {
                model: ["All", "Essential", "System", "Optional", "User Session"]

                delegate: Rectangle {
                    required property string modelData

                    width: modelData === "User Session" ? 112 : 88
                    height: 34
                    radius: 9
                    color: root.serviceFilter === modelData
                        ? root.accentColor
                        : Qt.rgba(1, 1, 1, 0.07)

                    Text {
                        anchors.centerIn: parent
                        text: modelData
                        font.pixelSize: 10
                        font.bold: true
                        color: root.serviceFilter === modelData
                            ? "#17171c"
                            : root.mainTextColor
                    }

                    MouseArea {
                        anchors.fill: parent
                        cursorShape: Qt.PointingHandCursor
                        onClicked: root.serviceFilter = modelData
                    }
                }
            }
        }

        Repeater {
            model: root.backgroundServices.filter(function(service) {
                return root.serviceFilter === "All" ||
                       service.category === root.serviceFilter
            })

            delegate: Rectangle {'''

if "root.backgroundServices.filter(function(service)" not in source:
    if old_model not in source:
        raise SystemExit("Could not find services repeater")
    source = source.replace(old_model, new_model, 1)

file.write_text(source)

print("Service filters added successfully.")
print("Backup:", backup)
