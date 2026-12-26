import Quickshell
import Quickshell.Wayland
import Quickshell.Hyprland
import QtQuick

PanelWindow {
    id: root

    property var themeTokens: ({})
    property var windowService: null

    visible: false
    property var targetScreen: Quickshell.screens.find(output => Hyprland.focusedMonitor && output.name === Hyprland.focusedMonitor.name) || (Quickshell.screens.length > 0 ? Quickshell.screens[0] : null)
    screen: targetScreen
    color: "transparent"
    focusable: true
    exclusiveZone: 0
    anchors {
        top: true
        bottom: true
        left: true
        right: true
    }
    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.keyboardFocus: WlrKeyboardFocus.OnDemand

    function open() {
        Hyprland.refreshMonitors()
        Hyprland.refreshWorkspaces()
        Hyprland.refreshToplevels()
        visible = true
    }

    IpcHandler {
        target: "yujruuWorkspaceOverview"
        function toggle() { root.visible ? root.visible = false : root.open() }
        function open() { root.open() }
        function close() { root.visible = false }
    }

    Shortcut {
        sequence: "Escape"
        context: Qt.ApplicationShortcut
        onActivated: root.visible = false
    }

    Shortcut {
        sequence: "Ctrl+Left"
        context: Qt.ApplicationShortcut
        enabled: root.visible
        onActivated: Hyprland.dispatch("workspace -1")
    }

    Shortcut {
        sequence: "Ctrl+Right"
        context: Qt.ApplicationShortcut
        enabled: root.visible
        onActivated: Hyprland.dispatch("workspace +1")
    }

    Rectangle {
        anchors.fill: parent
        color: "#B809090B"
        MouseArea { anchors.fill: parent; onClicked: root.visible = false }
    }

    Rectangle {
        anchors.centerIn: parent
        width: Math.min(parent.width - 50, 1180)
        height: Math.min(parent.height - 50, 760)
        radius: 25
        color: root.themeTokens["background.sidebar"] || "#101014"
        border.color: "#453B4A"
        clip: true

        Column {
            anchors.fill: parent
            anchors.margins: 28
            spacing: 18

            Row {
                width: parent.width
                height: 48
                Column {
                    spacing: 3
                    Text { text: "WORKSPACE OVERVIEW"; color: root.themeTokens["accent.primary"] || "#AC8FAB"; font.pixelSize: 9; font.bold: true; font.letterSpacing: 1.8 }
                    Text { text: "Your desktop, at a glance"; color: root.themeTokens["text.primary"] || "#F4F4F5"; font.pixelSize: 23; font.bold: true }
                }
                Item { width: Math.max(0, parent.width - 390); height: 1 }
                Text {
                    text: Hyprland.monitors.values.length + " displays  ·  " + Hyprland.workspaces.values.length + " workspaces  ·  " + (root.windowService ? root.windowService.windows.length : 0) + " windows"
                    color: root.themeTokens["text.secondary"] || "#A1A1AA"
                    font.pixelSize: 10
                    anchors.verticalCenter: parent.verticalCenter
                }
                Rectangle {
                    width: 36; height: 36; radius: 10; color: "#211D26"
                    Text { anchors.centerIn: parent; text: "×"; color: "#DDD5E0"; font.pixelSize: 18 }
                    focus: true
                    activeFocusOnTab: true
                    Accessible.role: Accessible.Button
                    Accessible.name: "Close workspace overview"
                    Keys.onReturnPressed: root.visible = false
                    Keys.onEnterPressed: root.visible = false
                    Keys.onSpacePressed: root.visible = false
                    MouseArea { anchors.fill: parent; onClicked: root.visible = false }
                }
            }

            Flickable {
                width: parent.width
                height: parent.height - 75
                contentWidth: width
                contentHeight: monitorColumn.implicitHeight
                clip: true
                boundsBehavior: Flickable.StopAtBounds

                Column {
                    id: monitorColumn
                    width: parent.width
                    spacing: 16

                    Text {
                        visible: Hyprland.monitors.values.length === 0
                        width: monitorColumn.width
                        text: "No displays detected by Hyprland. Check the compositor connection and reopen this overview."
                        color: root.themeTokens["text.secondary"] || "#A1A1AA"
                        font.pixelSize: 10
                        wrapMode: Text.WordWrap
                    }

                    Repeater {
                        model: Hyprland.monitors
                        delegate: Rectangle {
                            required property var modelData
                            id: monitorCard
                            property string monitorName: modelData.name
                            width: monitorColumn.width
                            height: monitorContent.implicitHeight + 32
                            radius: 16
                            color: "#17151B"
                            border.color: modelData.focused ? "#806A83" : "#302C36"

                            Column {
                                id: monitorContent
                                anchors.fill: parent
                                anchors.margins: 16
                                spacing: 12

                                Row {
                                    width: parent.width
                                    Text {
                                        text: monitorCard.modelData.name
                                        color: root.themeTokens["text.primary"] || "#F4F4F5"
                                        font.pixelSize: 13
                                        font.bold: true
                                    }
                                    Item { width: Math.max(0, parent.width - 370); height: 1 }
                                    Text {
                                        text: monitorCard.modelData.width + " × " + monitorCard.modelData.height + "  ·  Scale " + monitorCard.modelData.scale
                                        color: root.themeTokens["text.secondary"] || "#A1A1AA"
                                        font.pixelSize: 9
                                    }
                                    Text {
                                        text: monitorCard.modelData.focused ? "FOCUSED" : ""
                                        color: root.themeTokens["accent.primary"] || "#AC8FAB"
                                        font.pixelSize: 8
                                        font.bold: true
                                    }
                                }

                                Flow {
                                    width: parent.width
                                    spacing: 10

                                    Repeater {
                                        model: Hyprland.workspaces.values.filter(workspace => workspace.monitor && workspace.monitor.name === monitorCard.monitorName)
                                        delegate: Rectangle {
                                            required property var modelData
                                            id: workspaceCard
                                            width: 250
                                            height: Math.max(150, 70 + modelData.toplevels.values.length * 32)
                                            radius: 12
                                            color: modelData.focused ? "#29232D" : "#201D24"
                                            border.color: modelData.focused ? "#806A83" : "#37313D"

                                            Column {
                                                anchors.fill: parent
                                                anchors.margins: 11
                                                spacing: 7

                                                Row {
                                                    width: parent.width
                                                    Text {
                                                        text: "Workspace " + modelData.name
                                                        color: root.themeTokens["text.primary"] || "#F4F4F5"
                                                        font.pixelSize: 10
                                                        font.bold: true
                                                    }
                                                    Item { width: Math.max(0, parent.width - 135); height: 1 }
                                                    Text {
                                                        text: modelData.toplevels.values.length + " windows"
                                                        color: root.themeTokens["text.secondary"] || "#A1A1AA"
                                                        font.pixelSize: 8
                                                    }
                                                }

                                                Column {
                                                    width: parent.width
                                                    spacing: 4
                                                    Repeater {
                                                        model: workspaceCard.modelData.toplevels
                                                        delegate: Rectangle {
                                                            required property var modelData
                                                            width: parent.width
                                                            height: 28
                                                            radius: 7
                                                            color: "#2A2730"
                                                            Row {
                                                                anchors.fill: parent
                                                                anchors.leftMargin: 8
                                                                anchors.rightMargin: 8
                                                                spacing: 7
                                                                Text {
                                                                    anchors.verticalCenter: parent.verticalCenter
                                                                    text: "▣"
                                                                    color: root.themeTokens["accent.primary"] || "#AC8FAB"
                                                                    font.pixelSize: 11
                                                                }
                                                                Text {
                                                                    width: parent.width - 22
                                                                    anchors.verticalCenter: parent.verticalCenter
                                                                    text: modelData.title || "Untitled window"
                                                                    color: "#D9D4DD"
                                                                    font.pixelSize: 8
                                                                    elide: Text.ElideRight
                                                                }
                                                            }
                                                            MouseArea {
                                                                anchors.fill: parent
                                                                onClicked: {
                                                                    Hyprland.dispatch("focuswindow address:" + modelData.address)
                                                                    root.visible = false
                                                                }
                                                            }
                                                        }
                                                    }
                                                    Text {
                                                        visible: workspaceCard.modelData.toplevels.values.length === 0
                                                        text: "Empty workspace"
                                                        color: root.themeTokens["text.muted"] || "#77727D"
                                                        font.pixelSize: 9
                                                    }
                                                }
                                            }

                                            MouseArea {
                                                anchors.fill: parent
                                                z: -1
                                                onClicked: {
                                                    modelData.activate()
                                                    root.visible = false
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
