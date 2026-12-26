import Quickshell
import Quickshell.Io
import Quickshell.Wayland
import Quickshell.Hyprland
import QtQuick

PanelWindow {
    id: root

    property var themeTokens: ({})
    property var targetScreen: Quickshell.screens.find(output => Hyprland.focusedMonitor && output.name === Hyprland.focusedMonitor.name) || (Quickshell.screens.length > 0 ? Quickshell.screens[0] : null)
    property string actionPath: decodeURIComponent(Qt.resolvedUrl("../../core/integrations/session_actions.py").toString().replace("file://", ""))
    property var availableActions: ({})
    property string statusText: "Checking session actions…"
    property string pendingAction: ""
    property bool confirmationVisible: false

    screen: targetScreen
    visible: false
    color: "transparent"
    focusable: true
    exclusiveZone: 0
    implicitWidth: 360
    implicitHeight: 520
    anchors { top: true; right: true }
    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.keyboardFocus: WlrKeyboardFocus.OnDemand

    function refresh() {
        if (!statusReader.running)
            statusReader.running = true
    }

    function requestAction(action) {
        if (!availableActions[action]) {
            statusText = action + " is unavailable in this session"
            return
        }
        if (action === "lock") {
            pendingAction = action
            actionRunner.command = ["python3", actionPath, pendingAction]
            actionRunner.running = true
            statusText = "Requesting lock…"
            return
        }
        pendingAction = action
        confirmationVisible = true
    }

    function confirmAction() {
        if (!pendingAction || actionRunner.running)
            return
        confirmationVisible = false
        actionRunner.command = ["python3", actionPath, pendingAction]
        actionRunner.running = true
        statusText = "Requesting " + pendingAction + "…"
    }

    IpcHandler {
        target: "yujruuSessionDrawer"
        function toggle() { root.visible = !root.visible; if (root.visible) root.refresh() }
        function open() { root.visible = true; root.refresh() }
        function close() { root.visible = false; root.confirmationVisible = false }
    }

    Shortcut {
        sequence: "Escape"
        context: Qt.ApplicationShortcut
        enabled: root.visible
        onActivated: {
            if (root.confirmationVisible)
                root.confirmationVisible = false
            else
                root.visible = false
        }
    }

    Process {
        id: statusReader
        command: ["python3", root.actionPath, "snapshot"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    root.availableActions = JSON.parse(text)
                    root.statusText = "Session actions ready"
                } catch (error) {
                    root.statusText = "Could not read session capabilities"
                    console.warn("Session capability response:", error)
                }
            }
        }
        stderr: StdioCollector { id: statusErrors }
        onExited: (exitCode) => {
            if (exitCode !== 0 && root.statusText === "Checking session actions…")
                root.statusText = statusErrors.text.trim() || "Session capabilities unavailable"
        }
    }

    Process {
        id: actionRunner
        stdout: StdioCollector { }
        stderr: StdioCollector { id: actionErrors }
        onExited: (exitCode) => {
            if (exitCode === 0) {
                root.statusText = root.pendingAction + " request sent"
                root.visible = false
            } else {
                root.statusText = actionErrors.text.trim() || (root.pendingAction + " request failed")
            }
            root.pendingAction = ""
        }
    }

    Component.onCompleted: refresh()

    Rectangle {
        anchors.fill: parent
        radius: 20
        color: root.themeTokens["background.sidebar"] || "#101014"
        border.color: root.themeTokens["border.default"] || "#453B4A"

        Column {
            anchors.fill: parent
            anchors.margins: 20
            spacing: 14

            Row {
                width: parent.width
                height: 40
                Column {
                    spacing: 3
                    Text { text: "SESSION"; color: root.themeTokens["accent.primary"] || "#AC8FAB"; font.pixelSize: 9; font.bold: true; font.letterSpacing: 1.6 }
                    Text { text: "Power & session"; color: root.themeTokens["text.primary"] || "#F4F4F5"; font.pixelSize: 20; font.bold: true }
                }
                Item { width: Math.max(0, parent.width - 210); height: 1 }
                Text {
                    text: "×"
                    color: root.themeTokens["text.secondary"] || "#A1A1AA"
                    font.pixelSize: 19
                    focus: true
                    activeFocusOnTab: true
                    Accessible.role: Accessible.Button
                    Accessible.name: "Close session drawer"
                    Keys.onReturnPressed: root.visible = false
                    Keys.onEnterPressed: root.visible = false
                    Keys.onSpacePressed: root.visible = false
                    MouseArea { anchors.fill: parent; anchors.margins: -8; onClicked: root.visible = false }
                }
            }

            Text {
                width: parent.width
                text: "Choose a session action. Power actions require confirmation before they are sent."
                color: root.themeTokens["text.secondary"] || "#A1A1AA"
                font.pixelSize: 10
                wrapMode: Text.WordWrap
            }

            Repeater {
                model: [
                    {key: "lock", title: "Lock Screen", detail: "Lock the current login session"},
                    {key: "logout", title: "Log Out", detail: "End the current login session"},
                    {key: "suspend", title: "Suspend", detail: "Put the computer into sleep mode"},
                    {key: "reboot", title: "Restart", detail: "Restart the computer"},
                    {key: "shutdown", title: "Shut Down", detail: "Power off the computer"}
                ]
                delegate: Rectangle {
                    required property var modelData
                    width: parent.width
                    height: 62
                    radius: 11
                    color: root.availableActions[modelData.key] ? "#211D26" : "#17151B"
                    border.color: root.themeTokens["border.default"] || "#302C36"
                    opacity: root.availableActions[modelData.key] ? 1 : 0.55
                    focus: true
                    activeFocusOnTab: true
                    Accessible.role: Accessible.Button
                    Accessible.name: modelData.title + ". " + (root.availableActions[modelData.key] ? modelData.detail : "Unavailable")
                    Keys.onReturnPressed: if (root.availableActions[modelData.key] && !actionRunner.running) root.requestAction(modelData.key)
                    Keys.onEnterPressed: if (root.availableActions[modelData.key] && !actionRunner.running) root.requestAction(modelData.key)
                    Keys.onSpacePressed: if (root.availableActions[modelData.key] && !actionRunner.running) root.requestAction(modelData.key)

                    Column {
                        anchors.left: parent.left
                        anchors.leftMargin: 13
                        anchors.verticalCenter: parent.verticalCenter
                        spacing: 4
                        Text {
                            text: modelData.title
                            color: root.themeTokens["text.primary"] || "#F4F4F5"
                            font.pixelSize: 11
                            font.bold: true
                        }
                        Text {
                            text: root.availableActions[modelData.key] ? modelData.detail : "Unavailable on this session"
                            color: root.themeTokens["text.secondary"] || "#A1A1AA"
                            font.pixelSize: 8
                        }
                    }
                    Text {
                        anchors.right: parent.right
                        anchors.rightMargin: 14
                        anchors.verticalCenter: parent.verticalCenter
                        text: root.availableActions[modelData.key] ? "›" : "—"
                        color: root.themeTokens["accent.primary"] || "#AC8FAB"
                        font.pixelSize: 18
                    }
                    MouseArea {
                        anchors.fill: parent
                        enabled: !!root.availableActions[modelData.key] && !actionRunner.running
                        onClicked: root.requestAction(modelData.key)
                    }
                }
            }

            Text {
                width: parent.width
                text: root.statusText
                color: root.themeTokens["text.muted"] || "#77727D"
                font.pixelSize: 9
                wrapMode: Text.WordWrap
            }
        }

        Rectangle {
            anchors.fill: parent
            visible: root.confirmationVisible
            color: "#B809090B"
            radius: 20
            MouseArea { anchors.fill: parent }

            Rectangle {
                anchors.centerIn: parent
                width: parent.width - 36
                height: 190
                radius: 16
                color: root.themeTokens["surface.elevated"] || "#202027"
                border.color: root.themeTokens["border.focus"] || "#AC8FAB"

                Column {
                    anchors.fill: parent
                    anchors.margins: 18
                    spacing: 12
                    Text {
                        text: "Confirm " + root.pendingAction
                        color: root.themeTokens["text.primary"] || "#F4F4F5"
                        font.pixelSize: 16
                        font.bold: true
                    }
                    Text {
                        width: parent.width
                        text: "This action can close applications or interrupt unsaved work. Continue only when you are ready."
                        color: root.themeTokens["text.secondary"] || "#A1A1AA"
                        font.pixelSize: 10
                        wrapMode: Text.WordWrap
                    }
                    Row {
                        width: parent.width
                        spacing: 8
                        Rectangle {
                            width: (parent.width - 8) / 2
                            height: 36
                            radius: 9
                            color: "#302C36"
                            focus: true
                            activeFocusOnTab: true
                            Accessible.role: Accessible.Button
                            Accessible.name: "Cancel power action"
                            Keys.onReturnPressed: root.confirmationVisible = false
                            Keys.onEnterPressed: root.confirmationVisible = false
                            Keys.onSpacePressed: root.confirmationVisible = false
                            Text { anchors.centerIn: parent; text: "Cancel"; color: "#E8E4EA"; font.pixelSize: 10; font.bold: true }
                            MouseArea { anchors.fill: parent; onClicked: root.confirmationVisible = false }
                        }
                        Rectangle {
                            width: (parent.width - 8) / 2
                            height: 36
                            radius: 9
                            color: root.themeTokens["accent.primary"] || "#AC8FAB"
                            focus: true
                            activeFocusOnTab: true
                            Accessible.role: Accessible.Button
                            Accessible.name: "Confirm power action"
                            Keys.onReturnPressed: root.confirmAction()
                            Keys.onEnterPressed: root.confirmAction()
                            Keys.onSpacePressed: root.confirmAction()
                            Text { anchors.centerIn: parent; text: "Confirm"; color: "#17141A"; font.pixelSize: 10; font.bold: true }
                            MouseArea { anchors.fill: parent; onClicked: root.confirmAction() }
                        }
                    }
                }
            }
        }
    }
}
