import Quickshell
import Quickshell.Io
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

FloatingWindow {
    id: root
    title: "Yujruu Recovery Center"
    implicitWidth: 1040
    implicitHeight: 760
    color: "#09090B"

    property string homeDirectory: String(Quickshell.env("HOME") || "")
    property string projectRoot: decodeURIComponent(Qt.resolvedUrl("../..").toString().replace("file://", ""))
    property string pendingAction: ""
    property string statusText: "Loading configuration backups…"
    property string sourcePath: "~/.config/yujruu-os"
    property string backupName: "desktop-config"
    property string selectedArchive: ""
    property string stagingDirectory: ""
    property string destination: ""
    property string confirmationText: ""
    property string reviewedDestination: ""
    property var backups: []
    property var stagedFiles: []
    property var conflictReview: ({})

    readonly property string expectedConfirmation: String(conflictReview.confirmationPhrase || "")

    function run(action, argumentsList) {
        if (worker.running) {
            statusText = "Another recovery operation is still running."
            return
        }
        pendingAction = action
        worker.command = ["python3", "-m", "core.system.recovery", action].concat(argumentsList)
        statusText = "Running " + action + "…"
        worker.running = true
    }

    function refreshBackups() { run("list", []) }

    function createBackup() {
        const source = sourcePath.trim()
        const name = backupName.trim()
        if (!source || !name) {
            statusText = "Enter a source folder and backup name."
            return
        }
        run("create", [source, "--name", name])
    }

    function stageBackup(archive) {
        selectedArchive = archive
        run("stage", [archive])
    }

    function reviewConflicts() {
        if (!stagingDirectory || !destination) return
        reviewedDestination = destination
        conflictReview = ({})
        confirmationText = ""
        run("conflicts", [stagingDirectory, destination])
    }

    function applyRestore() {
        if (!stagingDirectory || confirmationText !== expectedConfirmation) {
            statusText = "Type the exact confirmation phrase shown below."
            return
        }
        run("apply", [stagingDirectory, destination, "--confirm", confirmationText])
    }

    function handleOutput(raw) {
        try {
            const result = JSON.parse(raw)
            if (pendingAction === "list") {
                backups = result.backups || []
                statusText = backups.length ? backups.length + " backup(s) available." : "No configuration backups yet."
            } else if (pendingAction === "create") {
                statusText = "Backup created. Refreshing the backup list…"
            } else if (pendingAction === "stage") {
                stagingDirectory = result.stagingDirectory || ""
                stagedFiles = result.files || []
                destination = result.suggestedDestination || ""
                confirmationText = ""
                conflictReview = ({})
                statusText = "Backup staged privately. No live files have changed."
            } else if (pendingAction === "conflicts") {
                if (destination !== reviewedDestination) {
                    conflictReview = ({})
                    statusText = "Destination changed while reviewing. Review conflicts again."
                    return
                }
                conflictReview = result
                statusText = "Review complete: " + result.newCount + " new file(s), " + result.replaceCount + " replacement(s)."
            } else if (pendingAction === "apply") {
                statusText = "Restore completed. " + result.restoredFiles + " file(s) restored."
                stagingDirectory = ""
                stagedFiles = []
                conflictReview = ({})
                confirmationText = ""
            }
        } catch (error) {
            statusText = "Could not read recovery response: " + String(error)
        }
    }

    Process {
        id: worker
        workingDirectory: root.projectRoot
        stdout: StdioCollector {
            onStreamFinished: root.handleOutput(text)
        }
        stderr: StdioCollector { id: workerErrors }
        onExited: (exitCode) => {
            if (exitCode !== 0) {
                root.statusText = workerErrors.text.trim() || "Recovery operation failed."
            } else if (root.pendingAction === "create" || root.pendingAction === "apply") {
                Qt.callLater(() => root.refreshBackups())
            } else if (root.pendingAction === "stage") {
                Qt.callLater(() => root.reviewConflicts())
            }
        }
    }

    Component.onCompleted: refreshBackups()

    Rectangle {
        anchors.fill: parent
        color: "#09090B"
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 24
        spacing: 16

        RowLayout {
            Layout.fillWidth: true
            ColumnLayout {
                spacing: 3
                Label {
                    text: "RECOVERY CENTER"
                    color: "#F4F4F5"
                    font.pixelSize: 22
                    font.bold: true
                }
                Label {
                    text: "Create private backups and review every restore before applying it."
                    color: "#A1A1AA"
                    font.pixelSize: 12
                }
            }
            Item { Layout.fillWidth: true }
            Button {
                text: "Refresh"
                onClicked: root.refreshBackups()
            }
        }

        Rectangle {
            Layout.fillWidth: true
            radius: 14
            color: "#15151B"
            border.color: "#303038"
            implicitHeight: createColumn.implicitHeight + 28
            ColumnLayout {
                id: createColumn
                anchors.fill: parent
                anchors.margins: 14
                spacing: 9
                Label { text: "Create a configuration backup"; color: "#F4F4F5"; font.bold: true }
                RowLayout {
                    Layout.fillWidth: true
                    TextField {
                        Layout.fillWidth: true
                        placeholderText: "Source folder inside your home"
                        text: root.sourcePath
                        onTextChanged: root.sourcePath = text
                    }
                    TextField {
                        Layout.preferredWidth: 190
                        placeholderText: "Backup name"
                        text: root.backupName
                        onTextChanged: root.backupName = text
                    }
                    Button { text: "Create Backup"; onClicked: root.createBackup() }
                }
            }
        }

        RowLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 14

            Rectangle {
                Layout.preferredWidth: 390
                Layout.fillHeight: true
                radius: 14
                color: "#15151B"
                border.color: "#303038"
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 14
                    spacing: 10
                    Label { text: "Saved backups"; color: "#F4F4F5"; font.bold: true }
                    ListView {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        clip: true
                        spacing: 8
                        model: root.backups
                        delegate: Rectangle {
                            required property var modelData
                            width: ListView.view.width
                            height: 92
                            radius: 10
                            color: "#202027"
                            border.color: root.selectedArchive === modelData.archive ? "#AC8FAB" : "#34343D"
                            ColumnLayout {
                                anchors.fill: parent
                                anchors.margins: 10
                                spacing: 4
                                Label {
                                    Layout.fillWidth: true
                                    text: modelData.name + "  ·  " + modelData.createdAt
                                    color: "#F4F4F5"
                                    elide: Text.ElideRight
                                }
                                Label {
                                    text: modelData.fileCount + " files  ·  " + modelData.totalBytes + " bytes"
                                    color: "#A1A1AA"
                                    font.pixelSize: 10
                                }
                                RowLayout {
                                    Layout.fillWidth: true
                                    Item { Layout.fillWidth: true }
                                    Button {
                                        text: "Review Restore"
                                        onClicked: root.stageBackup(modelData.archive)
                                    }
                                }
                            }
                        }
                        Label {
                            anchors.centerIn: parent
                            visible: root.backups.length === 0
                            text: "No backups found."
                            color: "#A1A1AA"
                        }
                    }
                }
            }

            Rectangle {
                Layout.fillWidth: true
                Layout.fillHeight: true
                radius: 14
                color: "#15151B"
                border.color: "#303038"
                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 14
                    spacing: 10

                    Label { text: "Restore review"; color: "#F4F4F5"; font.bold: true }
                    Label {
                        Layout.fillWidth: true
                        text: root.stagingDirectory
                            ? "Staged privately. Existing files are never replaced until you review and confirm."
                            : "Choose a backup and select Review Restore. Staging does not change live files."
                        color: "#A1A1AA"
                        wrapMode: Text.WordWrap
                    }

                    Label { text: "Destination folder"; color: "#D4D4D8"; font.pixelSize: 11 }
                    RowLayout {
                        Layout.fillWidth: true
                        TextField {
                            Layout.fillWidth: true
                            enabled: root.stagingDirectory.length > 0
                            text: root.destination
                            onTextChanged: {
                                if (root.destination !== text) {
                                    root.destination = text
                                    root.conflictReview = ({})
                                    root.confirmationText = ""
                                }
                            }
                            placeholderText: "Destination inside your home directory"
                        }
                        Button {
                            text: "Review Conflicts"
                            enabled: root.stagingDirectory.length > 0 && !worker.running
                            onClicked: root.reviewConflicts()
                        }
                    }

                    RowLayout {
                        Layout.fillWidth: true
                        Label {
                            text: (root.conflictReview.fileCount || 0) + " files"
                            color: "#A1A1AA"
                        }
                        Label {
                            text: (root.conflictReview.newCount || 0) + " new"
                            color: "#86CFA5"
                        }
                        Label {
                            text: (root.conflictReview.replaceCount || 0) + " replacements"
                            color: "#E8BD78"
                        }
                    }

                    ListView {
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        clip: true
                        spacing: 4
                        model: root.conflictReview.files || []
                        delegate: Rectangle {
                            required property var modelData
                            width: ListView.view.width
                            height: 34
                            radius: 7
                            color: "#202027"
                            RowLayout {
                                anchors.fill: parent
                                anchors.leftMargin: 9
                                anchors.rightMargin: 9
                                Label {
                                    Layout.fillWidth: true
                                    text: modelData.path
                                    color: "#E4E4E7"
                                    elide: Text.ElideMiddle
                                    font.pixelSize: 10
                                }
                                Label {
                                    text: modelData.status === "replace" ? "REPLACE" : "NEW"
                                    color: modelData.status === "replace" ? "#E8BD78" : "#86CFA5"
                                    font.pixelSize: 9
                                    font.bold: true
                                }
                            }
                        }
                    }

                    Rectangle {
                        Layout.fillWidth: true
                        radius: 9
                        color: "#202027"
                        implicitHeight: confirmationColumn.implicitHeight + 18
                        visible: root.stagingDirectory.length > 0
                        ColumnLayout {
                            id: confirmationColumn
                            anchors.fill: parent
                            anchors.margins: 9
                            spacing: 6
                            Label {
                                Layout.fillWidth: true
                                text: "To apply, type exactly: " + root.expectedConfirmation
                                color: "#D4D4D8"
                                wrapMode: Text.WrapAnywhere
                                font.pixelSize: 10
                            }
                            RowLayout {
                                Layout.fillWidth: true
                                TextField {
                                    Layout.fillWidth: true
                                    text: root.confirmationText
                                    onTextChanged: root.confirmationText = text
                                    placeholderText: "Exact confirmation phrase"
                                }
                                Button {
                                    text: "Apply Restore"
                                    enabled: root.reviewedDestination === root.destination
                                        && root.confirmationText === root.expectedConfirmation
                                        && root.conflictReview.fileCount > 0
                                        && !worker.running
                                    onClicked: root.applyRestore()
                                }
                            }
                        }
                    }
                }
            }
        }

        Label {
            Layout.fillWidth: true
            text: root.statusText
            color: "#AC8FAB"
            wrapMode: Text.WordWrap
        }
    }
}
