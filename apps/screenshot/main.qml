import Quickshell
import Quickshell.Io
import QtQuick
import QtQuick.Controls

FloatingWindow {
    id: root
    title: "Yujruu Screenshot Tool"
    implicitWidth: 560
    implicitHeight: 360
    color: "#09090B"
    property string statusText: "Choose a capture mode."
    property string projectRoot: root.projectFile("../..")
    function projectFile(path) { return decodeURIComponent(Qt.resolvedUrl(path).toString().replace("file://", "")) }
    function capture(mode, copy) {
        if (!worker.running) {
            worker.command = ["python3", "-m", "core.screenshot", mode].concat(copy ? ["--copy"] : [])
            worker.running = true
            statusText = "Capturing…"
        }
    }
    Process {
        id: worker
        workingDirectory: root.projectRoot
        command: []
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    const result = JSON.parse(text)
                    root.statusText = result.cancelled ? "Region selection cancelled." : (result.captured ? "Saved: " + result.path + (result.copiedToClipboard ? " (copied)" : "") : "Capture did not complete.")
                    if (result.warning) root.statusText += "\n" + result.warning
                } catch (error) { root.statusText = "Invalid screenshot response." }
            }
        }
        stderr: StdioCollector { id: errors }
        onExited: (code) => { if (code !== 0) root.statusText = errors.text.trim() || "Screenshot failed." }
    }
    Column {
        anchors.fill: parent
        anchors.margins: 24
        spacing: 16
        Text { text: "Screenshot Tool"; color: "#F4F4F5"; font.pixelSize: 24; font.bold: true }
        Text { text: "Wayland capture using grim and slurp. Screenshots are saved with private file permissions."; color: "#A1A1AA"; font.pixelSize: 11; wrapMode: Text.WordWrap }
        Button { text: "Capture Full Screen"; onClicked: root.capture("fullscreen", false) }
        Button { text: "Capture Full Screen + Copy"; onClicked: root.capture("fullscreen", true) }
        Button { text: "Select Region"; onClicked: root.capture("region", false) }
        Text { width: parent.width; text: root.statusText; color: "#A1A1AA"; font.pixelSize: 10; wrapMode: Text.WordWrap }
    }
}
