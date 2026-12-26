import Quickshell
import Quickshell.Wayland
import Quickshell.Hyprland
import Quickshell.Services.Mpris
import QtQuick

PanelWindow {
    id: root

    property var themeTokens: ({})
    property var widgetVisibility: ({clock: true, workspace: true, media: true})

    visible: false
    property var targetScreen: Quickshell.screens.find(output => Hyprland.focusedMonitor && output.name === Hyprland.focusedMonitor.name) || (Quickshell.screens.length > 0 ? Quickshell.screens[0] : null)
    screen: targetScreen
    color: "transparent"
    focusable: true
    exclusiveZone: 0
    implicitWidth: 370
    implicitHeight: 470

    anchors {
        top: true
        right: true
    }

    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.keyboardFocus: WlrKeyboardFocus.OnDemand

    property string clockText: Qt.formatDateTime(new Date(), "hh:mm")
    property string dateText: Qt.formatDateTime(new Date(), "dddd, d MMMM")
    readonly property var activePlayer: {
        const players = Mpris.players.values
        for (let i = 0; i < players.length; i++)
            if (players[i].isPlaying) return players[i]
        return players.length ? players[0] : null
    }

    IpcHandler {
        target: "yujruuWidgets"
        function toggle() { root.visible = !root.visible }
        function open() { root.visible = true }
        function close() { root.visible = false }
    }

    Timer {
        interval: 1000
        repeat: true
        running: root.visible
        onTriggered: {
            root.clockText = Qt.formatDateTime(new Date(), "hh:mm")
            root.dateText = Qt.formatDateTime(new Date(), "dddd, d MMMM")
        }
    }

    Rectangle {
        anchors.fill: parent
        radius: 20
        color: root.themeTokens["background.sidebar"] || "#101014"
        border.color: "#453B4A"

        Column {
            anchors.fill: parent
            anchors.margins: 17
            spacing: 12

            Row {
                width: parent.width
                Text { text: "DESKTOP WIDGETS"; color: root.themeTokens["accent.primary"] || "#AC8FAB"; font.pixelSize: 9; font.bold: true; font.letterSpacing: 1.5 }
                Item { width: Math.max(0, parent.width - 180); height: 1 }
                Text {
                    text: "×"
                    color: root.themeTokens["text.secondary"] || "#A1A1AA"
                    font.pixelSize: 18
                    MouseArea { anchors.fill: parent; anchors.margins: -8; onClicked: root.visible = false }
                }
            }

            Rectangle {
                width: parent.width
                height: root.widgetVisibility.clock === false ? 0 : 120
                visible: root.widgetVisibility.clock !== false
                radius: 15
                color: "#1C1921"
                border.color: "#3A3240"
                Column {
                    anchors.centerIn: parent
                    spacing: 5
                    Text {
                        anchors.horizontalCenter: parent.horizontalCenter
                        text: root.clockText
                        color: root.themeTokens["text.primary"] || "#F4F4F5"
                        font.pixelSize: 43
                        font.weight: Font.Light
                    }
                    Text {
                        anchors.horizontalCenter: parent.horizontalCenter
                        text: root.dateText
                        color: root.themeTokens["text.secondary"] || "#A1A1AA"
                        font.pixelSize: 10
                    }
                }
            }

            Rectangle {
                width: parent.width
                height: root.widgetVisibility.workspace === false ? 0 : 90
                visible: root.widgetVisibility.workspace !== false
                radius: 14
                color: "#1A181F"
                border.color: root.themeTokens["border.default"] || "#302C36"
                Column {
                    anchors.fill: parent
                    anchors.margins: 13
                    spacing: 7
                    Text { text: "WORKSPACE"; color: root.themeTokens["accent.primary"] || "#AC8FAB"; font.pixelSize: 8; font.bold: true; font.letterSpacing: 1.3 }
                    Text {
                        text: Hyprland.focusedWorkspace ? Hyprland.focusedWorkspace.name : "No active workspace"
                        color: root.themeTokens["text.primary"] || "#F4F4F5"
                        font.pixelSize: 16
                        font.bold: true
                    }
                    Text {
                        text: Hyprland.focusedMonitor ? Hyprland.focusedMonitor.name : "No active display"
                        color: root.themeTokens["text.secondary"] || "#A1A1AA"
                        font.pixelSize: 9
                    }
                }
            }

            Rectangle {
                width: parent.width
                height: root.widgetVisibility.media === false ? 0 : 110
                visible: root.widgetVisibility.media !== false
                radius: 14
                color: "#1A181F"
                border.color: root.themeTokens["border.default"] || "#302C36"
                Row {
                    anchors.fill: parent
                    anchors.margins: 12
                    spacing: 10
                    Rectangle {
                        width: 70; height: 70; radius: 12; color: root.themeTokens["accent.subtle"] || "#29232D"; clip: true
                        Image {
                            anchors.fill: parent
                            source: root.activePlayer ? root.activePlayer.trackArtUrl : ""
                            fillMode: Image.PreserveAspectCrop
                            asynchronous: true
                        }
                        Text {
                            anchors.centerIn: parent
                            text: "♫"
                            color: root.themeTokens["accent.primary"] || "#AC8FAB"
                            font.pixelSize: 25
                            visible: !root.activePlayer || !root.activePlayer.trackArtUrl
                        }
                    }
                    Column {
                        width: parent.width - 86
                        anchors.verticalCenter: parent.verticalCenter
                        spacing: 5
                        Text { text: "NOW PLAYING"; color: root.themeTokens["accent.primary"] || "#AC8FAB"; font.pixelSize: 8; font.bold: true; font.letterSpacing: 1.2 }
                        Text {
                            width: parent.width
                            text: root.activePlayer ? (root.activePlayer.trackTitle || root.activePlayer.identity) : "Nothing playing"
                            color: root.themeTokens["text.primary"] || "#F4F4F5"
                            font.pixelSize: 11
                            font.bold: true
                            elide: Text.ElideRight
                        }
                        Text {
                            width: parent.width
                            text: root.activePlayer ? (root.activePlayer.trackArtist || "Unknown artist") : "Your media will appear here"
                            color: root.themeTokens["text.secondary"] || "#A1A1AA"
                            font.pixelSize: 9
                            elide: Text.ElideRight
                        }
                    }
                }
            }
        }
    }
}
