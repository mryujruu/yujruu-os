import Quickshell
import Quickshell.Wayland
import Quickshell.Widgets
import QtQuick

PanelWindow {
    id: root

    property var notificationService
    property var targetScreen: Quickshell.screens.length > 0 ? Quickshell.screens[0] : null

    screen: targetScreen
    visible: !!notificationService && notificationService.activeNotifications.length > 0
    color: "transparent"
    focusable: false
    exclusiveZone: 0
    implicitWidth: 370
    implicitHeight: popupColumn.implicitHeight + 24

    anchors {
        top: true
        right: true
    }

    WlrLayershell.layer: WlrLayer.Overlay

    Column {
        id: popupColumn
        anchors.fill: parent
        anchors.margins: 12
        spacing: 8

        Repeater {
            model: root.notificationService ? root.notificationService.activeNotifications : []

            delegate: Rectangle {
                required property var modelData
                width: popupColumn.width
                height: 104
                radius: 13
                color: "#17151D"
                border.width: 1
                border.color: "#514456"

                Timer {
                    interval: modelData.expireTimeout > 0
                        ? Math.max(1000, Math.min(15000, Math.round(modelData.expireTimeout * 1000)))
                        : 6500
                    repeat: false
                    running: modelData.expireTimeout !== 0
                    onTriggered: {
                        if (root.notificationService)
                            root.notificationService.dismiss(modelData.id)
                    }
                }

                Row {
                    anchors.fill: parent
                    anchors.margins: 12
                    spacing: 10

                    Rectangle {
                        width: 34
                        height: 34
                        radius: 10
                        color: "#302936"

                        IconImage {
                            anchors.centerIn: parent
                            width: 22
                            height: 22
                            source: modelData.appIcon || ""
                            visible: !!modelData.appIcon
                        }

                        Text {
                            anchors.centerIn: parent
                            text: "•"
                            color: "#AC8FAB"
                            font.pixelSize: 20
                            visible: !modelData.appIcon
                        }
                    }

                    Column {
                        width: parent.width - 86
                        spacing: 4

                        Text {
                            width: parent.width
                            text: modelData.appName || "Application"
                            color: "#AC8FAB"
                            font.pixelSize: 9
                            font.bold: true
                            textFormat: Text.PlainText
                            elide: Text.ElideRight
                        }

                        Text {
                            width: parent.width
                            text: modelData.summary || "Notification"
                            color: "#F4F4F5"
                            font.pixelSize: 11
                            font.bold: true
                            textFormat: Text.PlainText
                            elide: Text.ElideRight
                        }

                        Text {
                            width: parent.width
                            height: 42
                            text: modelData.body || ""
                            color: "#A1A1AA"
                            font.pixelSize: 9
                            textFormat: Text.PlainText
                            wrapMode: Text.WordWrap
                            maximumLineCount: 3
                            elide: Text.ElideRight
                        }
                    }

                    Rectangle {
                        width: 24
                        height: 24
                        radius: 7
                        color: "#29232D"
                        Text {
                            anchors.centerIn: parent
                            text: "×"
                            color: "#E8E4EA"
                            font.pixelSize: 14
                        }
                        MouseArea {
                            anchors.fill: parent
                            onClicked: {
                                if (root.notificationService)
                                    root.notificationService.dismiss(modelData.id)
                            }
                        }
                    }
                }
            }
        }
    }
}