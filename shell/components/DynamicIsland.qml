import QtQuick
import Quickshell.Services.Mpris

Item {
    id: root

    property bool expanded: false
    property bool reducedMotion: false
    property var themeTokens: ({})
    property color accentColor: root.themeTokens["accent.primary"] || "#ac8fab"
    property color surfaceColor: root.themeTokens["surface.card"] || "#17171d"
    property color textColor: root.themeTokens["text.primary"] || "#f3eff5"
    property color mutedColor: root.themeTokens["text.secondary"] || "#aaa3b0"
    property var notificationService: null
    property bool notificationVisible: false
    property string notificationAppName: ""
    property string notificationSummary: ""
    signal openQuickSettingsRequested()

    onExpandedChanged: {
        if (expanded)
            collapseTimer.restart()
        else
            collapseTimer.stop()
    }

    readonly property var activePlayer: {
        const players = Mpris.players.values;
        for (let i = 0; i < players.length; ++i) {
            if (players[i].isPlaying)
                return players[i];
        }
        return players.length > 0 ? players[0] : null;
    }

    width: expanded ? 430 : 208
    height: expanded ? 142 : 58
    implicitWidth: width
    implicitHeight: height

    Behavior on width {
        NumberAnimation { duration: root.reducedMotion ? 0 : 260; easing.type: Easing.OutCubic }
    }
    Behavior on height {
        NumberAnimation { duration: 260; easing.type: Easing.OutCubic }
    }

    Timer {
        interval: 1000
        repeat: true
        running: root.activePlayer !== null && root.activePlayer.isPlaying
        onTriggered: {
            if (root.activePlayer)
                root.activePlayer.positionChanged();
        }
    }

    Timer {
        id: notificationTimer
        interval: 4800
        repeat: false
        onTriggered: root.notificationVisible = false
    }

    Timer {
        id: collapseTimer
        interval: 12000
        repeat: false
        onTriggered: root.expanded = false
    }

    Connections {
        target: root.notificationService
        enabled: root.notificationService !== null
        function onNotificationReceived(entry) {
            root.notificationAppName = entry.appName || "Notification"
            root.notificationSummary = entry.summary || "New notification"
            root.notificationVisible = true
            notificationTimer.restart()
        }
    }

    Rectangle {
        id: island
        anchors.fill: parent
        radius: expanded ? 27 : 29
        color: root.surfaceColor
        border.width: 1
        border.color: root.themeTokens["border.default"] || "#3b3540"

        Behavior on radius {
            NumberAnimation { duration: root.reducedMotion ? 0 : 220; easing.type: Easing.OutCubic }
        }

        MouseArea {
            anchors.fill: parent
            onClicked: root.expanded = !root.expanded
        }

        Rectangle {
            anchors.top: parent.top
            anchors.horizontalCenter: parent.horizontalCenter
            width: 54
            height: 3
            radius: 2
            color: root.accentColor
            opacity: 0.9
            visible: root.expanded
        }

        Item {
            anchors.fill: parent
            anchors.margins: 10
            z: 1

            Row {
                id: compactRow
                anchors.fill: parent
                spacing: 10
                visible: !root.expanded && !root.notificationVisible

                Rectangle {
                    width: 38
                    height: 38
                    radius: 12
                    color: root.themeTokens["surface.elevated"] || "#29242f"
                    anchors.verticalCenter: parent.verticalCenter
                    clip: true

                    Image {
                        anchors.fill: parent
                        source: root.activePlayer ? root.activePlayer.trackArtUrl : ""
                        fillMode: Image.PreserveAspectCrop
                        asynchronous: true
                        visible: status === Image.Ready
                    }

                    Text {
                        anchors.centerIn: parent
                        text: "♫"
                        color: root.accentColor
                        font.pixelSize: 20
                        visible: !root.activePlayer || !parent.children[0].visible
                    }
                }

                Column {
                    width: 112
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: 2

                    Text {
                        width: parent.width
                        text: root.activePlayer
                              ? (root.activePlayer.trackTitle || root.activePlayer.identity || "Unknown track")
                              : "Yujruu OS"
                        color: root.textColor
                        font.pixelSize: 11
                        font.weight: Font.DemiBold
                        elide: Text.ElideRight
                    }
                    Text {
                        width: parent.width
                        text: root.activePlayer
                              ? (root.activePlayer.trackArtist || root.activePlayer.identity || "Media ready")
                              : "Media ready"
                        color: root.mutedColor
                        font.pixelSize: 9
                        elide: Text.ElideRight
                    }
                }

                Text {
                    anchors.verticalCenter: parent.verticalCenter
                    text: root.activePlayer && root.activePlayer.isPlaying ? "Ⅱ" : "▶"
                    color: root.accentColor
                    font.pixelSize: 17
                    width: 18
                    horizontalAlignment: Text.AlignHCenter
                }
            }

            Row {
                anchors.fill: parent
                spacing: 9
                visible: !root.expanded && root.notificationVisible

                Rectangle {
                    width: 30
                    height: 30
                    radius: 10
                    anchors.verticalCenter: parent.verticalCenter
                    color: root.themeTokens["surface.elevated"] || "#29242f"
                    Text {
                        anchors.centerIn: parent
                        text: "•"
                        color: root.accentColor
                        font.pixelSize: 19
                    }
                }

                Column {
                    width: parent.width - 48
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: 2
                    Text {
                        width: parent.width
                        text: root.notificationAppName
                        color: root.accentColor
                        font.pixelSize: 8
                        font.bold: true
                        textFormat: Text.PlainText
                        elide: Text.ElideRight
                    }
                    Text {
                        width: parent.width
                        text: root.notificationSummary
                        color: root.textColor
                        font.pixelSize: 10
                        font.weight: Font.DemiBold
                        textFormat: Text.PlainText
                        elide: Text.ElideRight
                    }
                }
            }

            Column {
                anchors.fill: parent
                spacing: 9
                visible: root.expanded

                Row {
                    width: parent.width
                    height: 70
                    spacing: 12

                    Rectangle {
                        width: 66
                        height: 66
                        radius: 15
                        color: "#29242f"
                        clip: true

                        Image {
                            anchors.fill: parent
                            source: root.activePlayer ? root.activePlayer.trackArtUrl : ""
                            fillMode: Image.PreserveAspectCrop
                            asynchronous: true
                            visible: status === Image.Ready
                        }
                        Text {
                            anchors.centerIn: parent
                            text: "♫"
                            color: root.accentColor
                            font.pixelSize: 28
                        }
                    }

                    Column {
                        width: parent.width - 78
                        anchors.verticalCenter: parent.verticalCenter
                        spacing: 5

                        Text {
                            width: parent.width
                            text: root.activePlayer
                                  ? (root.activePlayer.trackTitle || "Unknown track")
                                  : "Nothing playing"
                            color: root.textColor
                            font.pixelSize: 14
                            font.weight: Font.DemiBold
                            elide: Text.ElideRight
                        }
                        Text {
                            width: parent.width
                            text: root.activePlayer
                                  ? (root.activePlayer.trackArtist || root.activePlayer.identity || "Unknown artist")
                                  : "Start music in any MPRIS player"
                            color: root.mutedColor
                            font.pixelSize: 11
                            elide: Text.ElideRight
                        }
                        Text {
                            width: parent.width
                            text: root.activePlayer ? root.activePlayer.identity : "Yujruu OS"
                            color: root.accentColor
                            font.pixelSize: 9
                            elide: Text.ElideRight
                        }
                    }
                }

                Row {
                    width: parent.width
                    height: 34
                    spacing: 18
                    anchors.horizontalCenter: parent.horizontalCenter

                    Item { width: 1; height: 1 }

                    Repeater {
                        model: ["⏮", root.activePlayer && root.activePlayer.isPlaying ? "Ⅱ" : "▶", "⏭"]
                        delegate: Rectangle {
                            required property string modelData
                            width: 34
                            height: 32
                            radius: 11
                            color: modelData === "Ⅱ" || modelData === "▶" ? "#302839" : "#24232a"
                            Text {
                                anchors.centerIn: parent
                                text: parent.modelData
                                color: root.textColor
                                font.pixelSize: 16
                            }
                            MouseArea {
                                anchors.fill: parent
                                enabled: root.activePlayer !== null
                                cursorShape: Qt.PointingHandCursor
                                onClicked: {
                                    if (!root.activePlayer)
                                        return;
                                    if (index === 0 && root.activePlayer.canGoPrevious)
                                        root.activePlayer.previous();
                                    else if (index === 1 && root.activePlayer.canTogglePlaying)
                                        root.activePlayer.togglePlaying();
                                    else if (index === 2 && root.activePlayer.canGoNext)
                                        root.activePlayer.next();
                                }
                            }
                        }
                    }

                    Rectangle {
                        width: 34
                        height: 32
                        radius: 11
                        color: "#302839"
                        Text { anchors.centerIn: parent; text: "⚙"; color: root.accentColor; font.pixelSize: 14 }
                        MouseArea {
                            anchors.fill: parent
                            cursorShape: Qt.PointingHandCursor
                            onClicked: root.openQuickSettingsRequested()
                        }
                    }

                    Item { width: 1; height: 1 }
                }
            }
        }

    }
}
