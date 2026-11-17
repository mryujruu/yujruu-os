import Quickshell
import QtQuick

FloatingWindow {
    visible: true
    title: "Yujruu OS - Shell Preview"
    width: 640
    height: 420
    color: "#0b0d12"

    Rectangle {
        anchors.fill: parent
        anchors.margins: 20
        radius: 20
        color: "#151923"
        border.color: "#30394a"

        Column {
            anchors.centerIn: parent
            spacing: 14

            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: "Y U J R U U"
                color: "#91a9ff"
                font.pixelSize: 14
                font.letterSpacing: 5
            }

            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: "Shell Preview"
                color: "#ffffff"
                font.pixelSize: 34
                font.weight: Font.DemiBold
            }

            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: "The beginning of something different."
                color: "#9ba5b7"
                font.pixelSize: 14
            }
        }
    }
}
