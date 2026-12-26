import Quickshell
import Quickshell.Io
import Quickshell.Wayland
import Quickshell.Hyprland
import QtQuick
import QtQuick.Controls

PanelWindow {
    id: root

    property var themeTokens: ({})

    property var notificationService
    property var targetScreen: Quickshell.screens.find(output => Hyprland.focusedMonitor && output.name === Hyprland.focusedMonitor.name) || (Quickshell.screens.length > 0 ? Quickshell.screens[0] : null)
    screen: targetScreen
    property string integrationPath: decodeURIComponent(Qt.resolvedUrl("../../core/integrations/desktop.py").toString().replace("file://", ""))
    property var systemState: ({ integrations: {} })
    property string statusText: "Loading quick settings…"
    property var actionQueue: []

    signal openLauncherRequested()
    signal openWallpaperRequested()
    signal openSettingsRequested()
    signal openWorkspaceRequested()
    signal openWidgetsRequested()
    signal openSmartLayoutsRequested()
    signal openNotificationsRequested()

    visible: false
    color: "transparent"
    focusable: true
    exclusiveZone: 0
    implicitWidth: 390
    implicitHeight: 790
    anchors { top: true; right: true }
    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.keyboardFocus: WlrKeyboardFocus.OnDemand

    function accessibleLabel(item) {
        if (!item) return "Quick settings action"
        if (typeof item.text === "string" && /[A-Za-z]/.test(item.text)) return item.text.trim()
        const children = item.children || []
        for (let i = 0; i < children.length; i++) {
            const label = root.accessibleLabel(children[i])
            if (label !== "Quick settings action") return label
        }
        return "Quick settings action"
    }

    function refresh() {
        if (!statusReader.running)
            statusReader.running = true
    }

    function runAction(args) {
        if (actionProcess.running) {
            if (root.actionQueue.length >= 20) {
                root.statusText = "Too many changes are queued; wait for the current actions to finish."
                return
            }
            root.actionQueue = root.actionQueue.concat([args])
            root.statusText = "Change queued…"
            return
        }
        actionProcess.command = ["python3", integrationPath].concat(args)
        actionProcess.running = true
        statusText = "Applying…"
    }

    function request(signalName) {
        visible = false
        if (signalName === "launcher") openLauncherRequested()
        else if (signalName === "wallpaper") openWallpaperRequested()
        else if (signalName === "settings") openSettingsRequested()
        else if (signalName === "workspace") openWorkspaceRequested()
        else if (signalName === "widgets") openWidgetsRequested()
        else if (signalName === "layouts") openSmartLayoutsRequested()
        else if (signalName === "notifications") openNotificationsRequested()
    }

    Shortcut { sequence: "Escape"; context: Qt.ApplicationShortcut; enabled: root.visible; onActivated: root.visible = false }

    IpcHandler {
        target: "yujruuQuickSettings"
        function toggle() { root.visible = !root.visible; if (root.visible) root.refresh() }
        function open() { root.visible = true; root.refresh() }
        function close() { root.visible = false }
    }

    Process {
        id: statusReader
        command: ["python3", root.integrationPath, "snapshot"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    root.systemState = JSON.parse(text)
                    root.statusText = "System status refreshed"
                } catch (error) {
                    root.statusText = "Could not read system status"
                }
            }
        }
    }

    Process {
        id: actionProcess
        stdout: StdioCollector { }
        stderr: StdioCollector { id: actionErrors }
        onExited: (exitCode) => {
            root.statusText = exitCode === 0 ? "Change applied" : (actionErrors.text.trim() || "Action failed")
            if (root.actionQueue.length > 0) {
                const next = root.actionQueue[0]
                root.actionQueue = root.actionQueue.slice(1)
                Qt.callLater(() => root.runAction(next))
            } else {
                root.refresh()
            }
        }
    }

    Component.onCompleted: refresh()

    Rectangle {
        anchors.fill: parent
        radius: 20
        color: root.themeTokens["background.sidebar"] || "#101014"
        border.color: "#453B4A"

        Flickable {
            anchors.fill: parent
            anchors.margins: 18
            clip: true
            contentWidth: width
            contentHeight: quickSettingsColumn.implicitHeight
            boundsBehavior: Flickable.StopAtBounds
            Column {
                id: quickSettingsColumn
                width: parent.width
                spacing: 12
            Row {
                width: parent.width
                height: 40
                Column {
                    spacing: 3
                    Text { text: "YUJRUU CONTROL"; color: root.themeTokens["accent.primary"] || "#AC8FAB"; font.pixelSize: 9; font.bold: true; font.letterSpacing: 1.6 }
                    Text { text: "Quick settings"; color: root.themeTokens["text.primary"] || "#F4F4F5"; font.pixelSize: 20; font.bold: true }
                }
                Item { width: Math.max(0, parent.width - 210); height: 1 }
                Text {
                    text: "×"; color: root.themeTokens["text.secondary"] || "#A1A1AA"; font.pixelSize: 18
                    MouseArea {
                    anchors.fill: parent
                    focus: true
                    activeFocusOnTab: true
                    Accessible.role: Accessible.Button
                    Accessible.name: root.accessibleLabel(parent)
                    Keys.onReturnPressed: if (enabled) clicked(null)
                    Keys.onEnterPressed: if (enabled) clicked(null)
                    Keys.onSpacePressed: if (enabled) clicked(null); anchors.margins: -8; onClicked: root.visible = false }
                }
            }

            Row {
                width: parent.width
                spacing: 8
                Rectangle {
                    width: (parent.width - 8) / 2
                    height: 70
                    radius: 12
                    color: root.systemState.integrations && root.systemState.integrations.network && root.systemState.integrations.network.wifiEnabled ? "#29232D" : "#1B1A20"
                    border.color: "#44384A"
                    Column {
                        anchors.centerIn: parent
                        spacing: 4
                        Text { anchors.horizontalCenter: parent.horizontalCenter; text: "◉"; color: root.themeTokens["accent.primary"] || "#AC8FAB"; font.pixelSize: 17 }
                        Text { anchors.horizontalCenter: parent.horizontalCenter; text: root.systemState.integrations && root.systemState.integrations.network && root.systemState.integrations.network.wifiEnabled ? "Wi-Fi On" : "Wi-Fi Off"; color: root.themeTokens["text.primary"] || "#F4F4F5"; font.pixelSize: 10; font.bold: true }
                    }
                    MouseArea {
                    anchors.fill: parent
                    focus: true
                    activeFocusOnTab: true
                    Accessible.role: Accessible.Button
                    Accessible.name: root.accessibleLabel(parent)
                    Keys.onReturnPressed: if (enabled) clicked(null)
                    Keys.onEnterPressed: if (enabled) clicked(null)
                    Keys.onSpacePressed: if (enabled) clicked(null)
                        enabled: root.systemState.integrations && root.systemState.integrations.network && root.systemState.integrations.network.available
                        onClicked: root.runAction(["wifi", root.systemState.integrations.network.wifiEnabled ? "off" : "on"])
                    }
                }
                Rectangle {
                    width: (parent.width - 8) / 2
                    height: 70
                    radius: 12
                    color: root.systemState.integrations && root.systemState.integrations.bluetooth && root.systemState.integrations.bluetooth.powered ? "#29232D" : "#1B1A20"
                    border.color: "#44384A"
                    Column {
                        anchors.centerIn: parent
                        spacing: 4
                        Text { anchors.horizontalCenter: parent.horizontalCenter; text: "ᛒ"; color: root.themeTokens["accent.primary"] || "#AC8FAB"; font.pixelSize: 17 }
                        Text { anchors.horizontalCenter: parent.horizontalCenter; text: root.systemState.integrations && root.systemState.integrations.bluetooth && root.systemState.integrations.bluetooth.powered ? "Bluetooth On" : "Bluetooth Off"; color: root.themeTokens["text.primary"] || "#F4F4F5"; font.pixelSize: 10; font.bold: true }
                    }
                    MouseArea {
                    anchors.fill: parent
                    focus: true
                    activeFocusOnTab: true
                    Accessible.role: Accessible.Button
                    Accessible.name: root.accessibleLabel(parent)
                    Keys.onReturnPressed: if (enabled) clicked(null)
                    Keys.onEnterPressed: if (enabled) clicked(null)
                    Keys.onSpacePressed: if (enabled) clicked(null)
                        enabled: root.systemState.integrations && root.systemState.integrations.bluetooth && root.systemState.integrations.bluetooth.available
                        onClicked: root.runAction(["bluetooth", root.systemState.integrations.bluetooth.powered ? "off" : "on"])
                    }
                }
            }

            Rectangle {
                width: parent.width
                height: 112
                radius: 12
                color: root.themeTokens["surface.card"] || "#1B1A20"
                border.color: root.themeTokens["border.default"] || "#302C36"
                Column {
                    anchors.fill: parent
                    anchors.margins: 12
                    spacing: 5
                    Row {
                        width: parent.width
                        Text { text: "AUDIO OUTPUT"; color: root.themeTokens["accent.primary"] || "#AC8FAB"; font.pixelSize: 8; font.bold: true; font.letterSpacing: 1.3 }
                        Item { width: Math.max(0, parent.width - 140); height: 1 }
                        Text {
                            text: root.systemState.integrations && root.systemState.integrations.audio && root.systemState.integrations.audio.output ? Math.round(root.systemState.integrations.audio.output.volume * 100) + "%" : "—"
                            color: root.themeTokens["text.secondary"] || "#A1A1AA"; font.pixelSize: 9
                        }
                    }
                    Slider {
                        width: parent.width
                        from: 0; to: 1.5
                        value: root.systemState.integrations && root.systemState.integrations.audio && root.systemState.integrations.audio.output ? root.systemState.integrations.audio.output.volume : 0
                        enabled: root.systemState.integrations && root.systemState.integrations.audio && root.systemState.integrations.audio.output && root.systemState.integrations.audio.output.available !== false
                        onPressedChanged: if (!pressed && enabled) root.runAction(["audio-volume", "output", String(value)])
                    }
                    Row {
                        width: parent.width
                        spacing: 6
                        ComboBox {
                            width: parent.width - 62
                            height: 26
                            font.pixelSize: 8
                            model: root.systemState.integrations && root.systemState.integrations.audioDevices
                                ? (root.systemState.integrations.audioDevices.sinks || []) : []
                            textRole: "name"
                            enabled: root.systemState.integrations && root.systemState.integrations.audioDevices
                                && root.systemState.integrations.audioDevices.available
                                && (root.systemState.integrations.audioDevices.sinks || []).length > 0
                            currentIndex: {
                                const devices = root.systemState.integrations && root.systemState.integrations.audioDevices
                                    ? root.systemState.integrations.audioDevices.sinks : []
                                for (let i = 0; i < devices.length; i++) if (devices[i].default) return i
                                return -1
                            }
                            onActivated: index => {
                                const device = model[index]
                                if (device) root.runAction(["audio-device-set", "output", String(device.id)])
                            }
                        }
                        Text {
                            anchors.verticalCenter: parent.verticalCenter
                            text: root.systemState.integrations && root.systemState.integrations.audio && root.systemState.integrations.audio.output && root.systemState.integrations.audio.output.muted ? "MUTED" : "ACTIVE"
                            color: root.themeTokens["accent.primary"] || "#AC8FAB"; font.pixelSize: 8; font.bold: true
                        }
                    }
                }
            }

            Rectangle {
                width: parent.width
                height: 96
                radius: 12
                color: root.themeTokens["surface.card"] || "#1B1A20"
                border.color: root.themeTokens["border.default"] || "#302C36"
                Column {
                    anchors.fill: parent
                    anchors.margins: 11
                    spacing: 5
                    Row {
                        width: parent.width
                        Text { text: "MICROPHONE INPUT"; color: root.themeTokens["accent.primary"] || "#AC8FAB"; font.pixelSize: 8; font.bold: true; font.letterSpacing: 1.1 }
                        Item { width: Math.max(0, parent.width - 190); height: 1 }
                        Text {
                            text: root.systemState.integrations && root.systemState.integrations.audio && root.systemState.integrations.audio.input
                                ? Math.round(root.systemState.integrations.audio.input.volume * 100) + "%"
                                : "Unavailable"
                            color: root.themeTokens["text.secondary"] || "#A1A1AA"; font.pixelSize: 8
                        }
                    }
                    Slider {
                        width: parent.width
                        from: 0; to: 1.5
                        value: root.systemState.integrations && root.systemState.integrations.audio && root.systemState.integrations.audio.input ? root.systemState.integrations.audio.input.volume : 0
                        enabled: root.systemState.integrations && root.systemState.integrations.audio && root.systemState.integrations.audio.input && root.systemState.integrations.audio.input.available !== false
                        onPressedChanged: if (!pressed && enabled) root.runAction(["audio-volume", "input", String(value)])
                    }
                    Row {
                        width: parent.width
                        spacing: 6
                        ComboBox {
                            width: parent.width - 112
                            height: 26
                            font.pixelSize: 8
                            model: root.systemState.integrations && root.systemState.integrations.audioDevices
                                ? (root.systemState.integrations.audioDevices.sources || []) : []
                            textRole: "name"
                            enabled: root.systemState.integrations && root.systemState.integrations.audioDevices
                                && root.systemState.integrations.audioDevices.available
                                && (root.systemState.integrations.audioDevices.sources || []).length > 0
                            currentIndex: {
                                const devices = root.systemState.integrations && root.systemState.integrations.audioDevices
                                    ? root.systemState.integrations.audioDevices.sources : []
                                for (let i = 0; i < devices.length; i++) if (devices[i].default) return i
                                return -1
                            }
                            onActivated: index => {
                                const device = model[index]
                                if (device) root.runAction(["audio-device-set", "input", String(device.id)])
                            }
                        }
                        Text {
                            anchors.verticalCenter: parent.verticalCenter
                            text: "MUTE"
                            color: root.themeTokens["accent.primary"] || "#AC8FAB"; font.pixelSize: 8; font.bold: true
                        }
                    }
                }
                MouseArea {
                    anchors.right: parent.right
                    anchors.bottom: parent.bottom
                    width: 108
                    height: 26
                    enabled: root.systemState.integrations && root.systemState.integrations.audio && root.systemState.integrations.audio.input && root.systemState.integrations.audio.input.available !== false
                    onClicked: root.runAction(["audio-mute", "input", root.systemState.integrations.audio.input.muted ? "off" : "on"])
                }
            }

            Rectangle {
                width: parent.width
                height: 92
                radius: 12
                color: root.themeTokens["surface.card"] || "#1B1A20"
                border.color: root.themeTokens["border.default"] || "#302C36"
                Column {
                    anchors.fill: parent
                    anchors.margins: 11
                    spacing: 4
                    Row {
                        width: parent.width
                        Text { text: "DISPLAY BRIGHTNESS"; color: root.themeTokens["accent.primary"] || "#AC8FAB"; font.pixelSize: 8; font.bold: true; font.letterSpacing: 1.1 }
                        Item { width: Math.max(0, parent.width - 160); height: 1 }
                        Text {
                            text: root.systemState.integrations && root.systemState.integrations.brightness && root.systemState.integrations.brightness.available
                                ? root.systemState.integrations.brightness.percent + "%"
                                : "Unavailable"
                            color: root.themeTokens["text.secondary"] || "#A1A1AA"; font.pixelSize: 8
                        }
                    }
                    Slider {
                        width: parent.width
                        from: 0; to: 100; stepSize: 1
                        value: root.systemState.integrations && root.systemState.integrations.brightness && root.systemState.integrations.brightness.available ? root.systemState.integrations.brightness.percent : 50
                        enabled: root.systemState.integrations && root.systemState.integrations.brightness && root.systemState.integrations.brightness.available
                        onPressedChanged: if (!pressed && enabled) root.runAction(["brightness-set", String(Math.round(value))])
                    }
                    Text {
                        width: parent.width
                        text: root.systemState.integrations && root.systemState.integrations.brightness
                            ? (root.systemState.integrations.brightness.reason || "Night Light unavailable: no supported color-temperature adapter is configured.")
                            : "Brightness and Night Light capabilities are being checked."
                        color: root.themeTokens["text.muted"] || "#77727D"; font.pixelSize: 7; elide: Text.ElideRight
                    }
                }
            }

            Rectangle {
                width: parent.width
                height: 104
                radius: 12
                color: root.themeTokens["surface.card"] || "#1B1A20"
                border.color: root.themeTokens["border.default"] || "#302C36"
                Column {
                    anchors.fill: parent
                    anchors.margins: 11
                    spacing: 6
                    Row {
                        width: parent.width
                        Text { text: "POWER PROFILE"; color: root.themeTokens["accent.primary"] || "#AC8FAB"; font.pixelSize: 8; font.bold: true; font.letterSpacing: 1.2 }
                        Item { width: Math.max(0, parent.width - 150); height: 1 }
                        Text {
                            text: root.systemState.integrations && root.systemState.integrations.powerProfiles
                                ? (root.systemState.integrations.powerProfiles.current || "Unavailable")
                                : "Checking…"
                            color: root.themeTokens["text.secondary"] || "#A1A1AA"
                            font.pixelSize: 8
                        }
                    }
                    Row {
                        width: parent.width
                        spacing: 8
                        Repeater {
                            model: ["power-saver", "balanced", "performance"]
                            delegate: Rectangle {
                                required property string modelData
                                width: (parent.width - 16) / 3
                                height: 34
                                radius: 8
                                property bool supported: !!(root.systemState.integrations
                                    && root.systemState.integrations.powerProfiles
                                    && root.systemState.integrations.powerProfiles.available)
                                property bool selected: supported
                                    && root.systemState.integrations.powerProfiles.current === modelData
                                color: selected ? (root.themeTokens["accent.subtle"] || "#302839") : "#211D26"
                                border.color: selected ? (root.themeTokens["accent.primary"] || "#AC8FAB") : (root.themeTokens["border.default"] || "#302C36")
                                opacity: supported ? 1 : 0.5
                                Text {
                                    anchors.centerIn: parent
                                    text: modelData === "power-saver" ? "Saver" : (modelData === "balanced" ? "Balanced" : "Performance")
                                    color: root.themeTokens["text.primary"] || "#F4F4F5"
                                    font.pixelSize: 8
                                    font.bold: parent.selected
                                }
                                MouseArea {
                    anchors.fill: parent
                    focus: true
                    activeFocusOnTab: true
                    Accessible.role: Accessible.Button
                    Accessible.name: root.accessibleLabel(parent)
                    Keys.onReturnPressed: if (enabled) clicked(null)
                    Keys.onEnterPressed: if (enabled) clicked(null)
                    Keys.onSpacePressed: if (enabled) clicked(null)
                                    enabled: parent.supported && !actionProcess.running && !parent.selected
                                    onClicked: root.runAction(["power-profile-set", modelData])
                                }
                            }
                        }
                    }
                    Text {
                        width: parent.width
                        visible: !(root.systemState.integrations && root.systemState.integrations.powerProfiles && root.systemState.integrations.powerProfiles.available)
                        text: root.systemState.integrations && root.systemState.integrations.powerProfiles
                            ? (root.systemState.integrations.powerProfiles.reason || "Power profile control is unavailable")
                            : "Checking power profile support…"
                        color: root.themeTokens["text.muted"] || "#77727D"
                        font.pixelSize: 7
                        elide: Text.ElideRight
                    }
                }
            }

            Row {
                width: parent.width
                spacing: 8
                Repeater {
                    model: [
                        {title:"Launcher", key:"launcher"},
                        {title:"Wallpaper", key:"wallpaper"},
                        {title:"Settings", key:"settings"}
                    ]
                    delegate: Rectangle {
                        required property var modelData
                        width: (parent.width - 16) / 3
                        height: 54
                        radius: 10
                        color: "#211D26"
                        Text { anchors.centerIn: parent; text: modelData.title; color: "#E6E1E8"; font.pixelSize: 9; font.bold: true }
                        MouseArea {
                    anchors.fill: parent
                    focus: true
                    activeFocusOnTab: true
                    Accessible.role: Accessible.Button
                    Accessible.name: root.accessibleLabel(parent)
                    Keys.onReturnPressed: if (enabled) clicked(null)
                    Keys.onEnterPressed: if (enabled) clicked(null)
                    Keys.onSpacePressed: if (enabled) clicked(null); onClicked: root.request(modelData.key) }
                    }
                }
            }

            Row {
                width: parent.width
                spacing: 8
                Repeater {
                    model: [
                        {title:"Workspaces", key:"workspace"},
                        {title:"Widgets", key:"widgets"},
                        {title:"Layouts", key:"layouts"}
                    ]
                    delegate: Rectangle {
                        required property var modelData
                        width: (parent.width - 16) / 3
                        height: 54
                        radius: 10
                        color: "#211D26"
                        Text { anchors.centerIn: parent; text: modelData.title; color: "#E6E1E8"; font.pixelSize: 9; font.bold: true }
                        MouseArea {
                    anchors.fill: parent
                    focus: true
                    activeFocusOnTab: true
                    Accessible.role: Accessible.Button
                    Accessible.name: root.accessibleLabel(parent)
                    Keys.onReturnPressed: if (enabled) clicked(null)
                    Keys.onEnterPressed: if (enabled) clicked(null)
                    Keys.onSpacePressed: if (enabled) clicked(null); onClicked: root.request(modelData.key) }
                    }
                }
            }

            Rectangle {
                width: parent.width
                height: 48
                radius: 10
                color: root.notificationService && root.notificationService.dnd ? "#4B3549" : "#211D26"
                Row {
                    anchors.fill: parent
                    anchors.leftMargin: 12
                    anchors.rightMargin: 12
                    Text {
                        anchors.verticalCenter: parent.verticalCenter
                        text: root.notificationService && root.notificationService.dnd ? "Do Not Disturb is on" : "Do Not Disturb is off"
                        color: root.themeTokens["text.primary"] || "#F4F4F5"
                        font.pixelSize: 10
                        font.bold: true
                    }
                    Item { width: Math.max(0, parent.width - 185); height: 1 }
                    Text {
                        anchors.verticalCenter: parent.verticalCenter
                        text: "TOGGLE"
                        color: root.themeTokens["accent.primary"] || "#AC8FAB"
                        font.pixelSize: 8
                        font.bold: true
                    }
                }
                MouseArea {
                    anchors.fill: parent
                    focus: true
                    activeFocusOnTab: true
                    Accessible.role: Accessible.Button
                    Accessible.name: root.accessibleLabel(parent)
                    Keys.onReturnPressed: if (enabled) clicked(null)
                    Keys.onEnterPressed: if (enabled) clicked(null)
                    Keys.onSpacePressed: if (enabled) clicked(null); enabled: !!root.notificationService; onClicked: root.notificationService.toggleDnd() }
            }

            Rectangle {
                width: parent.width
                height: 42
                radius: 10
                color: root.themeTokens["accent.subtle"] || "#29232D"
                Text { anchors.centerIn: parent; text: "OPEN NOTIFICATION CENTER"; color: "#DDD5E0"; font.pixelSize: 9; font.bold: true }
                MouseArea {
                    anchors.fill: parent
                    focus: true
                    activeFocusOnTab: true
                    Accessible.role: Accessible.Button
                    Accessible.name: root.accessibleLabel(parent)
                    Keys.onReturnPressed: if (enabled) clicked(null)
                    Keys.onEnterPressed: if (enabled) clicked(null)
                    Keys.onSpacePressed: if (enabled) clicked(null); onClicked: root.request("notifications") }
            }

            Item { width: 1; height: 1 }
            Text { text: root.statusText; color: root.themeTokens["text.muted"] || "#77727D"; font.pixelSize: 8 }
            }
        }
    }
}
