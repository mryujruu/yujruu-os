pragma ComponentBehavior: Bound

import Quickshell
import Quickshell.Io
import QtQuick

Item {
    id: root

    property string clientPath: ""
    property color mainTextColor: "#F4F4F5"
    property color secondaryTextColor: "#A1A1AA"
    property color accentColor: "#AC8FAB"
    property color cardSurfaceColor: "#18181D"
    property var modeState: ({mode: "daily", fullExperienceEnabled: true, ownedSettings: {}, warnings: []})
    property string statusText: "Checking Core service…"
    property string pendingMode: ""
    property bool busy: false

    implicitHeight: content.implicitHeight

    function refresh() {
        if (!statusReader.running)
            statusReader.running = true
    }

    function selectMode(mode) {
        if (root.busy || root.modeState.mode === mode)
            return
        root.pendingMode = mode
        root.statusText = "Requesting " + (mode === "hybrid-gaming" ? "Hybrid Gaming Mode" : "Daily Experience") + "…"
        modeWriter.command = ["python3", root.clientPath, "set-mode", mode]
        root.busy = true
        modeWriter.running = true
    }

    function selectFullExperience(enabled) {
        if (root.busy || root.modeState.fullExperienceEnabled === enabled)
            return
        root.pendingMode = "full-experience"
        root.statusText = "Updating Full Experience Switch…"
        modeWriter.command = ["python3", root.clientPath, "set-full-experience", enabled ? "on" : "off"]
        root.busy = true
        modeWriter.running = true
    }

    Process {
        id: statusReader
        command: ["python3", root.clientPath, "status"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    root.modeState = JSON.parse(text)
                    root.statusText = "Core service connected"
                } catch (error) {
                    root.statusText = "Core returned an invalid status response"
                }
            }
        }
        stderr: StdioCollector { id: statusErrors }
        onExited: (exitCode) => {
            if (exitCode !== 0)
                root.statusText = statusErrors.text.trim() || "Core service is unavailable"
        }
    }

    Process {
        id: modeWriter
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    root.modeState = JSON.parse(text)
                    root.statusText = root.pendingMode === "full-experience"
                        ? (root.modeState.fullExperienceEnabled ? "Full Experience is enabled" : "Full Experience is disabled")
                        : (root.modeState.mode === "hybrid-gaming" ? "Hybrid Gaming Mode is active" : "Daily Experience is active")
                } catch (error) {
                    root.statusText = "Core returned an invalid mode response"
                }
            }
        }
        stderr: StdioCollector { id: writerErrors }
        onExited: (exitCode) => {
            root.busy = false
            if (exitCode !== 0)
                root.statusText = writerErrors.text.trim() || "Mode transition failed"
            root.pendingMode = ""
            root.refresh()
        }
    }

    Column {
        id: content
        width: parent.width
        spacing: 18

        Column {
            width: parent.width
            spacing: 7
            Text {
                text: "Experience Modes"
                color: root.mainTextColor
                font.pixelSize: 28
                font.bold: true
            }
            Text {
                width: parent.width
                text: "One desktop, with optional behavior changes that can be reversed safely."
                color: root.secondaryTextColor
                font.pixelSize: 12
                wrapMode: Text.WordWrap
            }
        }

        Row {
            width: parent.width
            spacing: 12

            Repeater {
                model: [
                    {name: "daily", title: "Daily Experience", detail: "The normal desktop state. No extra performance profile is forced."},
                    {name: "hybrid-gaming", title: "Hybrid Gaming", detail: "Keeps the same desktop and requests the Performance power profile when supported."}
                ]
                delegate: Rectangle {
                    required property var modelData
                    width: (parent.width - 12) / 2
                    height: 190
                    radius: 14
                    color: root.modeState.mode === modelData.name ? "#29232D" : root.cardSurfaceColor
                    border.width: root.modeState.mode === modelData.name ? 2 : 1
                    border.color: root.modeState.mode === modelData.name ? root.accentColor : "#303038"
                    opacity: root.busy ? 0.65 : 1

                    Column {
                        anchors.fill: parent
                        anchors.margins: 17
                        spacing: 11
                        Text {
                            text: modelData.title
                            color: root.mainTextColor
                            font.pixelSize: 15
                            font.bold: true
                            wrapMode: Text.WordWrap
                        }
                        Text {
                            width: parent.width
                            text: modelData.detail
                            color: root.secondaryTextColor
                            font.pixelSize: 10
                            wrapMode: Text.WordWrap
                        }
                        Item { width: 1; height: 1 }
                        Text {
                            text: root.modeState.mode === modelData.name ? "ACTIVE" : "SELECT MODE"
                            color: root.modeState.mode === modelData.name ? root.accentColor : root.secondaryTextColor
                            font.pixelSize: 9
                            font.bold: true
                            font.letterSpacing: 1.2
                        }
                    }
                    MouseArea {
                        anchors.fill: parent
                        enabled: !root.busy && root.modeState.mode !== modelData.name
                        cursorShape: enabled ? Qt.PointingHandCursor : Qt.ArrowCursor
                        onClicked: root.selectMode(modelData.name)
                    }
                }
            }
        }


        Rectangle {
            width: parent.width
            height: 78
            radius: 12
            color: root.cardSurfaceColor
            border.color: "#303038"
            Row {
                anchors.fill: parent
                anchors.margins: 16
                spacing: 14
                Column {
                    anchors.verticalCenter: parent.verticalCenter
                    width: parent.width - 70
                    spacing: 5
                    Text {
                        text: "Full Experience Switch"
                        color: root.mainTextColor
                        font.pixelSize: 13
                        font.bold: true
                    }
                    Text {
                        width: parent.width
                        text: root.modeState.fullExperienceEnabled ? "The complete integrated desktop experience is enabled." : "Optional integrated experience features are disabled."
                        color: root.secondaryTextColor
                        font.pixelSize: 10
                        wrapMode: Text.WordWrap
                    }
                }
                Rectangle {
                    width: 46
                    height: 26
                    radius: 13
                    anchors.verticalCenter: parent.verticalCenter
                    color: root.modeState.fullExperienceEnabled ? root.accentColor : "#45454F"
                    Rectangle {
                        width: 18
                        height: 18
                        radius: 9
                        y: 4
                        x: root.modeState.fullExperienceEnabled ? 24 : 4
                        color: "#FFFFFF"
                    }
                }
            }
            MouseArea {
                anchors.fill: parent
                enabled: !root.busy
                cursorShape: enabled ? Qt.PointingHandCursor : Qt.ArrowCursor
                onClicked: root.selectFullExperience(!root.modeState.fullExperienceEnabled)
            }
        }

        Rectangle {
            width: parent.width
            height: Math.max(88, details.implicitHeight + 32)
            radius: 12
            color: root.cardSurfaceColor
            border.color: "#303038"
            Column {
                id: details
                anchors.fill: parent
                anchors.margins: 16
                spacing: 7
                Text {
                    text: "MODE STATUS"
                    color: root.accentColor
                    font.pixelSize: 9
                    font.bold: true
                    font.letterSpacing: 1.3
                }
                Text {
                    width: parent.width
                    text: root.statusText
                    color: root.mainTextColor
                    font.pixelSize: 11
                    wrapMode: Text.WordWrap
                }
                Text {
                    visible: root.modeState.warnings && root.modeState.warnings.length > 0
                    width: parent.width
                    text: root.modeState.warnings ? root.modeState.warnings.join("\n") : ""
                    color: "#D6A66B"
                    font.pixelSize: 10
                    wrapMode: Text.WordWrap
                }
            }
        }

        Text {
            width: parent.width
            text: "Gaming Mode only restores a power profile if it still owns the value it applied. If another app or you change the profile, that newer choice is preserved. Protected services and system files are never changed by this switch."
            color: root.secondaryTextColor
            font.pixelSize: 10
            wrapMode: Text.WordWrap
        }
    }

    Component.onCompleted: refresh()
}
