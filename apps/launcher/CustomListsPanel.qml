
import QtQuick
import QtQuick.Layouts
import Quickshell
import Quickshell.Io
import Quickshell.Widgets

Item {
    id: root

    property var themeTokens: ({})

    property string managerPath: decodeURIComponent(Qt.resolvedUrl("../../core/launcher/custom_lists.py").toString().replace("file://", ""))

    property var apps: []
    property var lists: []

    property string selectedListId: ""
    property string newListName: ""
    property string renameValue: ""
    property string appSearch: ""
    property string statusText: ""

    property bool busy: false
    property bool loading: false

    signal closed()

    function selectedList() {
        for (let i = 0; i < lists.length; i++) {
            if (lists[i].id === selectedListId)
                return lists[i]
        }
        return null
    }

    function containsApp(id) {
        let item = selectedList()
        return item ? item.apps.indexOf(id) !== -1 : false
    }

    function filteredApps() {
        let q = appSearch.trim().toLowerCase()
        if (!q) return apps

            return apps.filter(function(app) {
                return String(app.name || "").toLowerCase().includes(q)
                || String(app.genericName || "").toLowerCase().includes(q)
                || String(app.id || "").toLowerCase().includes(q)
            })
    }

    function execute(args, isLoading) {
        if (busy) return

            busy = true
            loading = isLoading
            statusText = ""

            process.command = ["python3", managerPath].concat(args)
            process.running = false
            Qt.callLater(function() {
                process.running = true
            })
    }

    function refresh() {
        execute(["list"], true)
    }

    function createList() {
        let name = newListName.trim()
        if (!name) return
            execute(["create", name], false)
    }

    function renameList() {
        let item = selectedList()
        let name = renameValue.trim()
        if (!item || !name) return
            execute(["rename", selectedListId, name], false)
    }

    function deleteList() {
        if (!selectedList()) return
            execute(["delete", selectedListId], false)
    }

    function toggleApp(id) {
        if (!selectedList()) return

            if (containsApp(id))
                execute(["remove", selectedListId, id], false)
                else
                    execute(["add", selectedListId, id], false)
    }

    function processOutput(value) {
        let result

        try {
            result = JSON.parse(value)
        } catch (e) {
            statusText = "Could not read response"
            busy = false
            loading = false
            return
        }

        if (result.lists !== undefined) {
            lists = result.lists

            if (!selectedList() && lists.length > 0)
                selectedListId = lists[0].id

                if (!selectedList())
                    selectedListId = ""

                    renameValue = selectedList() ? selectedList().name : ""
                    busy = false
                    loading = false
                    return
        }

        if (result.id) {
            selectedListId = result.id
            renameValue = result.name || ""
            newListName = ""
            createInput.text = ""
        }

        if (result.deleted) {
            selectedListId = ""
            renameValue = ""
        }

        busy = false
        loading = false
        statusText = "Changes saved"

        Qt.callLater(function() {
            refresh()
        })
    }

    Process {
        id: process
        command: ["python3", root.managerPath, "list"]
        running: false

        stdout: StdioCollector {
            onStreamFinished: root.processOutput(this.text)
        }

        stderr: StdioCollector {
            onStreamFinished: {
                let message = this.text.trim()
                if (message.length > 0) {
                    root.statusText = message
                    root.busy = false
                    root.loading = false
                }
            }
        }
    }

    Rectangle {
        anchors.fill: parent
        radius: 22
        color: "#111116"
        border.width: 1
        border.color: "#302C35"

        // Subtle background glow
        Rectangle {
            width: parent.width * 0.55
            height: parent.height * 0.55
            radius: width / 2
            x: parent.width * 0.45
            y: -height * 0.35
            color: "#282016"
            opacity: 0.13
        }

        ColumnLayout {
            anchors.fill: parent
            anchors.margins: 22
            spacing: 17

            // HEADER
            RowLayout {
                Layout.fillWidth: true
                spacing: 12

                Rectangle {
                    width: 43
                    height: 43
                    radius: 14
                    color: "#28231D"
                    border.color: "#59472F"

                    Text {
                        anchors.centerIn: parent
                        text: "▤"
                        color: "#D9B77B"
                        font.pixelSize: 23
                    }
                }

                ColumnLayout {
                    spacing: 3

                    Text {
                        text: "YOUR LIBRARY"
                        color: "#C5A36B"
                        font.pixelSize: 9
                        font.bold: true
                        font.letterSpacing: 2
                    }

                    Text {
                        text: "Custom Collections"
                        color: "#F1EDF4"
                        font.pixelSize: 23
                        font.weight: Font.Medium
                    }
                }

                Item { Layout.fillWidth: true }

                Rectangle {
                    width: 36
                    height: 36
                    radius: 12
                    color: closeArea.containsMouse ? "#39333E" : "#211F27"

                    Text {
                        anchors.centerIn: parent
                        text: "×"
                        color: "#C9C3D0"
                        font.pixelSize: 23
                    }

                    MouseArea {
                        id: closeArea
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: root.closed()
                    }
                }
            }

            Rectangle {
                Layout.fillWidth: true
                height: 1
                color: root.themeTokens["border.default"] || "#302C36"
            }

            // MAIN CONTENT
            RowLayout {
                Layout.fillWidth: true
                Layout.fillHeight: true
                spacing: 15

                // LEFT COLLECTIONS
                Rectangle {
                    Layout.preferredWidth: Math.min(235, root.width * 0.32)
                    Layout.fillHeight: true
                    radius: 17
                    color: "#19181F"
                    border.color: "#302D37"

                    ColumnLayout {
                        anchors.fill: parent
                        anchors.margins: 14
                        spacing: 13

                        RowLayout {
                            Layout.fillWidth: true

                            Text {
                                text: "COLLECTIONS"
                                color: "#938C9B"
                                font.pixelSize: 9
                                font.bold: true
                                font.letterSpacing: 1.5
                            }

                            Item { Layout.fillWidth: true }

                            Text {
                                text: String(root.lists.length)
                                color: "#CBA76D"
                                font.pixelSize: 11
                            }
                        }

                        // CREATE LIST
                        Rectangle {
                            Layout.fillWidth: true
                            height: 42
                            radius: 11
                            color: "#24212A"
                            border.color: createInput.activeFocus
                            ? "#A98A5A" : "#38333F"

                            RowLayout {
                                anchors.fill: parent
                                anchors.leftMargin: 11
                                anchors.rightMargin: 5
                                spacing: 6

                                TextInput {
                                    id: createInput
                                    Layout.fillWidth: true
                                    verticalAlignment: TextInput.AlignVCenter
                                    color: "#F0ECF3"
                                    font.pixelSize: 11
                                    clip: true
                                    selectByMouse: true
                                    enabled: !root.busy

                                    Text {
                                        anchors.fill: parent
                                        verticalAlignment: Text.AlignVCenter
                                        text: "Create a new list..."
                                        color: "#77717F"
                                        visible: createInput.text.length === 0
                                        font.pixelSize: 11
                                    }

                                    Keys.onReturnPressed: root.createList()
                                }

                                Rectangle {
                                    width: 31
                                    height: 31
                                    radius: 9
                                    color: createArea.containsMouse
                                    ? "#D9B77B" : "#B99661"

                                    Text {
                                        anchors.centerIn: parent
                                        text: "+"
                                        color: "#17141A"
                                        font.pixelSize: 21
                                    }

                                    MouseArea {
                                        id: createArea
                                        anchors.fill: parent
                                        hoverEnabled: true
                                        enabled: !root.busy
                                        cursorShape: Qt.PointingHandCursor
                                        onClicked: root.createList()
                                    }
                                }
                            }
                        }

                        ListView {
                            id: listsView
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            clip: true
                            spacing: 6
                            model: root.lists

                            delegate: Rectangle {
                                required property var modelData
                                width: listsView.width
                                height: 51
                                radius: 11

                                color: root.selectedListId === modelData.id
                                ? "#332C37"
                                : listArea.containsMouse
                                ? "#25222B" : "transparent"

                                border.width: root.selectedListId === modelData.id ? 1 : 0
                                border.color: "#745C3D"

                                RowLayout {
                                    anchors.fill: parent
                                    anchors.leftMargin: 12
                                    anchors.rightMargin: 10
                                    spacing: 10

                                    Rectangle {
                                        width: 7
                                        height: 7
                                        radius: 4
                                        color: root.selectedListId === modelData.id
                                        ? "#D9B77B" : "#625D69"
                                    }

                                    Text {
                                        Layout.fillWidth: true
                                        text: modelData.name
                                        color: "#E9E4ED"
                                        font.pixelSize: 11
                                        elide: Text.ElideRight
                                    }

                                    Text {
                                        text: String(modelData.apps.length)
                                        color: "#918A98"
                                        font.pixelSize: 10
                                    }
                                }

                                MouseArea {
                                    id: listArea
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    enabled: !root.busy
                                    cursorShape: Qt.PointingHandCursor

                                    onClicked: {
                                        root.selectedListId = modelData.id
                                        root.renameValue = modelData.name
                                    }
                                }
                            }

                            Text {
                                anchors.centerIn: parent
                                visible: root.lists.length === 0
                                text: "No collections yet"
                                color: "#77717F"
                                font.pixelSize: 11
                            }
                        }

                        Text {
                            Layout.fillWidth: true
                            text: "Your lists are saved automatically."
                            color: "#686371"
                            font.pixelSize: 9
                            wrapMode: Text.WordWrap
                        }
                    }
                }

                // RIGHT DETAILS
                Rectangle {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    radius: 17
                    color: "#19181F"
                    border.color: "#302D37"

                    ColumnLayout {
                        anchors.fill: parent
                        anchors.margins: 17
                        spacing: 12

                        // SELECTED LIST HEADER
                        RowLayout {
                            Layout.fillWidth: true
                            spacing: 10

                            ColumnLayout {
                                spacing: 4

                                Text {
                                    text: root.selectedList()
                                    ? root.selectedList().name
                                    : "Choose a collection"

                                    color: "#F0ECF3"
                                    font.pixelSize: 20
                                    font.weight: Font.Medium
                                }

                                Text {
                                    text: root.selectedList()
                                    ? root.selectedList().apps.length
                                    + " APPS IN THIS COLLECTION"
                                    : "Select a list to manage its apps"

                                    color: "#8E8795"
                                    font.pixelSize: 9
                                    font.letterSpacing: 0.7
                                }
                            }

                            Item { Layout.fillWidth: true }

                            Rectangle {
                                visible: root.selectedList() !== null
                                width: 34
                                height: 34
                                radius: 10
                                color: refreshArea.containsMouse ? "#39333E" : "#25222B"

                                Text {
                                    anchors.centerIn: parent
                                    text: "↻"
                                    color: "#D5B477"
                                    font.pixelSize: 19
                                }

                                MouseArea {
                                    id: refreshArea
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    enabled: !root.busy
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: root.refresh()
                                }
                            }
                        }

                        // RENAME AND DELETE
                        RowLayout {
                            Layout.fillWidth: true
                            spacing: 7
                            visible: root.selectedList() !== null

                            Rectangle {
                                Layout.fillWidth: true
                                height: 37
                                radius: 9
                                color: "#24212A"
                                border.color: renameInput.activeFocus
                                ? "#A98A5A" : "#39343F"

                                TextInput {
                                    id: renameInput
                                    anchors.fill: parent
                                    anchors.leftMargin: 10
                                    anchors.rightMargin: 8
                                    verticalAlignment: TextInput.AlignVCenter
                                    color: "#EDE8F1"
                                    font.pixelSize: 10
                                    selectByMouse: true
                                    enabled: !root.busy
                                    text: root.renameValue
                                    onTextChanged: root.renameValue = text

                                    Text {
                                        anchors.fill: parent
                                        verticalAlignment: Text.AlignVCenter
                                        text: "Rename collection..."
                                        color: "#77717F"
                                        visible: renameInput.text.length === 0
                                        font.pixelSize: 10
                                    }

                                    Keys.onReturnPressed: root.renameList()
                                }
                            }

                            Rectangle {
                                width: 68
                                height: 37
                                radius: 9
                                color: renameArea.containsMouse ? "#59462F" : "#3A3027"

                                Text {
                                    anchors.centerIn: parent
                                    text: "RENAME"
                                    color: "#E2C18A"
                                    font.pixelSize: 9
                                    font.bold: true
                                }

                                MouseArea {
                                    id: renameArea
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    enabled: !root.busy
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: root.renameList()
                                }
                            }

                            Rectangle {
                                width: 65
                                height: 37
                                radius: 9
                                color: deleteArea.containsMouse ? "#603438" : "#382529"

                                Text {
                                    anchors.centerIn: parent
                                    text: "DELETE"
                                    color: "#E49A9D"
                                    font.pixelSize: 9
                                    font.bold: true
                                }

                                MouseArea {
                                    id: deleteArea
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    enabled: !root.busy
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: root.deleteList()
                                }
                            }
                        }

                        Rectangle {
                            Layout.fillWidth: true
                            height: 1
                            color: root.themeTokens["border.default"] || "#302C36"
                        }

                        // APPLICATIONS TITLE
                        RowLayout {
                            Layout.fillWidth: true

                            Text {
                                text: "INSTALLED APPLICATIONS"
                                color: "#C5A36B"
                                font.pixelSize: 9
                                font.bold: true
                                font.letterSpacing: 1.3
                            }

                            Item { Layout.fillWidth: true }

                            Text {
                                text: root.apps.length + " AVAILABLE"
                                color: "#77717F"
                                font.pixelSize: 9
                            }
                        }

                        // SEARCH
                        Rectangle {
                            Layout.fillWidth: true
                            height: 39
                            radius: 10
                            color: "#24212A"
                            border.color: searchInput.activeFocus
                            ? "#A98A5A" : "#39343F"
                            visible: root.selectedList() !== null

                            RowLayout {
                                anchors.fill: parent
                                anchors.leftMargin: 11
                                anchors.rightMargin: 11
                                spacing: 8

                                Text {
                                    text: "⌕"
                                    color: "#C5A36B"
                                    font.pixelSize: 20
                                }

                                TextInput {
                                    id: searchInput
                                    Layout.fillWidth: true
                                    verticalAlignment: TextInput.AlignVCenter
                                    color: "#EDE8F1"
                                    font.pixelSize: 11
                                    selectByMouse: true
                                    onTextChanged: root.appSearch = text

                                    Text {
                                        anchors.fill: parent
                                        verticalAlignment: Text.AlignVCenter
                                        text: "Find an application..."
                                        color: "#77717F"
                                        visible: searchInput.text.length === 0
                                        font.pixelSize: 11
                                    }
                                }
                            }
                        }

                        // EMPTY STATE
                        Item {
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            visible: root.selectedList() === null

                            Column {
                                anchors.centerIn: parent
                                spacing: 9

                                Text {
                                    anchors.horizontalCenter: parent.horizontalCenter
                                    text: "▤"
                                    color: "#79664B"
                                    font.pixelSize: 37
                                }

                                Text {
                                    anchors.horizontalCenter: parent.horizontalCenter
                                    text: "Your collection starts here"
                                    color: "#E7E1EA"
                                    font.pixelSize: 14
                                }

                                Text {
                                    anchors.horizontalCenter: parent.horizontalCenter
                                    text: "Create or select a list to organize your apps."
                                    color: "#817B89"
                                    font.pixelSize: 10
                                }
                            }
                        }

                        // APP LIST
                        ListView {
                            id: appsView
                            visible: root.selectedList() !== null
                            Layout.fillWidth: true
                            Layout.fillHeight: true
                            clip: true
                            spacing: 5
                            model: root.filteredApps()

                            delegate: Rectangle {
                                required property var modelData
                                width: appsView.width
                                height: 49
                                radius: 10

                                property bool included: root.containsApp(modelData.id)

                                color: included ? "#2C282F" : "#201E25"
                                border.width: 1
                                border.color: included ? "#66543D" : "#302D37"

                                RowLayout {
                                    anchors.fill: parent
                                    anchors.leftMargin: 10
                                    anchors.rightMargin: 11
                                    spacing: 10

                                    IconImage {
                                        width: 27
                                        height: 27
                                        source: Quickshell.iconPath(
                                            modelData.icon || "application-x-executable",
                                            "application-x-executable"
                                        )
                                    }

                                    ColumnLayout {
                                        Layout.fillWidth: true
                                        spacing: 2

                                        Text {
                                            text: modelData.name || modelData.id
                                            color: "#EDE8F1"
                                            font.pixelSize: 11
                                            elide: Text.ElideRight
                                        }

                                        Text {
                                            text: modelData.genericName || modelData.id || ""
                                            color: "#827C89"
                                            font.pixelSize: 9
                                            elide: Text.ElideRight
                                        }
                                    }

                                    Rectangle {
                                        width: 65
                                        height: 27
                                        radius: 8
                                        color: included ? "#493B2C" : "#302C36"

                                        Text {
                                            anchors.centerIn: parent
                                            text: included ? "ADDED ✓" : "+ ADD"
                                            color: included ? "#E0BD80" : "#B8B0BF"
                                            font.pixelSize: 9
                                            font.bold: true
                                        }
                                    }
                                }

                                MouseArea {
                                    anchors.fill: parent
                                    enabled: !root.busy
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: root.toggleApp(modelData.id)
                                }
                            }

                            Text {
                                anchors.centerIn: parent
                                visible: appsView.count === 0
                                text: root.apps.length === 0
                                ? "No applications loaded"
                                : "No matching applications"

                                color: "#77717F"
                                font.pixelSize: 11
                            }
                        }

                        Text {
                            Layout.fillWidth: true
                            visible: root.statusText.length > 0
                            text: root.statusText
                            color: "#D8B77D"
                            font.pixelSize: 10
                            wrapMode: Text.WordWrap
                        }
                    }
                }
            }

            // FOOTER
            RowLayout {
                Layout.fillWidth: true

                Rectangle {
                    width: 6
                    height: 6
                    radius: 3
                    color: root.busy ? "#D6B67A" : "#718C76"
                }

                Text {
                    text: root.busy
                    ? "SAVING..."
                    : "All changes are saved automatically"

                    color: "#77717F"
                    font.pixelSize: 9
                }

                Item { Layout.fillWidth: true }

                Text {
                    text: "YUJRuu  /  LAUNCHER"
                    color: "#625D69"
                    font.pixelSize: 8
                    font.letterSpacing: 1.2
                }
            }
        }
    }

    Component.onCompleted: refresh()
}
