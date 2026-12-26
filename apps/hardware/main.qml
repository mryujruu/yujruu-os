import Quickshell
import Quickshell.Io
import QtQuick
import QtQuick.Controls

FloatingWindow {
    id: root
    title: "Yujruu Hardware Center"
    implicitWidth: 900
    implicitHeight: 680
    color: "#09090B"
    property string output: "Loading hardware inventory…"
    property string projectRoot: root.projectFile("../..")
    function projectFile(path) { return decodeURIComponent(Qt.resolvedUrl(path).toString().replace("file://", "")) }
    Process {
        id: reader
        command: ["python3", "-m", "core.hardware"]
        workingDirectory: root.projectRoot
        stdout: StdioCollector { onStreamFinished: root.output = text }
        stderr: StdioCollector { id: errors }
        onExited: (code) => { if (code !== 0) root.output = errors.text.trim() || "Hardware inventory is unavailable." }
        Component.onCompleted: running = true
    }
    Column {
        anchors.fill: parent
        anchors.margins: 24
        spacing: 14
        Row {
            width: parent.width
            Text { text: "Hardware Center"; color: "#F4F4F5"; font.pixelSize: 25; font.bold: true }
            Item { width: parent.width - 110; height: 1 }
            Button { text: "Refresh"; onClicked: if (!reader.running) reader.running = true }
        }
        Text { text: "Read-only inventory. Serial numbers and MAC addresses are not collected."; color: "#A1A1AA"; font.pixelSize: 11 }
        ScrollView {
            width: parent.width
            height: parent.height - 85
            TextArea {
                width: parent.width
                text: root.output
                readOnly: true
                wrapMode: TextEdit.NoWrap
                color: "#D4D4D8"
                background: Rectangle { color: "#18181D"; radius: 12 }
                font.family: "monospace"
                font.pixelSize: 11
            }
        }
    }
}
