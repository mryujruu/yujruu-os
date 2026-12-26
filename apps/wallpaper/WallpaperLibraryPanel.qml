import Quickshell
import Quickshell.Io
import QtQuick
import "."

Item {
    id: root

    property var themeTokens: ({})

    anchors.fill: parent
    visible: false

    property string selectedWallpaper: ""
    property string libraryPath: decodeURIComponent(Qt.resolvedUrl("../../core/wallpaper/library.py").toString().replace("file://", ""))
    property var libraryData: ({ collections: [], playlists: [], schedule: { enabled: false, intervalHours: 24 }, sources: {} })
    property var onlineResults: []
    property var missingItems: []
    property string activeTab: "Collections"
    property string newName: ""
    property string onlineQuery: ""
    property string selectedPlaylistId: ""
    property int intervalHours: 24
    property string transitionType: "fade"
    property int transitionDuration: 2
    property string statusText: "Loading wallpaper library…"
    property string pendingAction: ""

    signal closed()
    signal wallpaperImported(string path)

    function refresh() {
        if (!libraryReader.running)
            libraryReader.running = true
    }

    function playlistForId(id) {
        const entries = root.libraryData.playlists || []
        for (let i = 0; i < entries.length; i++)
            if (entries[i].id === id) return entries[i]
        return null
    }

    function movePlaylistItem(index, delta) {
        const playlist = root.playlistForId(root.selectedPlaylistId)
        const target = index + delta
        if (!playlist || target < 0 || target >= playlist.items.length) return
        root.runCommand(["playlist-move", playlist.id, String(index), String(target)], "playlist-move")
    }

    function removePlaylistItem(index) {
        const playlist = root.playlistForId(root.selectedPlaylistId)
        if (!playlist || index < 0 || index >= playlist.items.length) return
        const items = playlist.items.slice()
        items.splice(index, 1)
        root.runCommand(["playlist-set", playlist.id].concat(items), "playlist-set")
    }

    function removeCurrentFromCollection(id) {
        if (!root.selectedWallpaper) {
            root.statusText = "Select a wallpaper first"
            return
        }
        root.runCommand(["collection-remove", id, root.selectedWallpaper], "collection-remove")
    }

    function runCommand(args, action) {
        if (libraryAction.running) return
        pendingAction = action
        libraryAction.command = ["python3", libraryPath].concat(args)
        libraryAction.running = true
        statusText = "Working…"
    }

    function handleActionOutput(raw) {
        try {
            const value = JSON.parse(raw)
            if (pendingAction === "online-search") {
                onlineResults = value
                statusText = onlineResults.length + " safe results found"
            } else if (pendingAction === "missing") {
                missingItems = value
                statusText = missingItems.length + " missing references found"
            } else if (pendingAction === "prune-missing") {
                statusText = "Removed " + (value.removed || 0) + " missing references"
                missingItems = []
            } else if (pendingAction === "online-import") {
                if (value.path) {
                    statusText = "Wallpaper imported"
                    wallpaperImported(value.path)
                }
            } else {
                statusText = "Saved successfully"
            }
        } catch (error) {
            statusText = "Could not read wallpaper library response"
            console.warn("Wallpaper library response:", error)
        }
    }

    function addCurrentToCollection(id) {
        if (!selectedWallpaper) {
            statusText = "Select a wallpaper first"
            return
        }
        runCommand(["collection-add", id, selectedWallpaper], "collection-add")
    }

    function addCurrentToPlaylist(item) {
        if (!selectedWallpaper) {
            statusText = "Select a wallpaper first"
            return
        }
        let items = item.items.slice()
        if (items.indexOf(selectedWallpaper) === -1)
            items.push(selectedWallpaper)
        runCommand(["playlist-set", item.id].concat(items), "playlist-set")
    }

    Component.onCompleted: refresh()

    Process {
        id: libraryReader
        command: ["python3", root.libraryPath, "list"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    root.libraryData = JSON.parse(text)
                    root.intervalHours = root.libraryData.schedule.intervalHours || 24
                    root.transitionType = root.libraryData.transition.type || "fade"
                    root.transitionDuration = Math.round(root.libraryData.transition.durationSeconds || 2)
                    if (!root.playlistForId(root.selectedPlaylistId))
                        root.selectedPlaylistId = root.libraryData.playlists.length ? root.libraryData.playlists[0].id : ""
                    root.statusText = "Wallpaper library ready"
                } catch (error) {
                    root.statusText = "Could not load wallpaper library"
                    console.error("Wallpaper library:", error)
                }
            }
        }
        onExited: (exitCode) => {
            if (exitCode !== 0)
                root.statusText = "Wallpaper library could not be loaded"
        }
    }

    Process {
        id: libraryAction
        stdout: StdioCollector {
            onStreamFinished: root.handleActionOutput(text)
        }
        stderr: StdioCollector {
            id: libraryActionErrors
        }
        onExited: (exitCode) => {
            if (exitCode === 0) {
                if (root.pendingAction !== "online-search")
                    root.refresh()
            } else {
                const detail = libraryActionErrors.text.trim()
                root.statusText = detail || "Action failed — check source or file permissions"
            }
        }
    }

    Rectangle {
        anchors.fill: parent
        color: "#C908090B"
        MouseArea { anchors.fill: parent; onClicked: root.closed() }
    }

    Rectangle {
        id: panel
        anchors.centerIn: parent
        width: Math.min(parent.width - 44, 1040)
        height: Math.min(parent.height - 44, 700)
        radius: 24
        color: root.themeTokens["background.sidebar"] || "#101014"
        border.color: root.themeTokens["border.focus"] || "#514455"
        border.width: 1
        clip: true

        Row {
            anchors.fill: parent
            spacing: 0

            Rectangle {
                width: 205
                height: parent.height
                color: "#0D0D11"
                Column {
                    anchors.fill: parent
                    anchors.margins: 20
                    spacing: 10
                    Text { text: "WALLPAPER"; color: root.themeTokens["accent.primary"] || "#AC8FAB"; font.pixelSize: 9; font.bold: true; font.letterSpacing: 1.8 }
                    Text { text: "Your library"; color: root.themeTokens["text.primary"] || "#F4F4F5"; font.pixelSize: 21; font.bold: true }
                    Item { width: 1; height: 18 }
                    Repeater {
                        model: ["Collections", "Playlists", "Favorites", "Schedule", "Online sources", "Maintenance"]
                        delegate: Rectangle {
                            required property string modelData
                            width: parent.width
                            height: 42
                            radius: 10
                            color: root.activeTab === modelData ? "#29232D" : "transparent"
                            border.color: root.activeTab === modelData ? "#68566D" : "transparent"
                            Text {
                                anchors.left: parent.left
                                anchors.leftMargin: 12
                                anchors.verticalCenter: parent.verticalCenter
                                text: modelData
                                color: root.activeTab === modelData ? "#F4F4F5" : "#A1A1AA"
                                font.pixelSize: 11
                                font.weight: root.activeTab === modelData ? Font.DemiBold : Font.Normal
                            }
                            MouseArea { anchors.fill: parent; onClicked: root.activeTab = modelData }
                        }
                    }
                    Item { width: 1; height: 12 }
                    Rectangle { width: parent.width; height: 1; color: "#29272F" }
                    Item { width: 1; height: 10 }
                    Text {
                        width: parent.width
                        text: root.statusText
                        color: root.themeTokens["text.muted"] || "#77727D"
                        font.pixelSize: 9
                        wrapMode: Text.WordWrap
                    }
                    Item { width: 1; height: 1 }
                    Rectangle {
                        width: parent.width
                        height: 38
                        radius: 9
                        color: "#24212A"
                        Text { anchors.centerIn: parent; text: "CLOSE  ×"; color: "#DDD5E0"; font.pixelSize: 10; font.bold: true }
                        MouseArea { anchors.fill: parent; onClicked: root.closed() }
                    }
                }
            }

            Rectangle { width: 1; height: parent.height; color: "#29272F" }

            Item {
                width: parent.width - 206
                height: parent.height

                Column {
                    anchors.fill: parent
                    anchors.margins: 28
                    spacing: 18

                    Row {
                        width: parent.width
                        height: 45
                        Column {
                            spacing: 3
                            Text {
                                text: root.activeTab
                                color: root.themeTokens["text.primary"] || "#F4F4F5"
                                font.pixelSize: 23
                                font.bold: true
                            }
                            Text {
                                text: "Curate your desktop atmosphere"
                                color: root.themeTokens["text.secondary"] || "#A1A1AA"
                                font.pixelSize: 10
                            }
                        }
                        Item { width: Math.max(0, parent.width - 360); height: 1 }
                        Rectangle {
                            width: 118
                            height: 36
                            radius: 9
                            color: "#24212A"
                            Text { anchors.centerIn: parent; text: "REFRESH"; color: "#DDD5E0"; font.pixelSize: 9; font.bold: true }
                            MouseArea { anchors.fill: parent; onClicked: root.refresh() }
                        }
                    }

                    // COLLECTIONS
                    Column {
                        visible: root.activeTab === "Collections"
                        width: parent.width
                        height: parent.height - 70
                        spacing: 14
                        Row {
                            width: parent.width
                            spacing: 9
                            Rectangle {
                                width: parent.width - 122
                                height: 42
                                radius: 10
                                color: "#1A191F"
                                border.color: "#38323E"
                                TextInput {
                                    id: collectionName
                                    anchors.fill: parent
                                    anchors.leftMargin: 12
                                    anchors.rightMargin: 12
                                    verticalAlignment: Text.AlignVCenter
                                    color: root.themeTokens["text.primary"] || "#F4F4F5"
                                    font.pixelSize: 11
                                    text: root.newName
                                    onTextChanged: root.newName = text
                                    Text { anchors.fill: parent; text: "New collection name…"; color: root.themeTokens["text.muted"] || "#77727D"; font: parent.font; verticalAlignment: Text.AlignVCenter; visible: !parent.text && !parent.activeFocus }
                                }
                            }
                            Rectangle {
                                width: 110
                                height: 42
                                radius: 10
                                color: root.themeTokens["accent.primary"] || "#AC8FAB"
                                Text { anchors.centerIn: parent; text: "CREATE"; color: "#17141A"; font.pixelSize: 10; font.bold: true }
                                MouseArea {
                                    anchors.fill: parent
                                    onClicked: {
                                        if (!root.newName.trim()) return
                                        root.runCommand(["collection-create", root.newName.trim()], "collection-create")
                                        root.newName = ""
                                        collectionName.text = ""
                                    }
                                }
                            }
                        }
                        Flickable {
                            width: parent.width
                            height: parent.height - 60
                            contentWidth: width
                            contentHeight: collectionList.implicitHeight
                            clip: true
                            Column {
                                id: collectionList
                                width: parent.width
                                spacing: 8
                                Repeater {
                                    model: root.libraryData.collections || []
                                    delegate: Rectangle {
                                        required property var modelData
                                        width: collectionList.width
                                        height: 78
                                        radius: 11
                                        color: root.themeTokens["surface.card"] || "#1B1A20"
                                        border.color: root.themeTokens["border.default"] || "#302C36"
                                        Row {
                                            anchors.fill: parent
                                            anchors.margins: 10
                                            spacing: 8
                                            Column {
                                                width: 150
                                                anchors.verticalCenter: parent.verticalCenter
                                                spacing: 3
                                                Text { width: parent.width; text: modelData.name; color: root.themeTokens["text.primary"] || "#F4F4F5"; font.pixelSize: 11; font.bold: true; elide: Text.ElideRight }
                                                Text { text: modelData.items.length + " wallpapers"; color: root.themeTokens["text.secondary"] || "#A1A1AA"; font.pixelSize: 9 }
                                            }
                                            Rectangle {
                                                width: 130; height: 32; radius: 8
                                                anchors.verticalCenter: parent.verticalCenter
                                                color: "#17161C"
                                                TextInput {
                                                    anchors.fill: parent; anchors.leftMargin: 8; anchors.rightMargin: 8
                                                    verticalAlignment: Text.AlignVCenter
                                                    color: root.themeTokens["text.primary"] || "#F4F4F5"
                                                    font.pixelSize: 9
                                                    text: modelData.name
                                                    onAccepted: root.runCommand(["collection-rename", modelData.id, text.trim()], "collection-rename")
                                                }
                                            }
                                            Rectangle {
                                                width: 78; height: 32; radius: 8
                                                anchors.verticalCenter: parent.verticalCenter
                                                color: root.themeTokens["accent.subtle"] || "#29232D"
                                                Text { anchors.centerIn: parent; text: "ADD"; color: "#DDD5E0"; font.pixelSize: 8; font.bold: true }
                                                MouseArea { anchors.fill: parent; onClicked: root.addCurrentToCollection(modelData.id) }
                                            }
                                            Rectangle {
                                                width: 78; height: 32; radius: 8
                                                anchors.verticalCenter: parent.verticalCenter
                                                color: "#24212A"
                                                Text { anchors.centerIn: parent; text: "REMOVE"; color: "#D49A9A"; font.pixelSize: 8; font.bold: true }
                                                MouseArea { anchors.fill: parent; onClicked: root.removeCurrentFromCollection(modelData.id) }
                                            }
                                            Rectangle {
                                                width: 62; height: 32; radius: 8
                                                anchors.verticalCenter: parent.verticalCenter
                                                color: "#24212A"
                                                Text { anchors.centerIn: parent; text: "DELETE"; color: "#D49A9A"; font.pixelSize: 7; font.bold: true }
                                                MouseArea { anchors.fill: parent; onClicked: root.runCommand(["collection-delete", modelData.id], "collection-delete") }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }

                    // PLAYLISTS
                    Column {
                        visible: root.activeTab === "Playlists"
                        width: parent.width
                        height: parent.height - 70
                        spacing: 14
                        Row {
                            width: parent.width
                            spacing: 9
                            Rectangle {
                                width: parent.width - 122
                                height: 42
                                radius: 10
                                color: "#1A191F"
                                border.color: "#38323E"
                                TextInput {
                                    id: playlistName
                                    anchors.fill: parent
                                    anchors.leftMargin: 12
                                    anchors.rightMargin: 12
                                    verticalAlignment: Text.AlignVCenter
                                    color: root.themeTokens["text.primary"] || "#F4F4F5"
                                    font.pixelSize: 11
                                    Text { anchors.fill: parent; text: "New playlist name…"; color: root.themeTokens["text.muted"] || "#77727D"; font: parent.font; verticalAlignment: Text.AlignVCenter; visible: !parent.text && !parent.activeFocus }
                                }
                            }
                            Rectangle {
                                width: 110
                                height: 42
                                radius: 10
                                color: root.themeTokens["accent.primary"] || "#AC8FAB"
                                Text { anchors.centerIn: parent; text: "CREATE"; color: "#17141A"; font.pixelSize: 10; font.bold: true }
                                MouseArea {
                                    anchors.fill: parent
                                    onClicked: {
                                        if (!playlistName.text.trim()) return
                                        const args = ["playlist-create", playlistName.text.trim()]
                                        if (root.selectedWallpaper) args.push(root.selectedWallpaper)
                                        root.runCommand(args, "playlist-create")
                                        playlistName.text = ""
                                    }
                                }
                            }
                        }
                        Flickable {
                            width: parent.width
                            height: Math.max(120, parent.height - 195)
                            contentWidth: width
                            contentHeight: playlistList.implicitHeight
                            clip: true
                            Column {
                                id: playlistList
                                width: parent.width
                                spacing: 8
                                Repeater {
                                    model: root.libraryData.playlists || []
                                    delegate: Rectangle {
                                        required property var modelData
                                        width: playlistList.width
                                        height: 78
                                        radius: 11
                                        color: root.selectedPlaylistId === modelData.id ? "#29232D" : "#1B1A20"
                                        border.color: root.selectedPlaylistId === modelData.id ? "#68566D" : "#302C36"
                                        Row {
                                            anchors.fill: parent
                                            anchors.margins: 9
                                            spacing: 7
                                            Column {
                                                width: 120
                                                anchors.verticalCenter: parent.verticalCenter
                                                spacing: 3
                                                Text { width: parent.width; text: modelData.name; color: root.themeTokens["text.primary"] || "#F4F4F5"; font.pixelSize: 10; font.bold: true; elide: Text.ElideRight }
                                                Text { text: modelData.items.length + " ordered wallpapers"; color: root.themeTokens["text.secondary"] || "#A1A1AA"; font.pixelSize: 8 }
                                            }
                                            Rectangle {
                                                width: 112; height: 30; radius: 8
                                                anchors.verticalCenter: parent.verticalCenter
                                                color: "#17161C"
                                                TextInput {
                                                    anchors.fill: parent; anchors.leftMargin: 7; anchors.rightMargin: 7
                                                    verticalAlignment: Text.AlignVCenter
                                                    color: root.themeTokens["text.primary"] || "#F4F4F5"
                                                    font.pixelSize: 8
                                                    text: modelData.name
                                                    onAccepted: root.runCommand(["playlist-rename", modelData.id, text.trim()], "playlist-rename")
                                                }
                                            }
                                            Rectangle {
                                                width: 74; height: 30; radius: 8
                                                anchors.verticalCenter: parent.verticalCenter
                                                color: root.themeTokens["accent.subtle"] || "#29232D"
                                                Text { anchors.centerIn: parent; text: root.selectedPlaylistId === modelData.id ? "SELECTED" : "SELECT"; color: "#DDD5E0"; font.pixelSize: 7; font.bold: true }
                                                MouseArea { anchors.fill: parent; onClicked: root.selectedPlaylistId = modelData.id }
                                            }
                                            Rectangle {
                                                width: 58; height: 30; radius: 8
                                                anchors.verticalCenter: parent.verticalCenter
                                                color: "#3A2529"
                                                Text { anchors.centerIn: parent; text: "DELETE"; color: "#E5B8B8"; font.pixelSize: 7; font.bold: true }
                                                MouseArea { anchors.fill: parent; onClicked: root.runCommand(["playlist-delete", modelData.id], "playlist-delete") }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                        Column {
                            width: parent.width
                            height: 105
                            spacing: 6
                            Text { text: "PLAYLIST ORDER"; color: root.themeTokens["accent.primary"] || "#AC8FAB"; font.pixelSize: 9; font.bold: true; font.letterSpacing: 1.1 }
                            Flickable {
                                width: parent.width
                                height: 80
                                contentWidth: width
                                contentHeight: selectedOrderList.implicitHeight
                                clip: true
                                Column {
                                    id: selectedOrderList
                                    width: parent.width
                                    spacing: 4
                                    Repeater {
                                        model: root.playlistForId(root.selectedPlaylistId) ? root.playlistForId(root.selectedPlaylistId).items : []
                                        delegate: Rectangle {
                                            required property string modelData
                                            required property int index
                                            width: selectedOrderList.width
                                            height: 30
                                            radius: 7
                                            color: root.themeTokens["surface.card"] || "#1B1A20"
                                            Row {
                                                anchors.fill: parent
                                                anchors.leftMargin: 8
                                                anchors.rightMargin: 5
                                                spacing: 5
                                                Text { width: parent.width - 100; anchors.verticalCenter: parent.verticalCenter; text: (index + 1) + ". " + modelData.split("/").pop(); color: root.themeTokens["text.primary"] || "#F4F4F5"; font.pixelSize: 8; elide: Text.ElideMiddle }
                                                Rectangle {
                                                    width: 38; height: 24; anchors.verticalCenter: parent.verticalCenter; radius: 6
                                                    color: "#29232D"
                                                    Text { anchors.centerIn: parent; text: "↑"; color: "#DDD5E0"; font.pixelSize: 11 }
                                                    MouseArea { anchors.fill: parent; enabled: index > 0; onClicked: root.movePlaylistItem(index, -1) }
                                                }
                                                Rectangle {
                                                    width: 38; height: 24; anchors.verticalCenter: parent.verticalCenter; radius: 6
                                                    color: "#29232D"
                                                    Text { anchors.centerIn: parent; text: "↓"; color: "#DDD5E0"; font.pixelSize: 11 }
                                                    MouseArea {
                                                        anchors.fill: parent
                                                        enabled: root.playlistForId(root.selectedPlaylistId) && index < root.playlistForId(root.selectedPlaylistId).items.length - 1
                                                        onClicked: root.movePlaylistItem(index, 1)
                                                    }
                                                }
                                                Rectangle {
                                                    width: 42; height: 24; anchors.verticalCenter: parent.verticalCenter; radius: 6
                                                    color: "#3A2529"
                                                    Text { anchors.centerIn: parent; text: "×"; color: "#E5B8B8"; font.pixelSize: 12 }
                                                    MouseArea { anchors.fill: parent; onClicked: root.removePlaylistItem(index) }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }

                    // SCHEDULE
                    Flickable {
                        visible: root.activeTab === "Schedule"
                        width: parent.width
                        height: parent.height - 70
                        contentWidth: width
                        contentHeight: scheduleColumn.implicitHeight
                        clip: true
                        boundsBehavior: Flickable.StopAtBounds
                        Column {
                            id: scheduleColumn
                            width: parent.width
                            spacing: 16
                        Text { text: "Rotate wallpapers automatically"; color: root.themeTokens["text.primary"] || "#F4F4F5"; font.pixelSize: 15; font.bold: true }
                        Text {
                            text: "The desktop scheduler checks this policy periodically. Rotation is paused unless you enable it."
                            color: root.themeTokens["text.secondary"] || "#A1A1AA"
                            font.pixelSize: 10
                            wrapMode: Text.WordWrap
                        }
                        Text { text: "ROTATION INTERVAL"; color: root.themeTokens["accent.primary"] || "#AC8FAB"; font.pixelSize: 9; font.bold: true; font.letterSpacing: 1.2 }
                        Row {
                            spacing: 8
                            Repeater {
                                model: [1, 6, 12, 24]
                                delegate: Rectangle {
                                    required property int modelData
                                    width: 62; height: 36; radius: 9
                                    color: root.intervalHours === modelData ? "#AC8FAB" : "#24212A"
                                    Text { anchors.centerIn: parent; text: modelData + "h"; color: root.intervalHours === modelData ? "#17141A" : "#DDD5E0"; font.pixelSize: 10; font.bold: true }
                                    MouseArea { anchors.fill: parent; onClicked: root.intervalHours = modelData }
                                }
                            }
                        }
                        Text { text: "PLAYLIST"; color: root.themeTokens["accent.primary"] || "#AC8FAB"; font.pixelSize: 9; font.bold: true; font.letterSpacing: 1.2 }
                        Column {
                            width: parent.width
                            spacing: 6
                            Repeater {
                                model: root.libraryData.playlists || []
                                delegate: Rectangle {
                                    required property var modelData
                                    width: parent.width; height: 38; radius: 9
                                    color: root.selectedPlaylistId === modelData.id ? "#29232D" : "#1B1A20"
                                    border.color: "#38323E"
                                    Text { anchors.left: parent.left; anchors.leftMargin: 12; anchors.verticalCenter: parent.verticalCenter; text: modelData.name + "  ·  " + modelData.items.length + " items"; color: "#E8E4EA"; font.pixelSize: 10 }
                                    MouseArea { anchors.fill: parent; onClicked: root.selectedPlaylistId = modelData.id }
                                }
                            }
                        }
                        Row {
                            spacing: 10
                            Rectangle {
                                width: 150; height: 40; radius: 10
                                color: root.themeTokens["accent.primary"] || "#AC8FAB"
                                Text { anchors.centerIn: parent; text: "ENABLE ROTATION"; color: "#17141A"; font.pixelSize: 9; font.bold: true }
                                MouseArea {
                                    anchors.fill: parent
                                    onClicked: {
                                        if (!root.selectedPlaylistId) { root.statusText = "Create and select a playlist first"; return }
                                        root.runCommand(["schedule-set", "--enabled", "--interval-hours", String(root.intervalHours), "--playlist-id", root.selectedPlaylistId], "schedule-set")
                                    }
                                }
                            }
                            Rectangle {
                                width: 135; height: 40; radius: 10
                                color: "#24212A"
                                Text {
                                    anchors.centerIn: parent
                                    text: root.libraryData.schedule && root.libraryData.schedule.paused ? "RESUME ROTATION" : "PAUSE ROTATION"
                                    color: "#DDD5E0"
                                    font.pixelSize: 9
                                    font.bold: true
                                }
                                MouseArea {
                                    anchors.fill: parent
                                    enabled: root.libraryData.schedule && root.libraryData.schedule.enabled
                                    onClicked: root.runCommand(["schedule-pause", root.libraryData.schedule.paused ? "off" : "on"], "schedule-pause")
                                }
                            }
                            Rectangle {
                                width: 112; height: 40; radius: 10
                                color: "#3A2529"
                                Text { anchors.centerIn: parent; text: "DISABLE"; color: "#E5B8B8"; font.pixelSize: 9; font.bold: true }
                                MouseArea {
                                    anchors.fill: parent
                                    enabled: root.libraryData.schedule && root.libraryData.schedule.enabled
                                    onClicked: root.runCommand(["schedule-set", "--interval-hours", String(root.intervalHours)], "schedule-disable")
                                }
                            }
                        }
                        Text {
                            text: root.libraryData.schedule && root.libraryData.schedule.enabled
                                ? (root.libraryData.schedule.paused ? "Rotation is paused · your playlist and interval are preserved" : "Rotation is enabled · every " + root.libraryData.schedule.intervalHours + " hours")
                                : "Rotation is currently disabled"
                            color: root.libraryData.schedule && root.libraryData.schedule.enabled && !root.libraryData.schedule.paused ? "#8FBFA2" : "#A1A1AA"
                            font.pixelSize: 10
                        }
                        Rectangle { width: parent.width; height: 1; color: root.themeTokens["border.default"] || "#302C36" }
                        Text { text: "QUIET HOURS"; color: root.themeTokens["accent.primary"] || "#AC8FAB"; font.pixelSize: 9; font.bold: true; font.letterSpacing: 1.2 }
                        Text { text: "Pause automatic changes during your chosen local-time window."; color: root.themeTokens["text.secondary"] || "#A1A1AA"; font.pixelSize: 9; wrapMode: Text.WordWrap }
                        Row {
                            spacing: 8
                            Rectangle {
                                width: 100; height: 38; radius: 9
                                color: root.libraryData.schedule && root.libraryData.schedule.quietHours && root.libraryData.schedule.quietHours.enabled ? "#385344" : "#24212A"
                                Text { anchors.centerIn: parent; text: root.libraryData.schedule && root.libraryData.schedule.quietHours && root.libraryData.schedule.quietHours.enabled ? "QUIET ON" : "QUIET OFF"; color: "#E7E1E9"; font.pixelSize: 8; font.bold: true }
                                MouseArea {
                                    anchors.fill: parent
                                    onClicked: {
                                        const quiet = root.libraryData.schedule.quietHours || {start: "22:00", end: "08:00"}
                                        const enabled = !(root.libraryData.schedule.quietHours && root.libraryData.schedule.quietHours.enabled)
                                        root.runCommand(["quiet-hours", enabled ? "--enabled" : "--disabled", "--start", quiet.start, "--end", quiet.end], "quiet-hours")
                                    }
                                }
                            }
                            Rectangle {
                                width: 68; height: 38; radius: 8; color: "#1A191F"
                                TextInput { id: quietStart; anchors.fill: parent; anchors.margins: 5; verticalAlignment: Text.AlignVCenter; horizontalAlignment: Text.AlignHCenter; color: "#DDD5E0"; font.pixelSize: 10; text: (root.libraryData.schedule.quietHours || {}).start || "22:00"; inputMask: "99:99" }
                            }
                            Text { anchors.verticalCenter: parent.verticalCenter; text: "to"; color: root.themeTokens["text.muted"] || "#77727D"; font.pixelSize: 10 }
                            Rectangle {
                                width: 68; height: 38; radius: 8; color: "#1A191F"
                                TextInput { id: quietEnd; anchors.fill: parent; anchors.margins: 5; verticalAlignment: Text.AlignVCenter; horizontalAlignment: Text.AlignHCenter; color: "#DDD5E0"; font.pixelSize: 10; text: (root.libraryData.schedule.quietHours || {}).end || "08:00"; inputMask: "99:99" }
                            }
                            Rectangle {
                                width: 72; height: 38; radius: 8; color: root.themeTokens["accent.subtle"] || "#29232D"
                                Text { anchors.centerIn: parent; text: "SAVE"; color: "#DDD5E0"; font.pixelSize: 8; font.bold: true }
                                MouseArea { anchors.fill: parent; onClicked: root.runCommand(["quiet-hours", root.libraryData.schedule.quietHours && root.libraryData.schedule.quietHours.enabled ? "--enabled" : "--disabled", "--start", quietStart.text, "--end", quietEnd.text], "quiet-hours") }
                            }
                        }
                        Text { text: "Quiet hours use local system time."; color: root.themeTokens["text.muted"] || "#77727D"; font.pixelSize: 9; wrapMode: Text.WordWrap }
                        Rectangle { width: parent.width; height: 1; color: root.themeTokens["border.default"] || "#302C36" }
                        Text { text: "WALLPAPER TRANSITION"; color: root.themeTokens["accent.primary"] || "#AC8FAB"; font.pixelSize: 9; font.bold: true; font.letterSpacing: 1.2 }
                        Row {
                            spacing: 7
                            Repeater {
                                model: ["fade", "wipe", "grow", "left", "right"]
                                delegate: Rectangle {
                                    required property string modelData
                                    width: 58; height: 32; radius: 8
                                    color: root.transitionType === modelData ? "#AC8FAB" : "#24212A"
                                    Text { anchors.centerIn: parent; text: modelData.toUpperCase(); color: root.transitionType === modelData ? "#17141A" : "#DDD5E0"; font.pixelSize: 7; font.bold: true }
                                    MouseArea { anchors.fill: parent; onClicked: root.transitionType = modelData }
                                }
                            }
                        }
                        Row {
                            spacing: 7
                            Text { anchors.verticalCenter: parent.verticalCenter; text: "Duration"; color: root.themeTokens["text.secondary"] || "#A1A1AA"; font.pixelSize: 9 }
                            Repeater {
                                model: [0, 1, 2, 3, 5]
                                delegate: Rectangle {
                                    required property int modelData
                                    width: 34; height: 30; radius: 7
                                    color: root.transitionDuration === modelData ? "#AC8FAB" : "#24212A"
                                    Text { anchors.centerIn: parent; text: modelData + "s"; color: root.transitionDuration === modelData ? "#17141A" : "#DDD5E0"; font.pixelSize: 8 }
                                    MouseArea { anchors.fill: parent; onClicked: root.transitionDuration = modelData }
                                }
                            }
                        }
                        Rectangle {
                            width: 145; height: 36; radius: 9; color: root.themeTokens["accent.subtle"] || "#29232D"
                            Text { anchors.centerIn: parent; text: "SAVE TRANSITION"; color: "#E8E4EA"; font.pixelSize: 8; font.bold: true }
                            MouseArea { anchors.fill: parent; onClicked: root.runCommand(["transition-set", "--type", root.transitionType, "--duration", String(root.transitionDuration)], "transition-set") }
                        }
                    }

                    }

                    // FAVORITES
                    Column {
                        visible: root.activeTab === "Favorites"
                        width: parent.width
                        height: parent.height - 70
                        spacing: 12
                        Text { text: "Keep a shortlist of wallpapers you want to find again."; color: root.themeTokens["text.secondary"] || "#A1A1AA"; font.pixelSize: 10; wrapMode: Text.WordWrap }
                        Rectangle {
                            width: 180; height: 40; radius: 10
                            color: root.themeTokens["accent.primary"] || "#AC8FAB"
                            Text { anchors.centerIn: parent; text: "SAVE CURRENT WALLPAPER"; color: "#17141A"; font.pixelSize: 8; font.bold: true }
                            MouseArea {
                                anchors.fill: parent
                                onClicked: {
                                    if (!root.selectedWallpaper) { root.statusText = "Select a wallpaper first"; return }
                                    root.runCommand(["favorite", root.selectedWallpaper, "on"], "favorite")
                                }
                            }
                        }
                        Flickable {
                            width: parent.width
                            height: parent.height - 105
                            contentWidth: width
                            contentHeight: favoritesList.implicitHeight
                            clip: true
                            Column {
                                id: favoritesList
                                width: parent.width
                                spacing: 7
                                Repeater {
                                    model: root.libraryData.favorites || []
                                    delegate: Rectangle {
                                        required property string modelData
                                        width: favoritesList.width
                                        height: 48
                                        radius: 9
                                        color: root.themeTokens["surface.card"] || "#1B1A20"
                                        Row {
                                            anchors.fill: parent
                                            anchors.margins: 10
                                            spacing: 8
                                            Text {
                                                width: parent.width - 95
                                                anchors.verticalCenter: parent.verticalCenter
                                                text: modelData.split("/").pop()
                                                color: "#E8E4EA"
                                                font.pixelSize: 10
                                                elide: Text.ElideMiddle
                                            }
                                            Rectangle {
                                                width: 78; height: 28; radius: 7
                                                anchors.verticalCenter: parent.verticalCenter
                                                color: root.themeTokens["accent.subtle"] || "#29232D"
                                                Text { anchors.centerIn: parent; text: "REMOVE"; color: "#D49A9A"; font.pixelSize: 8; font.bold: true }
                                                MouseArea { anchors.fill: parent; onClicked: root.runCommand(["favorite", modelData, "off"], "favorite") }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                        Text { visible: (root.libraryData.favorites || []).length === 0; text: "No favorites saved yet."; color: root.themeTokens["text.muted"] || "#77727D"; font.pixelSize: 10 }
                    }

                    // LIBRARY MAINTENANCE
                    Column {
                        visible: root.activeTab === "Maintenance"
                        width: parent.width
                        height: parent.height - 70
                        spacing: 14
                        Text { text: "Library health"; color: root.themeTokens["text.primary"] || "#F4F4F5"; font.pixelSize: 16; font.bold: true }
                        Text {
                            text: "Check collection, playlist, and favorite entries that point to files that are no longer available. Scanning is read-only."
                            color: root.themeTokens["text.secondary"] || "#A1A1AA"; font.pixelSize: 10; wrapMode: Text.WordWrap
                        }
                        Rectangle {
                            width: 190; height: 40; radius: 10; color: root.themeTokens["accent.subtle"] || "#29232D"
                            Text { anchors.centerIn: parent; text: "SCAN FOR MISSING FILES"; color: "#DDD5E0"; font.pixelSize: 8; font.bold: true }
                            MouseArea { anchors.fill: parent; onClicked: root.runCommand(["missing"], "missing") }
                        }
                        Text { text: root.missingItems.length + " missing file references"; color: root.missingItems.length ? "#D6A36C" : "#8FBFA2"; font.pixelSize: 11; font.bold: true }
                        Flickable {
                            width: parent.width
                            height: parent.height - 150
                            contentWidth: width
                            contentHeight: missingList.implicitHeight
                            clip: true
                            Column {
                                id: missingList
                                width: parent.width
                                spacing: 6
                                Repeater {
                                    model: root.missingItems
                                    delegate: Text {
                                        required property var modelData
                                        width: missingList.width
                                        text: modelData.path + "  ·  " + modelData.usedBy.join(", ")
                                        color: "#D6A36C"
                                        font.pixelSize: 9
                                        elide: Text.ElideMiddle
                                    }
                                }
                            }
                        }
                        Rectangle {
                            width: 210; height: 40; radius: 10
                            color: root.missingItems.length ? "#6B3E43" : "#24212A"
                            Text { anchors.centerIn: parent; text: "REMOVE MISSING REFERENCES"; color: "#F4E8E8"; font.pixelSize: 8; font.bold: true }
                            MouseArea {
                                anchors.fill: parent
                                enabled: root.missingItems.length > 0
                                onClicked: root.runCommand(["prune-missing"], "prune-missing")
                            }
                        }
                    }

                    // ONLINE SOURCES
                    Column {
                        visible: root.activeTab === "Online sources"
                        width: parent.width
                        height: parent.height - 70
                        spacing: 14
                        Row {
                            width: parent.width
                            spacing: 10
                            Column {
                                width: parent.width - 140
                                spacing: 4
                                Text { text: "Wallhaven · Safe wallpapers"; color: root.themeTokens["text.primary"] || "#F4F4F5"; font.pixelSize: 14; font.bold: true }
                                Text { text: "Search is restricted to SFW results. Source attribution is retained."; color: root.themeTokens["text.secondary"] || "#A1A1AA"; font.pixelSize: 9; wrapMode: Text.WordWrap }
                            }
                            Rectangle {
                                width: 128; height: 36; radius: 9
                                color: root.libraryData.sources && root.libraryData.sources.wallhaven && root.libraryData.sources.wallhaven.enabled ? "#385344" : "#29232D"
                                Text { anchors.centerIn: parent; text: root.libraryData.sources && root.libraryData.sources.wallhaven && root.libraryData.sources.wallhaven.enabled ? "SOURCE ON" : "ENABLE SOURCE"; color: "#E7E1E9"; font.pixelSize: 8; font.bold: true }
                                MouseArea {
                                    anchors.fill: parent
                                    onClicked: root.runCommand(["source-toggle", "wallhaven", root.libraryData.sources && root.libraryData.sources.wallhaven && root.libraryData.sources.wallhaven.enabled ? "off" : "on"], "source-toggle")
                                }
                            }
                        }
                        Row {
                            width: parent.width
                            spacing: 8
                            Rectangle {
                                width: parent.width - 112
                                height: 40
                                radius: 9
                                color: "#1A191F"
                                border.color: "#38323E"
                                TextInput {
                                    id: onlineSearchField
                                    anchors.fill: parent
                                    anchors.leftMargin: 12
                                    anchors.rightMargin: 12
                                    verticalAlignment: Text.AlignVCenter
                                    color: root.themeTokens["text.primary"] || "#F4F4F5"
                                    font.pixelSize: 11
                                    text: root.onlineQuery
                                    onTextChanged: root.onlineQuery = text
                                    Text { anchors.fill: parent; text: "Search safe wallpapers…"; color: root.themeTokens["text.muted"] || "#77727D"; font: parent.font; verticalAlignment: Text.AlignVCenter; visible: !parent.text && !parent.activeFocus }
                                }
                            }
                            Rectangle {
                                width: 100; height: 40; radius: 9
                                color: root.themeTokens["accent.primary"] || "#AC8FAB"
                                Text { anchors.centerIn: parent; text: "SEARCH"; color: "#17141A"; font.pixelSize: 9; font.bold: true }
                                MouseArea {
                                    anchors.fill: parent
                                    onClicked: {
                                        if (!root.onlineQuery.trim()) return
                                        root.runCommand(["online-search", root.onlineQuery.trim()], "online-search")
                                    }
                                }
                            }
                        }
                        Flickable {
                            width: parent.width
                            height: parent.height - 145
                            contentWidth: width
                            contentHeight: onlineList.implicitHeight
                            clip: true
                            Column {
                                id: onlineList
                                width: parent.width
                                spacing: 8
                                Repeater {
                                    model: root.onlineResults
                                    delegate: Rectangle {
                                        required property var modelData
                                        width: onlineList.width
                                        height: 84
                                        radius: 11
                                        color: root.themeTokens["surface.card"] || "#1B1A20"
                                        border.color: root.themeTokens["border.default"] || "#302C36"
                                        Row {
                                            anchors.fill: parent
                                            anchors.margins: 9
                                            spacing: 10
                                            Rectangle {
                                                width: 92; height: 66; radius: 8; color: "#24212A"; clip: true
                                                Image { anchors.fill: parent; source: modelData.thumbnail; asynchronous: true; fillMode: Image.PreserveAspectCrop }
                                            }
                                            Column {
                                                width: parent.width - 220
                                                anchors.verticalCenter: parent.verticalCenter
                                                spacing: 4
                                                Text { text: modelData.name; color: root.themeTokens["text.primary"] || "#F4F4F5"; font.pixelSize: 10; font.bold: true }
                                                Text { text: modelData.resolution + " · Wallhaven"; color: root.themeTokens["text.secondary"] || "#A1A1AA"; font.pixelSize: 9 }
                                                Text {
                                                    text: "VIEW SOURCE & ATTRIBUTION"
                                                    color: root.themeTokens["accent.primary"] || "#AC8FAB"
                                                    font.pixelSize: 7
                                                    font.bold: true
                                                    MouseArea {
                                                        anchors.fill: parent
                                                        onClicked: Qt.openUrlExternally(modelData.attributionUrl)
                                                    }
                                                }
                                            }
                                            Rectangle {
                                                width: 86; height: 32; radius: 8
                                                anchors.verticalCenter: parent.verticalCenter
                                                color: root.themeTokens["accent.subtle"] || "#29232D"
                                                Text { anchors.centerIn: parent; text: "IMPORT"; color: "#DDD5E0"; font.pixelSize: 8; font.bold: true }
                                                MouseArea {
                                                    anchors.fill: parent
                                                    onClicked: root.runCommand([
                                                        "online-import", modelData.url,
                                                        "--attribution-url", modelData.attributionUrl,
                                                        "--wallhaven-id", modelData.id
                                                    ], "online-import")
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
