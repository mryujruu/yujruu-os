
import Quickshell
import Quickshell.Io
import QtQuick
import QtQuick.Controls

FloatingWindow {
    id: root

    title: "Yujruu OS"
    implicitWidth: 1000
    implicitHeight: 680

    // Shared appearance settings
    property bool isLight: false
    property color accentColor: "#91a9ff"
    property real transparency: 0.95
    property real blurAmount: 20

    property string homeDirectory: String(Quickshell.env("HOME") || "")
    property string requestedConfigHome: String(Quickshell.env("XDG_CONFIG_HOME") || "")
    property string configHome: root.requestedConfigHome.startsWith("/") ? root.requestedConfigHome : (root.homeDirectory + "/.config")

    function projectFile(relativePath) {
        return decodeURIComponent(Qt.resolvedUrl(relativePath).toString().replace("file://", ""))
    }

    // Chromatic Engine
    property bool chromaticEnabled: false
    property var chromaticPalette: ({})

    // Base colors with Chromatic fallback
    property color backgroundColor: chromaticEnabled
    && chromaticPalette.background
    ? chromaticPalette.background
    : (isLight ? "#edf1f8" : "#111318")

    property color surfaceColor: chromaticEnabled
    && chromaticPalette.surface
    ? chromaticPalette.surface
    : (isLight ? "#ffffff" : "#191c24")

    property color cardColor: chromaticEnabled
    && chromaticPalette.surface
    ? chromaticPalette.surface
    : (isLight ? "#f3f5fa" : "#222631")

    property color mainTextColor: chromaticEnabled
    && chromaticPalette.text
    ? chromaticPalette.text
    : (isLight ? "#202738" : "#ffffff")

    property color secondaryTextColor: chromaticEnabled
    && chromaticPalette.muted
    ? chromaticPalette.muted
    : (isLight ? "#657087" : "#a0a6b5")

    property color transparentCardColor: Qt.rgba(
        cardColor.r,
        cardColor.g,
        cardColor.b,
        transparency
    )

    color: backgroundColor

    property var currentDateTime: new Date()

    property var systemStats: ({
        cpu: null,
        memory: null,
        storage: null
    })

    // Appearance file watcher
    FileView {
        id: appearanceFile

        path: root.configHome + "/yujruu-os/appearance.json"
        watchChanges: true

        onLoaded: {
            try {
                const data = JSON.parse(text())

                if (typeof data.isLight === "boolean")
                    root.isLight = data.isLight

                    if (typeof data.accentColor === "string")
                        root.accentColor = data.accentColor

                        if (typeof data.transparency === "number")
                            root.transparency = data.transparency

                            if (typeof data.blurAmount === "number")
                                root.blurAmount = data.blurAmount

                                if (
                                    data.chromatic
                                    && data.chromatic.enabled === true
                                ) {
                                    root.chromaticPalette = data.chromatic
                                    root.chromaticEnabled = true

                                    if (typeof data.chromatic.accent === "string")
                                        root.accentColor = data.chromatic.accent
                                } else {
                                    root.chromaticEnabled = false
                                    root.chromaticPalette = ({})
                                }

                                console.log(
                                    "Home appearance updated. Chromatic:",
                                    root.chromaticEnabled
                                )

            } catch (error) {
                console.error(
                    "Appearance JSON error:",
                    error
                )
            }
        }

        onFileChanged: reload()
    }

    // Clock
    Timer {
        interval: 1000
        running: true
        repeat: true

        onTriggered: {
            root.currentDateTime = new Date()
        }
    }

    // System Monitor
    Process {
        id: monitorProcess

        command: [
            "python",
            root.projectFile("../../core/system_monitor.py")
        ]

        running: true

        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    root.systemStats = JSON.parse(this.text)
                } catch (error) {
                    console.error(
                        "System Monitor JSON error:",
                        error
                    )
                }
            }
        }
    }

    // Refresh every 3 seconds
    Timer {
        interval: 3000
        running: true
        repeat: true

        onTriggered: {
            if (!monitorProcess.running)
                monitorProcess.running = true
        }
    }

    // Applications
    Process {
        id: settingsProcess

        command: [
            "qs",
            "-p",
            root.projectFile("../settings/main.qml")
        ]
    }

    Process {
        id: filesProcess
        command: ["thunar"]
    }

    Process {
        id: terminalProcess
        command: ["foot"]
    }

    Process {
        id: browserProcess
        command: ["brave-nightly"]
    }

    // Main background
    Rectangle {
        anchors.fill: parent
        color: root.backgroundColor

        Rectangle {
            anchors.fill: parent
            anchors.margins: 24
            radius: 24

            color: root.transparentCardColor

            border.color: Qt.rgba(
                root.accentColor.r,
                root.accentColor.g,
                root.accentColor.b,
                0.25
            )

            border.width: 1

            Column {
                anchors.fill: parent
                anchors.margins: 32
                spacing: 28

                // Welcome
                Column {
                    spacing: 6

                    Text {
                        text: "Welcome back"
                        color: root.secondaryTextColor
                        font.pixelSize: 15
                    }

                    Text {
                        text: "Yujruu."
                        color: root.accentColor
                        font.pixelSize: 34
                        font.bold: true
                    }
                }

                // Clock
                Rectangle {
                    width: parent.width
                    height: 125
                    radius: 18
                    color: root.transparentCardColor

                    Column {
                        anchors.left: parent.left
                        anchors.verticalCenter: parent.verticalCenter
                        anchors.leftMargin: 24
                        spacing: 8

                        Text {
                            text: Qt.formatDateTime(
                                root.currentDateTime,
                                "dddd, dd MMMM yyyy"
                            )

                            color: root.secondaryTextColor
                            font.pixelSize: 14
                        }

                        Text {
                            text: Qt.formatDateTime(
                                root.currentDateTime,
                                "hh:mm:ss"
                            )

                            color: root.mainTextColor
                            font.pixelSize: 38
                            font.bold: true
                        }
                    }
                }

                // System Overview
                Text {
                    text: "System Overview"
                    color: root.mainTextColor
                    font.pixelSize: 20
                    font.bold: true
                }

                Row {
                    width: parent.width
                    spacing: 14

                    Repeater {
                        model: ["CPU", "Memory", "Storage"]

                        Rectangle {
                            width: (parent.width - 28) / 3
                            height: 110
                            radius: 16
                            color: root.transparentCardColor

                            Column {
                                anchors.centerIn: parent
                                spacing: 9

                                Text {
                                    text: modelData
                                    color: root.secondaryTextColor
                                    font.pixelSize: 14
                                }

                                Text {
                                    text: {
                                        if (index === 0) {
                                            return root.systemStats.cpu === null
                                            ? "Loading..."
                                            : root.systemStats.cpu + "%"
                                        }

                                        if (index === 1) {
                                            return root.systemStats.memory
                                            ? root.systemStats.memory.usagePercent + "%"
                                            : "Loading..."
                                        }

                                        return root.systemStats.storage
                                        ? root.systemStats.storage.usagePercent + "%"
                                        : "Loading..."
                                    }

                                    color: root.accentColor
                                    font.pixelSize: 21
                                    font.bold: true
                                }

                                Text {
                                    text: {
                                        if (index === 0)
                                            return "Processor usage"

                                            if (index === 1 && root.systemStats.memory)
                                                return root.systemStats.memory.usedMB
                                                + " / "
                                                + root.systemStats.memory.totalMB
                                                + " MB"

                                                if (index === 2 && root.systemStats.storage)
                                                    return root.systemStats.storage.usedGB
                                                    + " / "
                                                    + root.systemStats.storage.totalGB
                                                    + " GB"

                                                    return "Waiting for data"
                                    }

                                    color: root.secondaryTextColor
                                    font.pixelSize: 11
                                }
                            }
                        }
                    }
                }

                // Quick Access
                Text {
                    text: "Quick Access"
                    color: root.mainTextColor
                    font.pixelSize: 20
                    font.bold: true
                }

                Row {
                    width: parent.width
                    spacing: 12

                    Repeater {
                        model: ["Settings", "Files", "Terminal", "Browser"]

                        Rectangle {
                            width: (parent.width - 36) / 4
                            height: 65
                            radius: 14

                            color: mouseArea.containsMouse
                            ? Qt.rgba(
                                root.accentColor.r,
                                root.accentColor.g,
                                root.accentColor.b,
                                0.22
                            )
                            : root.transparentCardColor

                            border.color: mouseArea.containsMouse
                            ? root.accentColor
                            : "transparent"

                            Behavior on color {
                                ColorAnimation {
                                    duration: 150
                                }
                            }

                            Text {
                                anchors.centerIn: parent
                                text: modelData
                                color: root.mainTextColor
                                font.pixelSize: 15
                            }

                            MouseArea {
                                id: mouseArea

                                anchors.fill: parent
                                hoverEnabled: true
                                cursorShape: Qt.PointingHandCursor

                                onClicked: {
                                    switch (index) {
                                        case 0:
                                            settingsProcess.startDetached()
                                            break
                                        case 1:
                                            filesProcess.startDetached()
                                            break
                                        case 2:
                                            terminalProcess.startDetached()
                                            break
                                        case 3:
                                            browserProcess.startDetached()
                                            break
                                    }
                                }
                            }
                        }
                    }
                }

                Item {
                    width: 1
                    height: 1
                }
            }
        }
    }
}
