import Quickshell
import Quickshell.Wayland
import QtQuick
import QtQuick.Controls

PanelWindow {
    id: root

    property var targetScreen: Quickshell.screens.length > 0 ? Quickshell.screens[0] : null
    property var themeTokens: ({})
    signal actionRequested(string action)

    screen: targetScreen
    anchors { left: true; top: true; bottom: true }
    implicitWidth: 66
    color: "transparent"
    exclusiveZone: 66

    WlrLayershell.layer: WlrLayer.Top

    Rectangle {
        anchors.fill: parent
        color: root.themeTokens["background.sidebar"] || "#101014"
        border.color: root.themeTokens["border.default"] || "#29252F"
        border.width: 1

        Column {
            anchors.fill: parent
            anchors.topMargin: 15
            anchors.bottomMargin: 15
            spacing: 11

            Rectangle {
                width: 42; height: 42; radius: 14
                anchors.horizontalCenter: parent.horizontalCenter
                color: root.themeTokens["accent.subtle"] || "#29232D"
                border.color: root.themeTokens["border.focus"] || "#514455"
                Text { anchors.centerIn: parent; text: "Y"; color: root.themeTokens["accent.primary"] || "#AC8FAB"; font.pixelSize: 21; font.bold: true }
                MouseArea { anchors.fill: parent; onClicked: root.actionRequested("launcher") }
            }

            Rectangle { width: 34; height: 1; anchors.horizontalCenter: parent.horizontalCenter; color: "#38313D" }

            Repeater {
                model: [
                    {glyph:"⌕", label:"Launcher", action:"launcher"},
                    {glyph:"▦", label:"Workspaces", action:"workspace"},
                    {glyph:"◉", label:"Quick settings", action:"quicksettings"},
                    {glyph:"▤", label:"Notifications", action:"notifications"},
                    {glyph:"◷", label:"Widgets", action:"widgets"},
                    {glyph:"▧", label:"Wallpaper", action:"wallpaper"}
                ]
                delegate: Rectangle {
                    required property var modelData
                    width: 42; height: 42; radius: 13
                    anchors.horizontalCenter: parent.horizontalCenter
                    color: edgeMouse.containsMouse ? (root.themeTokens["accent.subtle"] || "#29232D") : "transparent"
                    border.color: edgeMouse.containsMouse ? (root.themeTokens["border.focus"] || "#514455") : "transparent"
                    Text { anchors.centerIn: parent; text: modelData.glyph; color: root.themeTokens["text.primary"] || "#DAD4DE"; font.pixelSize: 19 }
                    MouseArea {
                        id: edgeMouse
                        anchors.fill: parent
                        hoverEnabled: true
                        onClicked: root.actionRequested(modelData.action)
                    }
                    ToolTip.visible: edgeMouse.containsMouse
                    ToolTip.text: modelData.label
                }
            }

            Item { width: 1; height: 1 }

            Rectangle {
                width: 42; height: 42; radius: 13
                anchors.horizontalCenter: parent.horizontalCenter
                color: root.themeTokens["surface.card"] || "#211D26"
                Text { anchors.centerIn: parent; text: "⚙"; color: root.themeTokens["accent.primary"] || "#AC8FAB"; font.pixelSize: 17 }
                MouseArea { anchors.fill: parent; onClicked: root.actionRequested("settings") }
            }
        }
    }
}
