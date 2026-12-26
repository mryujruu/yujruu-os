import Quickshell
import Quickshell.Io
import QtQuick
import QtQuick.Controls

FloatingWindow {
    id: root
    title: "Yujruu Clipboard Manager"
    implicitWidth: 760
    implicitHeight: 600
    color: "#09090B"
    property var entries: []
    property string statusText: "Clipboard history is opt-in. Nothing is captured automatically."
    property string pendingAction: "list"
    property string projectRoot: root.projectFile("../..")
    function projectFile(path) { return decodeURIComponent(Qt.resolvedUrl(path).toString().replace("file://", "")) }
    function run(args) {
        if (!worker.running) {
            pendingAction = args[0]
            worker.command = ["python3", "-m", "core.clipboard"].concat(args)
            worker.running = true
        }
    }
    function refresh() { run(["list"]) }
    Process {
        id: worker
        command: ["python3", "-m", "core.clipboard", "list"]
        workingDirectory: root.projectRoot
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    const result = JSON.parse(text)
                    if (Array.isArray(result)) {
                        root.entries = result
                    } else {
                        root.statusText = JSON.stringify(result)
                    }
                } catch (error) {
                    root.statusText = "Invalid clipboard response."
                }
            }
        }
        stderr: StdioCollector { id: errors }
        onExited: (code) => {
            if (code !== 0) {
                root.statusText = errors.text.trim() || "Clipboard action failed."
            } else if (root.pendingAction !== "list") {
                root.statusText = root.pendingAction + " completed"
                root.pendingAction = "list"
                root.refresh()
            }
        }
    }
    Dialog {
        id: clearDialog
        title: "Clear Clipboard History?"
        modal: true
        anchors.centerIn: parent
        standardButtons: Dialog.Yes | Dialog.No
        Label {
            text: "This deletes saved local history entries. It does not change the current system clipboard."
            wrapMode: Text.WordWrap
        }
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
            Button { text: "Refresh"; onClicked: root.refresh() }
            Button { text: "Clear History"; onClicked: clearDialog.open() }
        }
        ListView {
            width: parent.width
            height: parent.height - 145
            model: root.entries
            spacing: 7
            clip: true
            delegate: Rectangle {
                required property var modelData
                width: ListView.view.width
                height: 72
                radius: 10
                color: "#18181D"
                Row {
                    anchors.fill: parent
                    anchors.margins: 12
                    spacing: 8
                    Column {
                        width: parent.width - 150
                        anchors.verticalCenter: parent.verticalCenter
                        spacing: 4
                        Text { text: modelData.preview; color: "#F4F4F5"; font.pixelSize: 11; elide: Text.ElideRight; width: parent.width }
                        Text { text: modelData.characters + " characters"; color: "#A1A1AA"; font.pixelSize: 9 }
                    }
                    Button { text: "Copy"; anchors.verticalCenter: parent.verticalCenter; onClicked: root.run(["copy", modelData.id]) }
                    Button { text: "Delete"; anchors.verticalCenter: parent.verticalCenter; onClicked: root.run(["delete", modelData.id]) }
                }
            }
        }
        Text { text: root.statusText; color: "#A1A1AA"; font.pixelSize: 10; wrapMode: Text.WordWrap }
    }
    Component.onCompleted: refresh()
}
