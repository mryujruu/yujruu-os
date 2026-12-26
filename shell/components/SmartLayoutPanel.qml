import Quickshell
import Quickshell.Io
import Quickshell.Wayland
import Quickshell.Hyprland
import QtQuick

PanelWindow {
    id: root

    property var themeTokens: ({})

    visible: false
    property var targetScreen: Quickshell.screens.find(output => Hyprland.focusedMonitor && output.name === Hyprland.focusedMonitor.name) || (Quickshell.screens.length > 0 ? Quickshell.screens[0] : null)
    screen: targetScreen
    color: "transparent"
    focusable: true
    exclusiveZone: 0
    implicitWidth: 350
    implicitHeight: Math.min(380, targetScreen ? Math.max(260, targetScreen.height - 24) : 380)
    anchors { top: true; right: true }
    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.keyboardFocus: WlrKeyboardFocus.OnDemand

    property string integrationPath: decodeURIComponent(Qt.resolvedUrl("../../core/integrations/desktop.py").toString().replace("file://", ""))
    property string currentLayout: "unknown"
    property string previousLayout: ""
    property string statusText: "Checking Hyprland layout…"

    function refresh() {
        if (!layoutReader.running)
            layoutReader.running = true
    }

    function applyLayout(name) {
        if (layoutWriter.running) return
        layoutWriter.command = ["python3", integrationPath, "layout-set", name]
        layoutWriter.running = true
        statusText = "Applying " + name + " layout…"
    }

    Shortcut { sequence: "Ctrl+1"; context: Qt.ApplicationShortcut; enabled: root.visible; onActivated: root.applyLayout("dwindle") }
    Shortcut { sequence: "Ctrl+2"; context: Qt.ApplicationShortcut; enabled: root.visible; onActivated: root.applyLayout("master") }
    Shortcut { sequence: "Ctrl+R"; context: Qt.ApplicationShortcut; enabled: root.visible && root.previousLayout.length > 0; onActivated: root.applyLayout(root.previousLayout) }

    IpcHandler {
        target: "yujruuSmartLayouts"
        function toggle() { root.visible = !root.visible; if (root.visible) root.refresh() }
        function open() { root.visible = true; root.refresh() }
        function close() { root.visible = false }
    }

    Process {
        id: layoutReader
        command: ["python3", root.integrationPath, "layout-get"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    root.currentLayout = JSON.parse(text).current
                    root.statusText = "Current layout: " + root.currentLayout
                } catch (error) {
                    root.statusText = "Current layout is unsupported or unavailable"
                }
            }
        }
        stderr: StdioCollector { id: layoutReadErrors }
        onExited: (exitCode) => {
            if (exitCode !== 0 && layoutReadErrors.text.trim().length)
                root.statusText = layoutReadErrors.text.trim()
        }
    }

    Process {
        id: layoutWriter
        stderr: StdioCollector { id: layoutWriteErrors }
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    const result = JSON.parse(text)
                    root.previousLayout = result.previous
                    root.currentLayout = result.current
                    root.statusText = "Applied " + result.current + " · Previous: " + result.previous
                } catch (error) {
                    root.statusText = "Layout change failed"
                }
            }
        }
        onExited: (exitCode) => {
            if (exitCode !== 0)
                root.statusText = layoutWriteErrors.text.trim() || "Hyprland rejected the layout change"
            else
                root.refresh()
        }
    }

    Component.onCompleted: refresh()

    Rectangle {
        anchors.fill: parent
        radius: 18
        color: root.themeTokens["background.sidebar"] || "#101014"
        border.color: "#453B4A"
        Column {
            anchors.fill: parent
            anchors.margins: 18
            spacing: 13
            Row {
                width: parent.width
                Text { text: "SMART LAYOUTS"; color: root.themeTokens["accent.primary"] || "#AC8FAB"; font.pixelSize: 9; font.bold: true; font.letterSpacing: 1.5 }
                Item { width: Math.max(0, parent.width - 170); height: 1 }
                Text {
                    text: "×"
                    color: root.themeTokens["text.secondary"] || "#A1A1AA"
                    font.pixelSize: 17
                    focus: true
                    activeFocusOnTab: true
                    Accessible.role: Accessible.Button
                    Accessible.name: "Close smart layouts"
                    Keys.onReturnPressed: root.visible = false
                    Keys.onEnterPressed: root.visible = false
                    Keys.onSpacePressed: root.visible = false
                    MouseArea { anchors.fill: parent; anchors.margins: -8; onClicked: root.visible = false }
                }
            }
            Text { text: "Choose a window arrangement"; color: root.themeTokens["text.primary"] || "#F4F4F5"; font.pixelSize: 17; font.bold: true }
            Text { text: root.statusText; color: root.themeTokens["text.secondary"] || "#A1A1AA"; font.pixelSize: 9; wrapMode: Text.WordWrap }
            Repeater {
                model: [
                    {name: "dwindle", title: "Dwindle", detail: "Tiled windows split into balanced regions."},
                    {name: "master", title: "Master", detail: "One main window with supporting windows."}
                ]
                delegate: Rectangle {
                    required property var modelData
                    width: parent.width
                    height: 62
                    radius: 11
                    color: root.currentLayout === modelData.name ? "#29232D" : "#1B1A20"
                    border.color: root.currentLayout === modelData.name ? "#806A83" : "#302C36"
                    focus: true
                    activeFocusOnTab: true
                    Accessible.role: Accessible.Button
                    Accessible.name: modelData.title + ". " + modelData.detail
                    Keys.onReturnPressed: root.applyLayout(modelData.name)
                    Keys.onEnterPressed: root.applyLayout(modelData.name)
                    Keys.onSpacePressed: root.applyLayout(modelData.name)
                    Column {
                        anchors.left: parent.left
                        anchors.leftMargin: 12
                        anchors.verticalCenter: parent.verticalCenter
                        spacing: 3
                        Text { text: modelData.title; color: root.themeTokens["text.primary"] || "#F4F4F5"; font.pixelSize: 11; font.bold: true }
                        Text { text: modelData.detail; color: root.themeTokens["text.secondary"] || "#A1A1AA"; font.pixelSize: 8 }
                    }
                    Text {
                        anchors.right: parent.right
                        anchors.rightMargin: 12
                        anchors.verticalCenter: parent.verticalCenter
                        text: root.currentLayout === modelData.name ? "ACTIVE" : "APPLY"
                        color: root.themeTokens["accent.primary"] || "#AC8FAB"
                        font.pixelSize: 8
                        font.bold: true
                    }
                    MouseArea { anchors.fill: parent; onClicked: root.applyLayout(modelData.name) }
                }
            }
            Rectangle {
                width: parent.width
                height: 36
                radius: 9
                color: "#24212A"
                opacity: root.previousLayout.length ? 1 : 0.4
                focus: true
                activeFocusOnTab: true
                Accessible.role: Accessible.Button
                Accessible.name: root.previousLayout.length ? "Restore previous layout " + root.previousLayout : "No previous layout saved"
                Keys.onReturnPressed: if (root.previousLayout.length) root.applyLayout(root.previousLayout)
                Keys.onEnterPressed: if (root.previousLayout.length) root.applyLayout(root.previousLayout)
                Keys.onSpacePressed: if (root.previousLayout.length) root.applyLayout(root.previousLayout)
                Text { anchors.centerIn: parent; text: root.previousLayout.length ? "RESTORE PREVIOUS · " + root.previousLayout : "No previous layout saved"; color: "#DDD5E0"; font.pixelSize: 8; font.bold: true }
                MouseArea { anchors.fill: parent; enabled: root.previousLayout.length > 0; onClicked: root.applyLayout(root.previousLayout) }
            }
            Text { text: "Changes apply to this Hyprland session only; your config files are not edited."; color: root.themeTokens["text.muted"] || "#77727D"; font.pixelSize: 8; wrapMode: Text.WordWrap }
        }
    }
}
