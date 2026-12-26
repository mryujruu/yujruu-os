import Quickshell
import Quickshell.Io
import Quickshell.Wayland
import QtQuick
import Quickshell.Widgets

PanelWindow {
    id: root

    property var themeTokens: ({})

    property var notificationService
    property bool showPreferences: false
    property var targetScreen: Quickshell.screens.length > 0 ? Quickshell.screens[0] : null
    screen: targetScreen

    function toggleAppPreference(appKey, setting) {
        if (!root.notificationService)
            return
        const current = root.notificationService.appPreference(appKey)
        root.notificationService.setAppPreference(appKey, setting, !current[setting])
    }
    implicitWidth: 430
    implicitHeight: targetScreen ? targetScreen.height : 900
    visible: false
    color: "transparent"
    focusable: true
    exclusiveZone: 0

    anchors {
        top: true
        bottom: true
        right: true
    }

    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.keyboardFocus: WlrKeyboardFocus.OnDemand

    IpcHandler {
        target: "yujruuNotifications"
        function toggle() { root.visible = !root.visible }
        function open() { root.visible = true }
        function close() { root.visible = false }
    }

    Rectangle {
        anchors.fill: parent
        color: root.themeTokens["background.canvas"] || "#09090B"
        border.width: 1
        border.color: "#38313D"

        Column {
            anchors.fill: parent
            anchors.margins: 22
            spacing: 18

            Row {
                width: parent.width
                height: 42
                Column {
                    spacing: 3
                    Text { text: "NOTIFICATIONS"; color: root.themeTokens["accent.primary"] || "#AC8FAB"; font.pixelSize: 9; font.bold: true; font.letterSpacing: 1.8 }
                    Text { text: "Your activity"; color: root.themeTokens["text.primary"] || "#F4F4F5"; font.pixelSize: 22; font.bold: true }
                }
                Item { width: Math.max(0, parent.width - 330); height: 1 }
                Rectangle {
                    width: 90; height: 34; radius: 9
                    color: root.showPreferences ? "#4B3549" : "#211D26"
                    Text { anchors.centerIn: parent; text: root.showPreferences ? "HISTORY" : "APP SETTINGS"; color: "#DDD5E0"; font.pixelSize: 8; font.bold: true }
                    MouseArea { anchors.fill: parent; onClicked: root.showPreferences = !root.showPreferences }
                }
                Rectangle {
                    width: 34; height: 34; radius: 10; color: "#211D26"
                    Text { anchors.centerIn: parent; text: "×"; color: "#DDD5E0"; font.pixelSize: 18 }
                    MouseArea { anchors.fill: parent; onClicked: root.visible = false }
                }
            }

            Row {
                width: parent.width
                height: 40
                spacing: 8
                Rectangle {
                    width: 178; height: 36; radius: 9
                    color: root.notificationService && root.notificationService.dnd ? "#4B3549" : "#211D26"
                    Text {
                        anchors.centerIn: parent
                        text: root.notificationService && root.notificationService.dnd ? "Do Not Disturb · On" : "Do Not Disturb · Off"
                        color: root.themeTokens["text.primary"] || "#F4F4F5"
                        font.pixelSize: 10
                        font.bold: true
                    }
                    MouseArea {
                        anchors.fill: parent
                        enabled: !!root.notificationService
                        onClicked: root.notificationService.toggleDnd()
                    }
                }
                Rectangle {
                    width: 156; height: 36; radius: 9; color: "#211D26"
                    Text { anchors.centerIn: parent; text: "MARK ALL READ"; color: "#C8C0CC"; font.pixelSize: 9; font.bold: true }
                    MouseArea { anchors.fill: parent; enabled: !!root.notificationService; onClicked: root.notificationService.markAllRead() }
                }
            }

            Row {
                width: parent.width
                Text { text: root.showPreferences ? "APPLICATION PREFERENCES" : "HISTORY"; color: "#8D8492"; font.pixelSize: 9; font.bold: true; font.letterSpacing: 1.5 }
                Item { width: Math.max(0, parent.width - 180); height: 1 }
                Text {
                    text: root.notificationService ? root.notificationService.unreadCount + " unread" : " "
                    color: "#8D8492"
                    font.pixelSize: 9
                }
            }

            Text {
                width: parent.width
                visible: !!root.notificationService
                text: root.notificationService
                    ? root.notificationService.serverStatus
                        + (root.notificationService.serverOwner ? " · " + root.notificationService.serverOwner : "")
                        + " · " + root.notificationService.historyStatus
                    : ""
                color: root.notificationService && (root.notificationService.serverStatus.indexOf("Another notification service") === 0
                    || root.notificationService.serverStatus.indexOf("No process currently") === 0)
                    ? (root.themeTokens["status.warning"] || "#B8873B")
                    : (root.themeTokens["text.muted"] || "#77727D")
                font.pixelSize: 8
                wrapMode: Text.WordWrap
            }

            Flickable {
                width: parent.width
                height: Math.max(80, parent.height - 260)
                contentWidth: width
                contentHeight: root.showPreferences ? preferencesColumn.implicitHeight : historyColumn.implicitHeight
                clip: true
                boundsBehavior: Flickable.StopAtBounds

                Column {
                    id: preferencesColumn
                    width: parent.width
                    spacing: 9
                    visible: root.showPreferences

                    Text { text: "APPLICATION PREFERENCES"; color: root.themeTokens["accent.primary"] || "#AC8FAB"; font.pixelSize: 9; font.bold: true; font.letterSpacing: 1.4 }
                    Text {
                        width: parent.width
                        text: "Choose which applications may notify you, show desktop popups, and keep entries in local history. Existing history is not deleted when history storage is disabled."
                        color: root.themeTokens["text.secondary"] || "#A1A1AA"
                        font.pixelSize: 9
                        wrapMode: Text.WordWrap
                    }

                    Repeater {
                        model: root.notificationService ? root.notificationService.knownApps : []
                        delegate: Rectangle {
                            id: appPreferenceCard
                            required property var modelData
                            width: preferencesColumn.width
                            height: 112
                            radius: 12
                            color: "#211D26"
                            border.color: "#38313D"

                            Column {
                                anchors.fill: parent
                                anchors.margins: 10
                                spacing: 7
                                Text {
                                    width: parent.width
                                    text: modelData.name
                                    color: root.themeTokens["text.primary"] || "#F4F4F5"
                                    font.pixelSize: 11
                                    font.bold: true
                                    textFormat: Text.PlainText
                                    elide: Text.ElideRight
                                }
                                Row {
                                    width: parent.width
                                    spacing: 6
                                    Rectangle {
                                        width: (parent.width - 12) / 3
                                        height: 30
                                        radius: 7
                                        property bool active: root.notificationService
                                            ? root.notificationService.appPreference(modelData.key).enabled : false
                                        color: active ? "#4B3549" : "#29232D"
                                        Text { anchors.centerIn: parent; text: active ? "ALLOW ON" : "ALLOW OFF"; color: "#E8E4EA"; font.pixelSize: 7; font.bold: true }
                                        MouseArea { anchors.fill: parent; enabled: !!root.notificationService; onClicked: root.toggleAppPreference(modelData.key, "enabled") }
                                    }
                                    Rectangle {
                                        width: (parent.width - 12) / 3
                                        height: 30
                                        radius: 7
                                        property bool active: root.notificationService
                                            ? root.notificationService.appPreference(modelData.key).showPopups : false
                                        color: active ? "#4B3549" : "#29232D"
                                        Text { anchors.centerIn: parent; text: active ? "POPUPS ON" : "POPUPS OFF"; color: "#E8E4EA"; font.pixelSize: 7; font.bold: true }
                                        MouseArea { anchors.fill: parent; enabled: !!root.notificationService; onClicked: root.toggleAppPreference(modelData.key, "showPopups") }
                                    }
                                    Rectangle {
                                        width: (parent.width - 12) / 3
                                        height: 30
                                        radius: 7
                                        property bool active: root.notificationService
                                            ? root.notificationService.appPreference(modelData.key).saveHistory : false
                                        color: active ? "#4B3549" : "#29232D"
                                        Text { anchors.centerIn: parent; text: active ? "HISTORY ON" : "HISTORY OFF"; color: "#E8E4EA"; font.pixelSize: 7; font.bold: true }
                                        MouseArea { anchors.fill: parent; enabled: !!root.notificationService; onClicked: root.toggleAppPreference(modelData.key, "saveHistory") }
                                    }
                                }
                            }
                        }
                    }

                    Column {
                        width: parent.width
                        visible: !root.notificationService || root.notificationService.knownApps.length === 0
                        spacing: 7
                        Text { anchors.horizontalCenter: parent.horizontalCenter; text: "No application history yet"; color: root.themeTokens["text.primary"] || "#F4F4F5"; font.pixelSize: 13; font.bold: true }
                        Text { anchors.horizontalCenter: parent.horizontalCenter; text: "Preferences appear after an application sends its first notification."; color: root.themeTokens["text.secondary"] || "#A1A1AA"; font.pixelSize: 9; wrapMode: Text.WordWrap }
                    }
                }

                Column {
                    id: historyColumn
                    width: parent.width
                    spacing: 9
                    visible: !root.showPreferences

                    Repeater {
                        model: root.notificationService ? root.notificationService.history : []
                        delegate: Rectangle {
                            required property var modelData
                            width: historyColumn.width
                            height: 100
                            radius: 13
                            color: modelData.read ? "#17151B" : "#211D26"
                            border.color: modelData.read ? "#302C36" : "#68566D"

                            Row {
                                anchors.fill: parent
                                anchors.margins: 12
                                spacing: 10
                                Rectangle {
                                    width: 34; height: 34; radius: 10
                                    color: "#302936"
                                    IconImage {
                                        anchors.centerIn: parent
                                        width: 22; height: 22
                                        source: modelData.appIcon
                                        visible: !!modelData.appIcon
                                    }
                                    Text {
                                        anchors.centerIn: parent
                                        text: "•"
                                        color: root.themeTokens["accent.primary"] || "#AC8FAB"
                                        font.pixelSize: 20
                                        visible: !modelData.appIcon
                                    }
                                }
                                Column {
                                    width: parent.width - 60
                                    spacing: 4
                                    Row {
                                        width: parent.width
                                        Text {
                                            width: parent.width - 80
                                            text: modelData.appName
                                            color: root.themeTokens["accent.primary"] || "#AC8FAB"
                                            font.pixelSize: 9
                                            font.bold: true
                                            textFormat: Text.PlainText
                                            elide: Text.ElideRight
                                        }
                                        Text {
                                            text: Qt.formatDateTime(new Date(modelData.timestamp), "hh:mm")
                                            color: root.themeTokens["text.muted"] || "#77727D"
                                            font.pixelSize: 8
                                        }
                                    }
                                    Text {
                                        width: parent.width
                                        text: modelData.summary
                                        color: root.themeTokens["text.primary"] || "#F4F4F5"
                                        font.pixelSize: 11
                                        font.bold: true
                                        textFormat: Text.PlainText
                                        elide: Text.ElideRight
                                    }
                                    Text {
                                        width: parent.width
                                        height: 32
                                        text: modelData.body
                                        color: root.themeTokens["text.secondary"] || "#A1A1AA"
                                        font.pixelSize: 9
                                        textFormat: Text.PlainText
                                        wrapMode: Text.WordWrap
                                        elide: Text.ElideRight
                                    }
                                }
                            }

                            MouseArea {
                                anchors.fill: parent
                                acceptedButtons: Qt.RightButton
                                onClicked: root.notificationService.removeHistory(modelData.recordId)
                            }
                        }
                    }

                    Column {
                        width: parent.width
                        visible: !root.notificationService || root.notificationService.history.length === 0
                        spacing: 7
                        Text { anchors.horizontalCenter: parent.horizontalCenter; text: "All quiet here"; color: root.themeTokens["text.primary"] || "#F4F4F5"; font.pixelSize: 15; font.bold: true }
                        Text { anchors.horizontalCenter: parent.horizontalCenter; text: "New notifications will appear in this history."; color: root.themeTokens["text.secondary"] || "#A1A1AA"; font.pixelSize: 10 }
                    }
                }
            }

            Row {
                width: parent.width
                height: 34
                visible: !root.showPreferences
                Text {
                    text: root.notificationService ? root.notificationService.history.length + " / 100 stored" : ""
                    color: root.themeTokens["text.muted"] || "#77727D"
                    font.pixelSize: 9
                    anchors.verticalCenter: parent.verticalCenter
                }
                Item { width: Math.max(0, parent.width - 150); height: 1 }
                Rectangle {
                    width: 128; height: 32; radius: 8; color: root.themeTokens["accent.subtle"] || "#29232D"
                    Text { anchors.centerIn: parent; text: "CLEAR HISTORY"; color: "#DDD5E0"; font.pixelSize: 8; font.bold: true }
                    MouseArea { anchors.fill: parent; enabled: !!root.notificationService; onClicked: root.notificationService.clearHistory() }
                }
            }
        }
    }
}
