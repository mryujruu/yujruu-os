import Quickshell
import Quickshell.Io
import Quickshell.Wayland
import Quickshell.Hyprland
import QtQuick

PanelWindow {
    id: root
    property var themeTokens: ({})
    property string backendPath: decodeURIComponent(Qt.resolvedUrl("../../core/integrations/desktop_layouts.py").toString().replace("file://", ""))
    property var layouts: []
    property string activeLayout: "default"
    property string selectedLayout: "default"
    property var widgetState: ({clock: true, workspace: true, media: true})
    property string statusText: "Loading desktop layouts…"
    signal layoutApplied(var widgets)
    signal reducedMotionChanged(bool enabled)
    property bool reducedMotion: false
    property bool refreshPending: false
    visible: false
    color: "transparent"
    focusable: true
    exclusiveZone: 0
    implicitWidth: 380
    implicitHeight: 590
    anchors { top: true; right: true }
    property var targetScreen: Quickshell.screens.find(output => Hyprland.focusedMonitor && output.name === Hyprland.focusedMonitor.name) || (Quickshell.screens.length > 0 ? Quickshell.screens[0] : null)
    screen: targetScreen
    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.keyboardFocus: WlrKeyboardFocus.OnDemand

    function refresh() {
        if (reader.running) { root.refreshPending = true; return }
        root.refreshPending = false
        reader.running = true
    }
    function apply(name) {
        if (writer.running) return
        writer.command = ["python3", backendPath, "apply", name]
        writer.running = true
        statusText = "Applying layout…"
    }
    function saveCustom() {
        const title = saveTitle.text.trim()
        const name = title.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "")
        if (!name || writer.running) { statusText = "Enter a valid layout name"; return }
        writer.command = ["python3", backendPath, "save", name, title]
        writer.running = true
        statusText = "Saving custom layout…"
    }
    function toggleWidget(name) {
        if (writer.running) return
        const enabled = root.widgetState[name] !== true
        writer.command = ["python3", backendPath, "widget", name, enabled ? "on" : "off"]
        writer.running = true
        statusText = "Updating " + name + " widget…"
    }
    function setReducedMotion(enabled) {
        if (writer.running) return
        writer.command = ["python3", backendPath, "motion", enabled ? "on" : "off"]
        writer.running = true
        statusText = "Updating motion preference…"
    }
    function moveSelection(delta) {
        if (!root.layouts.length) return
        const current = root.layouts.findIndex(entry => entry.name === root.selectedLayout)
        const next = Math.max(0, Math.min(root.layouts.length - 1, current + delta))
        root.selectedLayout = root.layouts[next].name
    }
    function deleteSelected() {
        const item = layouts.find(entry => entry.name === selectedLayout)
        if (!item || !item.custom || writer.running) return
        writer.command = ["python3", backendPath, "delete", selectedLayout]
        writer.running = true
        statusText = "Deleting custom layout…"
    }

    IpcHandler {
        target: "yujruuDesktopLayouts"
        function toggle() { root.visible = !root.visible; if (root.visible) root.refresh() }
        function open() { root.visible = true; root.refresh() }
        function close() { root.visible = false }
    }
    Shortcut { sequence: "Escape"; context: Qt.ApplicationShortcut; onActivated: root.visible = false }

    Shortcut { sequence: "Ctrl+Return"; context: Qt.ApplicationShortcut; enabled: root.visible; onActivated: root.apply(root.selectedLayout) }
    Shortcut { sequence: "Ctrl+S"; context: Qt.ApplicationShortcut; enabled: root.visible; onActivated: root.saveCustom() }
    Shortcut { sequence: "Ctrl+Down"; context: Qt.ApplicationShortcut; enabled: root.visible; onActivated: root.moveSelection(1) }
    Shortcut { sequence: "Ctrl+Up"; context: Qt.ApplicationShortcut; enabled: root.visible; onActivated: root.moveSelection(-1) }

    Process {
        id: reader
        command: ["python3", root.backendPath, "snapshot"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    const data = JSON.parse(text)
                    root.layouts = data.layouts || []
                    root.activeLayout = data.active || "default"
                    root.widgetState = data.widgets || ({})
                    root.reducedMotion = data.reducedMotion === true
                    root.reducedMotionChanged(root.reducedMotion)
                    root.selectedLayout = root.activeLayout
                    root.layoutApplied(root.widgetState)
                    root.statusText = "Desktop preferences loaded"
                } catch (error) { root.statusText = "Could not read desktop preferences" }
            }
        }
        stderr: StdioCollector { id: readerErrors }
        onExited: (code) => {
            if (code !== 0) root.statusText = readerErrors.text.trim() || "Desktop preferences unavailable"
            if (root.refreshPending) Qt.callLater(() => root.refresh())
        }
    }
    Process {
        id: writer
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    const result = JSON.parse(text)
                    if (result.reducedMotion !== undefined) { root.reducedMotion = result.reducedMotion; root.reducedMotionChanged(root.reducedMotion) }
                    if (result.widgets) {
                        root.widgetState = result.widgets
                        root.activeLayout = result.active || root.activeLayout
                        root.layoutApplied(root.widgetState)
                    }
                    root.statusText = result.saved ? "Saved " + result.title : (result.deleted ? "Deleted custom layout" : "Applied " + root.activeLayout)
                    root.refresh()
                } catch (error) { root.statusText = "Could not process layout result" }
            }
        }
        stderr: StdioCollector { id: writerErrors }
        onExited: (code) => { if (code !== 0) root.statusText = writerErrors.text.trim() || "Layout operation failed" }
    }
    Component.onCompleted: refresh()

    Rectangle {
        anchors.fill: parent
        radius: 20
        color: root.themeTokens["background.sidebar"] || "#101014"
        border.color: root.themeTokens["border.default"] || "#453B4A"
        Column {
            anchors.fill: parent
            anchors.margins: 18
            spacing: 11
            Row {
                width: parent.width
                height: 42
                Column {
                    Text { text: "DESKTOP EXPERIENCE"; color: root.themeTokens["accent.primary"] || "#AC8FAB"; font.pixelSize: 8; font.bold: true; font.letterSpacing: 1.5 }
                    Text { text: "Layout presets"; color: root.themeTokens["text.primary"] || "#F4F4F5"; font.pixelSize: 20; font.bold: true }
                }
                Item { width: Math.max(0, parent.width - 190); height: 1 }
                Text { text: "×"; color: root.themeTokens["text.secondary"] || "#A1A1AA"; font.pixelSize: 18; MouseArea { anchors.fill: parent; anchors.margins: -8; onClicked: root.visible = false } }
            }
            Text { text: "Preview a preset, then apply it. Custom layouts are stored in your user configuration."; width: parent.width; wrapMode: Text.WordWrap; color: root.themeTokens["text.secondary"] || "#A1A1AA"; font.pixelSize: 9 }
            Flickable {
                width: parent.width
                height: 300
                clip: true
                contentHeight: layoutList.implicitHeight
                Column {
                    id: layoutList
                    width: parent.width
                    spacing: 8
                    Repeater {
                        model: root.layouts
                        delegate: Rectangle {
                            required property var modelData
                            width: layoutList.width
                            height: 64
                            radius: 11
                            color: root.selectedLayout === modelData.name ? (root.themeTokens["accent.subtle"] || "#29232D") : (root.themeTokens["surface.card"] || "#1B1A20")
                            border.color: root.selectedLayout === modelData.name ? (root.themeTokens["border.focus"] || "#AC8FAB") : (root.themeTokens["border.default"] || "#302C36")
                            Column {
                                anchors.left: parent.left; anchors.leftMargin: 12; anchors.verticalCenter: parent.verticalCenter; spacing: 4
                                Text { text: modelData.title; color: root.themeTokens["text.primary"] || "#F4F4F5"; font.pixelSize: 11; font.bold: true }
                                Text { text: modelData.description; color: root.themeTokens["text.secondary"] || "#A1A1AA"; font.pixelSize: 8 }
                            }
                            Text { anchors.right: parent.right; anchors.rightMargin: 12; anchors.verticalCenter: parent.verticalCenter; text: modelData.custom ? "CUSTOM" : "PRESET"; color: root.themeTokens["accent.primary"] || "#AC8FAB"; font.pixelSize: 7; font.bold: true }
                            MouseArea { anchors.fill: parent; onClicked: root.selectedLayout = modelData.name }
                        }
                    }
                }
            }
            Text {
                width: parent.width
                text: {
                    const item = root.layouts.find(entry => entry.name === root.selectedLayout)
                    if (!item) return "Choose a layout"
                    const w = item.widgets
                    return "Preview: " + (w.clock ? "Clock  " : "") + (w.workspace ? "Workspace  " : "") + (w.media ? "Media" : "")
                }
                color: root.themeTokens["text.secondary"] || "#A1A1AA"
                font.pixelSize: 9
            }
            Rectangle {
                width: parent.width
                height: 36
                radius: 9
                color: root.themeTokens["surface.card"] || "#1B1A20"
                border.color: root.themeTokens["border.default"] || "#302C36"
                Row {
                    anchors.fill: parent; anchors.leftMargin: 10; anchors.rightMargin: 10
                    Text { anchors.verticalCenter: parent.verticalCenter; text: "Reduced motion"; color: root.themeTokens["text.primary"] || "#F4F4F5"; font.pixelSize: 9 }
                    Item { width: Math.max(0, parent.width - 170); height: 1 }
                    Text { anchors.verticalCenter: parent.verticalCenter; text: root.reducedMotion ? "ON" : "OFF"; color: root.themeTokens["accent.primary"] || "#AC8FAB"; font.pixelSize: 8; font.bold: true }
                }
                MouseArea { anchors.fill: parent; enabled: !writer.running; onClicked: root.setReducedMotion(!root.reducedMotion) }
            }
            Row {
                width: parent.width
                spacing: 6
                Repeater {
                    model: ["clock", "workspace", "media"]
                    delegate: Rectangle {
                        required property string modelData
                        width: (parent.width - 12) / 3
                        height: 34
                        radius: 8
                        color: root.widgetState[modelData] ? (root.themeTokens["accent.subtle"] || "#29232D") : (root.themeTokens["surface.card"] || "#1B1A20")
                        border.color: root.themeTokens["border.default"] || "#302C36"
                        Text { anchors.centerIn: parent; text: (parent.modelData === "clock" ? "Clock" : (parent.modelData === "workspace" ? "Workspace" : "Media")) + (root.widgetState[parent.modelData] ? " · ON" : " · OFF"); color: root.themeTokens["text.primary"] || "#F4F4F5"; font.pixelSize: 8 }
                        MouseArea { anchors.fill: parent; enabled: !writer.running; onClicked: root.toggleWidget(modelData) }
                    }
                }
            }
            Row {
                width: parent.width; spacing: 8
                Rectangle {
                    width: (parent.width - 8) / 2; height: 36; radius: 9
                    color: root.themeTokens["accent.primary"] || "#AC8FAB"
                    Text { anchors.centerIn: parent; text: "Apply selected"; color: "#17141A"; font.pixelSize: 9; font.bold: true }
                    MouseArea { anchors.fill: parent; enabled: !writer.running && root.layouts.some(entry => entry.name === root.selectedLayout); onClicked: root.apply(root.selectedLayout) }
                }
                Rectangle {
                    width: (parent.width - 8) / 2; height: 36; radius: 9; color: "#29232D"
                    Text { anchors.centerIn: parent; text: "Delete custom"; color: "#E8E4EA"; font.pixelSize: 9 }
                    MouseArea { anchors.fill: parent; enabled: !writer.running && !!(root.layouts.find(entry => entry.name === root.selectedLayout) || {}).custom; onClicked: root.deleteSelected() }
                }
            }
            Row {
                width: parent.width; spacing: 8
                Rectangle {
                    width: parent.width - 92; height: 34; radius: 8
                    color: root.themeTokens["surface.card"] || "#1B1A20"
                    border.color: root.themeTokens["border.default"] || "#302C36"
                    TextInput {
                        id: saveTitle
                        anchors.fill: parent; anchors.leftMargin: 10; anchors.rightMargin: 8
                        verticalAlignment: TextInput.AlignVCenter
                        color: root.themeTokens["text.primary"] || "#F4F4F5"
                        font.pixelSize: 9; clip: true; maximumLength: 60; selectByMouse: true
                        Text { anchors.fill: parent; verticalAlignment: Text.AlignVCenter; text: "Save current as…"; color: "#77727D"; visible: !saveTitle.text.length }
                    }
                }
                Rectangle {
                    width: 84; height: 34; radius: 8; color: "#29232D"
                    Text { anchors.centerIn: parent; text: "Save"; color: "#E8E4EA"; font.pixelSize: 9; font.bold: true }
                    MouseArea { anchors.fill: parent; enabled: !writer.running; onClicked: root.saveCustom() }
                }
            }
            Text { width: parent.width; text: root.statusText; color: root.themeTokens["text.muted"] || "#77727D"; font.pixelSize: 8; wrapMode: Text.WordWrap }
        }
    }
}
