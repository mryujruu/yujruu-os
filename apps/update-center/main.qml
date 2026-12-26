import Quickshell
import Quickshell.Io
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

FloatingWindow {
    id: root
    title: "Yujruu Update Center"
    implicitWidth: 920
    implicitHeight: 700
    color: "#09090B"

    property string projectRoot: decodeURIComponent(Qt.resolvedUrl("../..").toString().replace("file://", ""))
    property var updatesData: ({ available: false, status: "checking", packages: [], count: 0 })
    property var preflightData: ({ ready: false, reason: "Checking Btrfs and Snapper…" })
    property var transactionData: ({ available: false, status: "none" })
    property string confirmationText: ""
    property string statusText: "Checking package and snapshot status…"
    readonly property string confirmationPhrase: "UPDATE YUJRuu OS"

    function refresh() {
        if (!updatesReader.running) {
            updatesData = ({ available: false, status: "checking", packages: [], count: 0 })
            updatesReader.running = true
        }
        if (!preflightReader.running) {
            preflightData = ({ ready: false, reason: "Checking Btrfs and Snapper…" })
            preflightReader.running = true
        }
        if (!transactionReader.running) transactionReader.running = true
    }

    function launchUpdate() {
        if (!preflightData.ready || updatesData.count <= 0) {
            statusText = "Updates are not ready to run."
            return
        }
        if (confirmationText !== confirmationPhrase) {
            statusText = "Type the exact confirmation phrase before opening the authorized update terminal."
            return
        }
        if (!terminal.running) {
            statusText = "Opening the authorized update terminal. Review pacman's prompt there."
            terminal.running = true
        }
    }

    function readJson(raw, action) {
        try {
            const result = JSON.parse(raw)
            if (action === "updates") {
                updatesData = result
                statusText = result.status === "up-to-date"
                    ? "System is up to date."
                    : (result.count || 0) + " package update(s) available."
            } else if (action === "preflight") {
                preflightData = result
            } else {
                transactionData = result
            }
        } catch (error) {
            statusText = "Could not parse " + action + " status: " + String(error)
        }
    }

    Process {
        id: updatesReader
        command: ["python3", "-m", "core.system.reliability", "updates"]
        workingDirectory: root.projectRoot
        stdout: StdioCollector { onStreamFinished: root.readJson(text, "updates") }
        stderr: StdioCollector { id: updatesErrors }
        onExited: (code) => {
            if (code !== 0) {
                root.updatesData = ({ available: false, status: "error", packages: [], count: 0 })
                root.statusText = updatesErrors.text.trim() || "Package update check failed."
            }
        }
    }

    Process {
        id: preflightReader
        command: ["python3", "-m", "core.system.update_coordinator", "--preflight"]
        workingDirectory: root.projectRoot
        stdout: StdioCollector { onStreamFinished: root.readJson(text, "preflight") }
        stderr: StdioCollector { id: preflightErrors }
        onExited: (code) => {
            if (code !== 0)
                root.preflightData = ({ ready: false, reason: preflightErrors.text.trim() || "Update preflight failed." })
        }
    }

    Process {
        id: transactionReader
        command: ["python3", "-m", "core.system.update_coordinator", "--status"]
        workingDirectory: root.projectRoot
        stdout: StdioCollector { onStreamFinished: root.readJson(text, "transaction") }
    }

    Process {
        id: terminal
        command: ["foot", "-e", "pkexec", "/usr/libexec/yujruu-update-helper"]
        onExited: (code) => {
            root.statusText = code === 0
                ? "Authorized update terminal closed. Refreshing system status…"
                : "Update terminal closed with exit code " + code + ". Refreshing status…"
            root.confirmationText = ""
            Qt.callLater(() => root.refresh())
        }
    }

    Component.onCompleted: refresh()

    Rectangle {
        anchors.fill: parent
        color: "#09090B"
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 24
        spacing: 14

        RowLayout {
            Layout.fillWidth: true
            ColumnLayout {
                spacing: 4
                Label { text: "UPDATE CENTER"; color: "#F4F4F5"; font.pixelSize: 22; font.bold: true }
                Label { text: "Review packages before an explicitly authorized system update."; color: "#A1A1AA"; font.pixelSize: 11 }
            }
            Item { Layout.fillWidth: true }
            Button { text: "Refresh"; enabled: !updatesReader.running && !preflightReader.running && !transactionReader.running; onClicked: root.refresh() }
        }

        Rectangle {
            Layout.fillWidth: true
            radius: 12
            color: "#15151B"
            border.color: "#34343D"
            implicitHeight: preflightColumn.implicitHeight + 24
            ColumnLayout {
                id: preflightColumn
                anchors.fill: parent
                anchors.margins: 12
                spacing: 6
                RowLayout {
                    Layout.fillWidth: true
                    Label { text: "Snapshot readiness"; color: "#F4F4F5"; font.bold: true }
                    Item { Layout.fillWidth: true }
                    Label {
                        text: root.preflightData.ready ? "READY" : "BLOCKED"
                        color: root.preflightData.ready ? "#86CFA5" : "#E8BD78"
                        font.bold: true
                        font.pixelSize: 10
                    }
                }
                Label {
                    Layout.fillWidth: true
                    text: !root.preflightData.ready
                        ? (root.preflightData.reason || "Checking system snapshot support…")
                        : (!root.preflightData.authorizationAvailable
                            ? "pkexec is unavailable; install and enable PolicyKit authorization."
                            : (!root.preflightData.terminalAvailable
                                ? "foot is unavailable; an interactive terminal is required."
                                : "Btrfs root and Snapper root configuration detected. A pre-update snapshot is required before pacman runs."))
                    color: "#A1A1AA"
                    wrapMode: Text.WordWrap
                    font.pixelSize: 10
                }
            }
        }

        RowLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 14

            Rectangle {
                Layout.fillWidth: true
                Layout.fillHeight: true
                radius: 12
                color: "#15151B"
                border.color: "#34343D"
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 14
                    spacing: 8
                    RowLayout {
                        Layout.fillWidth: true
                        Label { text: "Package review"; color: "#F4F4F5"; font.bold: true }
                        Item { Layout.fillWidth: true }
                        Label { text: String(root.updatesData.count || 0) + " updates"; color: "#AC8FAB"; font.pixelSize: 10 }
                    }
                    Label {
                        Layout.fillWidth: true
                        text: root.updatesData.error || root.updatesData.reason || (root.updatesData.status === "up-to-date" ? "No package updates are available." : "Review the package and version list before continuing.")
                        color: "#A1A1AA"
                        font.pixelSize: 10
                        wrapMode: Text.WordWrap
                    }
                    ListView {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        clip: true
                        spacing: 5
                        model: root.updatesData.packages || []
                        delegate: Rectangle {
                            required property string modelData
                            width: ListView.view.width
                            height: 34
                            radius: 7
                            color: "#202027"
                            Label {
                                anchors.fill: parent
                                anchors.leftMargin: 9
                                anchors.rightMargin: 9
                                verticalAlignment: Text.AlignVCenter
                                text: modelData
                                color: "#E4E4E7"
                                font.pixelSize: 9
                                elide: Text.ElideRight
                            }
                        }
                    }
                }
            }

            Rectangle {
                Layout.preferredWidth: 300
                Layout.fillHeight: true
                radius: 12
                color: "#15151B"
                border.color: "#34343D"
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 14
                    spacing: 9
                    Label { text: "Transaction status"; color: "#F4F4F5"; font.bold: true }
                    Label {
                        Layout.fillWidth: true
                        text: root.transactionData.available
                            ? JSON.stringify(root.transactionData.transaction || root.transactionData)
                            : "No previous update transaction."
                        color: "#A1A1AA"
                        font.pixelSize: 9
                        wrapMode: Text.WordWrap
                    }
                    Item { Layout.fillHeight: true }
                    Rectangle { Layout.fillWidth: true; height: 1; color: "#34343D" }
                    Label {
                        Layout.fillWidth: true
                        text: "System updates change installed packages. Review pacman's final transaction prompt in the terminal. This tool does not force a reboot or automatic rollback."
                        color: "#E8BD78"
                        font.pixelSize: 9
                        wrapMode: Text.WordWrap
                    }
                    TextField {
                        Layout.fillWidth: true
                        text: root.confirmationText
                        onTextChanged: root.confirmationText = text
                        placeholderText: "Type UPDATE YUJRuu OS"
                    }
                    Button {
                        Layout.fillWidth: true
                        text: terminal.running ? "Update terminal open…" : "Open authorized update terminal"
                        enabled: root.preflightData.ready
                            && root.preflightData.authorizationAvailable
                            && root.preflightData.terminalAvailable
                            && root.updatesData.available
                            && !updatesReader.running
                            && !preflightReader.running
                            && root.updatesData.count > 0
                            && root.confirmationText === root.confirmationPhrase
                            && !terminal.running
                        onClicked: root.launchUpdate()
                    }
                }
            }
        }

        Label {
            Layout.fillWidth: true
            text: root.statusText
            color: "#AC8FAB"
            font.pixelSize: 10
            wrapMode: Text.WordWrap
        }
    }
}
