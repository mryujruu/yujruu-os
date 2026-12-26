import Quickshell
import Quickshell.Io
import QtQuick
import QtQuick.Controls

FloatingWindow {
    id: root
    title: "Yujruu Clipboard Manager"
    implicitWidth: 700
    implicitHeight: 560
    color: "#09090B"
    property string output: "Clipboard history is opt-in. Nothing is captured automatically."
    function projectFile(path) { return decodeURIComponent(Qt.resolvedUrl(path).toString().replace("file://", "")) }
    function run(args) { if (!worker.running) { worker.command = ["python3", root.projectFile("../../core/clipboard.py")].concat(args); worker.running = true } }
    Process {
        id: worker
        command: ["python3", root.projectFile("../../core/clipboard.py"), "list"]
        stdout: StdioCollector { onStreamFinished: root.output = text }
        stderr: StdioCollector { id: errors }
        onExited: (code) => { if (code !== 0) root.output = errors.text.trim() || "Clipboard action failed." }
    }
    Dialog {
        id: clearDialog
        title: "Clear Clipboard History?"
        modal: true
        anchors.centerIn: parent
        standardButtons: Dialog.Yes | Dialog.No
        Label { text: "This deletes saved local history entries. It does not change the current system clipboard."; wrapMode: Text.WordWrap }
        onAccepted: root.run(["clear", "--confirm"])
    }
    Column {
        anchors.fill: parent
        anchors.margins: 22
        spacing: 12
        Text { text: "Clipboard Manager"; color: "#F4F4F5"; font.pixelSize: 24; font.bold: true }
        Text { text: "Manual capture only • local history • no background polling"; color: "#A1A1AA"; font.pixelSize: 10 }
        Row {
            spacing: 8
            Button { text: "Capture Current Text"; onClicked: root.run(["capture"]) }
            Button { text: "Refresh"; onClicked: root.run(["list"]) }
            Button { text: "Clear History"; onClicked: clearDialog.open() }
        }
        ScrollView {
            width: parent.width
            height: parent.height - 130
            TextArea {
                width: parent.width
                text: root.output
                readOnly: true
                color: "#D4D4D8"
                font.family: "monospace"
                font.pixelSize: 11
                background: Rectangle { color: "#18181D"; radius: 10 }
            }
        }
    }
    Component.onCompleted: run(["list"])
}
