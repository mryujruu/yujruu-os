import Quickshell
import Quickshell.Io
import QtQuick
import QtQuick.Controls

FloatingWindow {
    id: root
    title: "Yujruu Command Center"
    implicitWidth: 760
    implicitHeight: 600
    color: "#09090B"
    property string query: ""
    property string searchedQuery: "__unsearched__"
    property var results: []
    property string statusText: "Search supported Yujruu actions."
    property string currentAction: ""
    function projectFile(path) { return decodeURIComponent(Qt.resolvedUrl(path).toString().replace("file://", "")) }
    function search() {
        if (searcher.running || root.searchedQuery === root.query) return
        root.searchedQuery = root.query
        searcher.running = true
    }
    function runAction(id) {
        if (runner.running) { statusText = "Another action is still running."; return }
        let command = []
        if (id === "open-settings") command = ["qs", "-p", root.projectFile("../settings/main.qml")]
        else if (id === "open-wallpaper") command = ["qs", "-p", root.projectFile("../wallpaper/main.qml")]
        else if (id === "open-launcher") command = ["qs", "ipc", "-p", root.projectFile("../launcher/main.qml"), "call", "yujruuLauncher", "open"]
        else if (id === "system-status") command = ["python3", root.projectFile("../../core/system_monitor.py")]
        else if (id === "hardware-summary") command = ["python3", root.projectFile("../../core/hardware.py")]
        else if (id === "diagnostics") command = ["python3", root.projectFile("../../core/system/reliability.py"), "diagnostics"]
        else if (id === "check-updates") command = ["python3", root.projectFile("../../core/system/reliability.py"), "updates"]
        else if (id === "open-screenshot") command = ["qs", "-p", root.projectFile("../screenshot/main.qml")]
        else if (id === "open-clipboard") command = ["qs", "-p", root.projectFile("../clipboard/main.qml")]
        else if (id === "performance-baseline") command = ["python3", root.projectFile("../../core/performance.py"), "capture"]
        else if (id === "performance-compare") command = ["python3", root.projectFile("../../core/performance.py"), "compare"]
        else if (id === "security-audit") command = ["python3", root.projectFile("../../core/security_audit.py")]
        else if (id === "developer-toolsets") command = ["python3", root.projectFile("../../core/dev_toolsets.py")]
        else if (id === "workspace-presets") command = ["python3", root.projectFile("../../core/workspace_presets.py"), "list"]
        else { statusText = "This action is not available."; return }
        currentAction = id
        runner.command = command
        runner.running = true
        statusText = "Running " + id + "…"
    }
    Process {
        id: searcher
        command: ["python3", root.projectFile("../../core/command_center.py"), root.query]
        stdout: StdioCollector {
            onStreamFinished: {
                if (root.query !== root.searchedQuery) return
                try { root.results = JSON.parse(text) }
                catch (error) { root.results = []; root.statusText = "Invalid action catalog response." }
            }
        }
        stderr: StdioCollector { id: searchErrors }
        onExited: (code) => {
            if (code !== 0) root.statusText = searchErrors.text.trim() || "Search failed."
            if (root.query !== root.searchedQuery) searchDebounce.restart()
        }
    }
    Timer { id: searchDebounce; interval: 160; repeat: false; onTriggered: root.search() }
    Process {
        id: runner
        stdout: StdioCollector { id: runOutput; onStreamFinished: { if (text.trim()) root.statusText = text.trim() } }
        stderr: StdioCollector { id: runErrors }
        onExited: (code) => {
            root.statusText = code === 0
                ? (runOutput.text.trim() || (root.currentAction + " completed."))
                : (runErrors.text.trim() || "Action failed.")
            root.currentAction = ""
        }
    }
    Column {
        anchors.fill: parent
        anchors.margins: 24
        spacing: 14
        Text { text: "Command Center"; color: "#F4F4F5"; font.pixelSize: 25; font.bold: true }
        TextField {
            id: searchField
            width: parent.width
            placeholderText: "Search actions…"
            onTextChanged: { root.query = text; root.results = []; searchDebounce.restart() }
        }
        ListView {
            width: parent.width
            height: parent.height - 125
            model: root.results
            spacing: 7
            delegate: Rectangle {
                required property var modelData
                width: ListView.view.width
                height: 66
                radius: 10
                color: "#18181D"
                focus: true
                activeFocusOnTab: true
                Accessible.role: Accessible.Button
                Accessible.name: modelData.title + ". " + modelData.description
                Keys.onReturnPressed: root.runAction(modelData.id)
                Keys.onEnterPressed: root.runAction(modelData.id)
                Keys.onSpacePressed: root.runAction(modelData.id)
                Column {
                    anchors.fill: parent
                    anchors.margins: 12
                    spacing: 4
                    Text { text: modelData.title; color: "#F4F4F5"; font.pixelSize: 12; font.bold: true }
                    Text { text: modelData.description; color: "#A1A1AA"; font.pixelSize: 10 }
                }
                MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: root.runAction(modelData.id) }
            }
        }
        Text { text: root.statusText; color: "#A1A1AA"; font.pixelSize: 10; wrapMode: Text.WordWrap }
    }
    Component.onCompleted: search()
}
