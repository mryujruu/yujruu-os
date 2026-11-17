
import Quickshell
import Quickshell.Io
import QtQuick
import QtQuick.Controls

PanelWindow {
    id: root

    implicitWidth: 1180
    implicitHeight: 1000

    visible: false
    focusable: true

    anchors {
        top: true
        bottom: true
        right: true
    }

    color: "#101014"

    property var apps: []
    property var planets: []
    property string selectedPlanetId: "development"
    property string searchText: ""

    property var positions: [
        { x: 0.24, y: 0.49, size: 230 },
        { x: 0.69, y: 0.23, size: 175 },
        { x: 0.79, y: 0.72, size: 165 },
        { x: 0.27, y: 0.84, size: 155 },
        { x: 0.53, y: 0.77, size: 145 }
    ]

    property var selectedPlanet: {
        for (let i = 0; i < planets.length; i++) {
            if (planets[i].id === selectedPlanetId)
                return planets[i]
        }
        return null
    }

    property var searchResults: {
        if (!searchText.trim())
            return []

        let q = searchText.toLowerCase()

        return apps.filter(app =>
            app.name.toLowerCase().includes(q)
        )
    }

    Process {
        id: appScanner
        command: [
            "python",
            "/home/yujruu/Projects/yujruu-os/core/launcher/app_scanner.py"
        ]
        running: true

        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    root.apps = JSON.parse(text)
                } catch (error) {
                    console.log("Scanner error:", error)
                }
            }
        }
    }

    Process {
        id: planetReader
        command: [
            "cat",
            "/home/yujruu/Projects/yujruu-os/apps/launcher/planets.json"
        ]
        running: true

        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    root.planets = JSON.parse(text).planets
                } catch (error) {
                    console.log("Planet config error:", error)
                }
            }
        }
    }

    Process {
        id: appLauncher
        command: [
            "python",
            "/home/yujruu/Projects/yujruu-os/core/launcher/app_scanner.py",
            "launch",
            root.pendingAppId
        ]
        running: false
    }

    property string pendingAppId: ""

    Rectangle {
        anchors.fill: parent
        color: "#101014"
    }

    // BACKGROUND STARS
    Canvas {
        anchors.fill: parent

        onPaint: {
            let ctx = getContext("2d")

            ctx.clearRect(0, 0, width, height)

            for (let i = 0; i < 90; i++) {
                let x = (i * 137.5 + 23) % width
                let y = (i * 79.3 + 41) % height
                let r = i % 5 === 0 ? 1.5 : 0.7

                ctx.beginPath()
                ctx.arc(x, y, r, 0, Math.PI * 2)
                ctx.fillStyle = i % 4 === 0
                    ? "#77717F"
                    : "#45434E"
                ctx.fill()
            }
        }
    }

    Column {
        anchors.fill: parent
        anchors.margins: 28
        spacing: 16

        // HEADER
        Row {
            width: parent.width
            height: 65
            spacing: 12

            Column {
                spacing: 5

                Text {
                    text: "YUJRUU OS"
                    color: "#D6B67A"
                    font.pixelSize: 11
                    font.bold: true
                    font.letterSpacing: 3
                }

                Text {
                    text: "Cosmic Launcher"
                    color: "#E9E7EB"
                    font.pixelSize: 23
                    font.weight: Font.Light
                }
            }

            Item {
                width: parent.width - 330
                height: 1
            }

            Text {
                text: "EXPLORE YOUR APPLICATIONS"
                color: "#777580"
                font.pixelSize: 9
                font.letterSpacing: 2
                anchors.verticalCenter: parent.verticalCenter
            }
        }

        // SEARCH
        Rectangle {
            width: parent.width
            height: 45
            radius: 10
            color: "#19191F"
            border.color: "#33313A"
            border.width: 1

            Row {
                anchors.fill: parent
                anchors.leftMargin: 16
                anchors.rightMargin: 16
                spacing: 12

                Text {
                    text: "⌕"
                    color: "#D6B67A"
                    font.pixelSize: 24
                    anchors.verticalCenter: parent.verticalCenter
                }

                TextInput {
                    id: searchInput
                    width: parent.width - 45
                    height: parent.height
                    verticalAlignment: TextInput.AlignVCenter
                    color: "#E9E7EB"
                    font.pixelSize: 13
                    text: root.searchText
                    onTextChanged: root.searchText = text
                    clip: true

                    Text {
                        anchors.fill: parent
                        verticalAlignment: Text.AlignVCenter
                        text: "Search or fly to a planet..."
                        color: "#66646F"
                        visible: searchInput.text.length === 0
                        font.pixelSize: 13
                    }
                }
            }
        }

        // COSMIC FIELD
        Item {
            id: cosmicField

            width: parent.width
            height: parent.height - 160
            clip: true

            Repeater {
                model: root.planets

                delegate: Item {
                    id: planetNode

                    required property var modelData
                    required property int index

                    property var planetApps: root.apps.filter(
                        app => modelData.apps.includes(app.id)
                    )

                    property real orbitSize: root.positions[index]
                        ? root.positions[index].size : 145

                    property bool active:
                        root.selectedPlanetId === modelData.id

                    width: orbitSize * 1.75
                    height: orbitSize * 1.75

                    x: cosmicField.width *
                       (root.positions[index] ? root.positions[index].x : 0.5)
                       - width / 2

                    y: cosmicField.height *
                       (root.positions[index] ? root.positions[index].y : 0.5)
                       - height / 2

                    Behavior on x {
                        NumberAnimation { duration: 450; easing.type: Easing.OutCubic }
                    }

                    Behavior on y {
                        NumberAnimation { duration: 450; easing.type: Easing.OutCubic }
                    }

                    // DASHED ORBIT
                    Canvas {
                        anchors.fill: parent

                        onPaint: {
                            let ctx = getContext("2d")
                            ctx.clearRect(0, 0, width, height)

                            ctx.beginPath()
                            ctx.ellipse(
                                5, 5,
                                width - 10,
                                height - 10
                            )

                            ctx.setLineDash([4, 7])
                            ctx.lineWidth = 1
                            ctx.strokeStyle = planetNode.active
                                ? "#77717E"
                                : "#44414B"
                            ctx.stroke()
                        }
                    }

                    // PLANET
                    Rectangle {
                        id: planetBody

                        width: orbitSize * 0.63
                        height: width
                        radius: width / 2

                        anchors.centerIn: parent

                        color: "#17171D"
                        border.width: planetNode.active ? 1.5 : 1
                        border.color: modelData.color

                        Rectangle {
                            anchors.fill: parent
                            anchors.margins: 9
                            radius: width / 2
                            color: "transparent"
                            border.color: modelData.color
                            border.width: 1
                            opacity: 0.28
                        }

                        Column {
                            anchors.centerIn: parent
                            spacing: 8

                            Text {
                                text: modelData.name
                                color: "#E8E5EC"
                                font.pixelSize: planetNode.active ? 16 : 13
                                font.weight: Font.Light
                                anchors.horizontalCenter: parent.horizontalCenter
                            }

                            Rectangle {
                                width: 85
                                height: 1
                                color: modelData.color
                                opacity: 0.45
                                anchors.horizontalCenter: parent.horizontalCenter
                            }

                            Text {
                                text: planetNode.planetApps.length + " MOONS"
                                color: "#898590"
                                font.pixelSize: 8
                                font.letterSpacing: 1
                                anchors.horizontalCenter: parent.horizontalCenter
                            }

                            Rectangle {
                                width: 90
                                height: 23
                                radius: 12
                                color: planetNode.active
                                    ? "#35303A" : "#24232A"
                                border.color: modelData.color
                                border.width: 1
                                anchors.horizontalCenter: parent.horizontalCenter

                                Text {
                                    anchors.centerIn: parent
                                    text: "OPEN PLANET"
                                    color: "#E4D5B7"
                                    font.pixelSize: 8
                                    font.bold: true
                                }

                                MouseArea {
                                    anchors.fill: parent
                                    onClicked: {
                                        root.selectedPlanetId = modelData.id
                                    }
                                }
                            }
                        }

                        MouseArea {
                            anchors.fill: parent
                            onClicked: {
                                root.selectedPlanetId = modelData.id
                            }
                        }
                    }

                    // MOONS
                    Repeater {
                        model: planetNode.planetApps

                        delegate: Item {
                            required property var modelData
                            required property int index

                            property real angle:
                                (index / Math.max(1, planetNode.planetApps.length))
                                * Math.PI * 2 - Math.PI / 2

                            property real orbitRadius:
                                planetNode.orbitSize * 0.78

                            width: 110
                            height: 28

                            x: planetNode.width / 2
                                + Math.cos(angle) * orbitRadius
                                - width / 2

                            y: planetNode.height / 2
                                + Math.sin(angle) * orbitRadius
                                - height / 2

                            visible: planetNode.active ||
                                root.searchText.length > 0

                            Row {
                                anchors.centerIn: parent
                                spacing: 7

                                Rectangle {
                                    width: 8
                                    height: 8
                                    radius: 4
                                    anchors.verticalCenter: parent.verticalCenter

                                    color: [
                                        "#D9A76C",
                                        "#82B6D0",
                                        "#B39AE3",
                                        "#8EBF9D",
                                        "#D78EAA",
                                        "#C6BD83",
                                        "#80C5BC"
                                    ][index % 7]
                                }

                                Text {
                                    text: modelData.name
                                    color: "#DAD7E0"
                                    font.pixelSize: 9
                                    anchors.verticalCenter: parent.verticalCenter
                                    elide: Text.ElideRight
                                    width: 85
                                }
                            }

                            MouseArea {
                                anchors.fill: parent
                                cursorShape: Qt.PointingHandCursor

                                onClicked: {
                                    root.pendingAppId = modelData.id
                                    appLauncher.running = true
                                }
                            }
                        }
                    }
                }
            }

            // SEARCH RESULTS
            Rectangle {
                anchors.fill: parent
                visible: root.searchText.length > 0
                color: "#101014"
                opacity: 0.97

                Column {
                    anchors.centerIn: parent
                    width: 430
                    spacing: 9

                    Text {
                        text: "SEARCH RESULTS"
                        color: "#D6B67A"
                        font.pixelSize: 10
                        font.letterSpacing: 2
                    }

                    Repeater {
                        model: root.searchResults

                        delegate: Rectangle {
                            required property var modelData

                            width: parent.width
                            height: 48
                            radius: 9
                            color: "#1D1C24"
                            border.color: "#33313A"

                            Row {
                                anchors.fill: parent
                                anchors.leftMargin: 15
                                spacing: 12

                                Text {
                                    text: "●"
                                    color: "#D6B67A"
                                    anchors.verticalCenter: parent.verticalCenter
                                }

                                Text {
                                    text: modelData.name
                                    color: "#E9E7EB"
                                    font.pixelSize: 12
                                    anchors.verticalCenter: parent.verticalCenter
                                }
                            }

                            MouseArea {
                                anchors.fill: parent
                                onClicked: {
                                    root.pendingAppId = modelData.id
                                    appLauncher.running = true
                                }
                            }
                        }
                    }

                    Text {
                        visible: root.searchResults.length === 0
                        text: "No applications found"
                        color: "#88848F"
                        font.pixelSize: 12
                    }
                }
            }
        }

        // FOOTER
        Rectangle {
            width: parent.width
            height: 35
            color: "#19191F"
            radius: 8
            border.color: "#302E37"

            Row {
                anchors.centerIn: parent
                spacing: 32

                Text {
                    text: "CLICK A PLANET TO EXPLORE"
                    color: "#85818D"
                    font.pixelSize: 9
                    font.letterSpacing: 1
                }

                Text {
                    text: "CLICK A MOON TO LAUNCH"
                    color: "#85818D"
                    font.pixelSize: 9
                    font.letterSpacing: 1
                }

                Text {
                    text: "ESC TO CLOSE"
                    color: "#D6B67A"
                    font.pixelSize: 9
                    font.letterSpacing: 1
                }
            }
        }
    }

    Shortcut {
        sequence: "Escape"
        onActivated: root.visible = false

    }
IpcHandler {
    target: "yujruuLauncher"

    function toggle(): void {
        root.visible = !root.visible
    }
}
}
