
from pathlib import Path

path = Path.home() / "Projects/yujruu-os/apps/settings/main.qml"
source = path.read_text()

state_anchor = '    property string pendingProfile: ""'

state_code = '''
    // BACKGROUND SERVICES
    property var backgroundServices: []
    property bool servicesLoading: false

    function refreshServices() {
        if (!servicesReader.running) {
            servicesLoading = true
            servicesReader.running = true
        }
    }
'''

if "property var backgroundServices" not in source:
    if state_anchor not in source:
        raise SystemExit("ERROR: Could not find state anchor.")
    source = source.replace(state_anchor, state_anchor + "\n" + state_code, 1)

process_anchor = '''    Component.onCompleted: {
        root.refreshProfile()
    }'''

process_code = '''
    Component.onCompleted: {
        root.refreshProfile()
        root.refreshServices()
    }

    Process {
        id: servicesReader

        command: [
            "systemctl",
            "list-units",
            "--type=service",
            "--state=running",
            "--no-legend",
            "--no-pager"
        ]

        stdout: StdioCollector {
            onStreamFinished: {
                const lines = text.trim().split("\\\\n")
                const services = []

                for (let line of lines) {
                    const parts = line.trim().split(/\\\\s+/)

                    if (parts.length >= 4) {
                        services.push({
                            name: parts[0],
                            state: parts[2],
                            description: parts.slice(4).join(" ") || parts[0]
                        })
                    }
                }

                root.backgroundServices = services
                root.servicesLoading = false
            }
        }

        onExited: (exitCode) => {
            if (exitCode !== 0)
                root.servicesLoading = false
        }
    }
'''

if "id: servicesReader" not in source:
    if process_anchor not in source:
        raise SystemExit("ERROR: Could not find Component.onCompleted.")
    source = source.replace(process_anchor, process_code.strip(), 1)

ui_anchor = "    // ABOUT PAGE"

ui_code = '''
    // BACKGROUND SERVICES PAGE SECTION
    Column {
        width: contentColumn.width
        spacing: 16
        visible: root.currentPage === 2

        Rectangle {
            width: parent.width
            height: 1
            color: Qt.rgba(1, 1, 1, 0.10)
        }

        Text {
            text: "Background Services"
            color: root.isLight ? "#202027" : "#f2f2f7"
            font.pixelSize: 21
            font.bold: true
        }

        Text {
            text: "View currently running system services."
            color: root.isLight ? "#777780" : "#9999a5"
            font.pixelSize: 13
        }

        Row {
            width: parent.width
            spacing: 12

            Rectangle {
                width: 130
                height: 38
                radius: 10
                color: root.accentColor

                Text {
                    anchors.centerIn: parent
                    text: "Refresh"
                    color: "#17171c"
                    font.bold: true
                }

                MouseArea {
                    anchors.fill: parent
                    onClicked: root.refreshServices()
                }
            }

            Text {
                anchors.verticalCenter: parent.verticalCenter
                text: root.backgroundServices.length + " running services"
                color: root.isLight ? "#777780" : "#9999a5"
                font.pixelSize: 13
            }
        }

        Text {
            visible: root.servicesLoading
            text: "Loading services..."
            color: root.isLight ? "#777780" : "#9999a5"
        }

        Repeater {
            model: root.backgroundServices

            delegate: Rectangle {
                width: parent.width
                height: 68
                radius: 12
                color: root.isLight
                    ? "#eeeeF3"
                    : Qt.rgba(1, 1, 1, 0.055)

                Column {
                    anchors.left: parent.left
                    anchors.leftMargin: 14
                    anchors.verticalCenter: parent.verticalCenter
                    width: parent.width - 28
                    spacing: 5

                    Text {
                        width: parent.width
                        text: modelData.name
                        color: root.isLight ? "#25252d" : "#f2f2f7"
                        font.pixelSize: 13
                        font.bold: true
                        elide: Text.ElideRight
                    }

                    Text {
                        width: parent.width
                        text: modelData.description
                        color: root.isLight ? "#777780" : "#9999a5"
                        font.pixelSize: 11
                        elide: Text.ElideRight
                    }
                }
            }
        }
    }

'''

if "BACKGROUND SERVICES PAGE SECTION" not in source:
    if ui_anchor not in source:
        raise SystemExit("ERROR: Could not find About page anchor.")
    source = source.replace(ui_anchor, ui_code + ui_anchor, 1)

path.write_text(source)
print("Background Services added successfully.")
