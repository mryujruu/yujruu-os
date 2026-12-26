import Quickshell
import Quickshell.Io
import Quickshell.Wayland
import Quickshell.Widgets
import QtQuick
import "."

PanelWindow {
    id: root

    property var themeTokens: ({})

    property var targetScreen: Quickshell.screens.length > 0 ? Quickshell.screens[0] : null
    screen: targetScreen
    implicitWidth: targetScreen ? targetScreen.width : 1280
    implicitHeight: targetScreen ? targetScreen.height : 900
    visible: false
    color: "transparent"
    focusable: true
    exclusiveZone: 0

    anchors {
        top: true
        bottom: true
        left: true
        right: true
    }

    WlrLayershell.layer: WlrLayer.Overlay
    WlrLayershell.keyboardFocus: WlrKeyboardFocus.OnDemand

    readonly property string projectRoot: decodeURIComponent(Qt.resolvedUrl("../../").toString().replace("file://", ""))
    readonly property string scannerPath: decodeURIComponent(Qt.resolvedUrl("../../core/launcher/app_scanner.py").toString().replace("file://", ""))
    readonly property string categoryManagerPath: decodeURIComponent(Qt.resolvedUrl("category_manager.py").toString().replace("file://", ""))
    readonly property string planetsPath: decodeURIComponent(Qt.resolvedUrl("planets.json").toString().replace("file://", ""))
    readonly property string categoryOverridesPath: decodeURIComponent(Qt.resolvedUrl("app_categories.json").toString().replace("file://", ""))

    readonly property color backgroundColor: "#09090B"
    readonly property color sidebarColor: "#101014"
    readonly property color surfaceColor: "#18181D"
    readonly property color raisedColor: "#202027"
    readonly property color textColor: "#F4F4F5"
    readonly property color mutedColor: "#A1A1AA"
    readonly property color accentColor: "#AC8FAB"
    readonly property color borderColor: "#303038"

    property var apps: []
    property var planets: []
    property var categoryOverrides: ({})
    property string selectedCategory: "All"
    property string searchText: ""
    property int selectedIndex: 0
    property bool collectionsOpen: false
    property bool organizerOpen: false
    property string organizerSearch: ""
    property bool closing: false
    property string statusText: "Discovering installed applications…"

    readonly property var visibleApps: {
        const query = searchText.trim().toLowerCase()
        let result = apps.filter(app => {
            const categoryMatches = selectedCategory === "All" || app.planet === selectedCategory
            if (!categoryMatches) return false
            if (!query) return true
            const haystack = [
                app.name || "", app.genericName || "", app.comment || "",
                app.id || "", app.planet || "", ...(app.keywords || [])
            ].join(" ").toLowerCase()
            return haystack.includes(query)
        })
        if (query) {
            result.sort((a, b) => {
                const an = String(a.name || "").toLowerCase()
                const bn = String(b.name || "").toLowerCase()
                const aScore = an === query ? 3 : (an.startsWith(query) ? 2 : (an.includes(query) ? 1 : 0))
                const bScore = bn === query ? 3 : (bn.startsWith(query) ? 2 : (bn.includes(query) ? 1 : 0))
                return bScore - aScore || an.localeCompare(bn)
            })
        }
        return result
    }

    readonly property var selectedApp: selectedIndex >= 0 && selectedIndex < visibleApps.length
        ? visibleApps[selectedIndex] : null

    function categoryCount(name) {
        if (name === "All") return apps.length
        return apps.filter(app => app.planet === name).length
    }

    function iconFor(app) {
        return Quickshell.iconPath(app && app.icon ? app.icon : "application-x-executable",
                                   "application-x-executable")
    }

    function openLauncher() {
        closing = false
        collectionsOpen = false
        organizerOpen = false
        searchText = ""
        searchField.text = ""
        selectedCategory = "All"
        selectedIndex = 0
        visible = true
        Qt.callLater(() => searchField.forceActiveFocus())
    }

    function closeLauncher() {
        if (!visible || closing) return
        closing = true
        closeTimer.restart()
    }

    function toggleLauncher() {
        if (visible) closeLauncher()
        else openLauncher()
    }

    function launchApp(appId) {
        if (!appId) return
        Quickshell.execDetached(["python3", scannerPath, "launch", appId])
        closeLauncher()
    }

    function assignCategory(app, categoryName) {
        if (!app || !categoryName || categoryWriter.running) return
        categoryWriter.command = ["python3", categoryManagerPath, app.id, categoryName]
        categoryWriter.running = true
        statusText = "Saving category…"
    }

    function resetSelection() {
        selectedIndex = Math.max(0, Math.min(selectedIndex, visibleApps.length - 1))
    }

    function back() {
        if (organizerOpen) {
            organizerOpen = false
            return
        }
        if (collectionsOpen) {
            collectionsOpen = false
            return
        }
        if (searchText.length) {
            searchText = ""
            searchField.text = ""
            selectedIndex = 0
            return
        }
        closeLauncher()
    }

    Process {
        id: appScanner
        command: ["python3", root.scannerPath]
        running: true
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    root.apps = JSON.parse(text)
                    root.applyCategoryOverrides()
                    root.statusText = root.apps.length + " applications ready"
                } catch (error) {
                    root.statusText = "Could not read installed applications"
                    console.error("Launcher scanner:", error)
                }
            }
        }
        stderr: StdioCollector {
            onStreamFinished: {
                if (text.trim().length) console.warn("Launcher scanner:", text.trim())
            }
        }
    }

    Process {
        id: planetReader
        command: ["cat", root.planetsPath]
        running: true
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    const data = JSON.parse(text)
                    root.planets = data.planets || []
                } catch (error) {
                    console.error("Launcher categories:", error)
                }
            }
        }
    }

    Process {
        id: categoryReader
        command: ["cat", root.categoryOverridesPath]
        running: true
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    root.categoryOverrides = JSON.parse(text) || ({})
                    root.applyCategoryOverrides()
                } catch (error) {
                    console.warn("Category overrides unavailable:", error)
                }
            }
        }
    }

    function applyCategoryOverrides() {
        if (!apps.length) return
        apps = apps.map(app => {
            const category = categoryOverrides[app.id]
            return category ? Object.assign({}, app, { planet: category }) : app
        })
        resetSelection()
    }

    Process {
        id: categoryWriter
        running: false
        onExited: (exitCode) => {
            if (exitCode === 0) {
                categoryReader.running = false
                Qt.callLater(() => categoryReader.running = true)
                root.statusText = "Category saved"
            } else {
                root.statusText = "Could not save category"
            }
        }
    }

    IpcHandler {
        target: "yujruuLauncher"
        function toggle() { root.toggleLauncher() }
        function open() { root.openLauncher() }
        function close() { root.closeLauncher() }
    }

    Shortcut {
        sequence: "Escape"
        context: Qt.ApplicationShortcut
        onActivated: if (root.visible) root.back()
    }
    Shortcut {
        sequence: "Down"
        context: Qt.ApplicationShortcut
        onActivated: if (root.visible && !root.collectionsOpen && !root.organizerOpen)
            root.selectedIndex = Math.min(root.visibleApps.length - 1, root.selectedIndex + 1)
    }
    Shortcut {
        sequence: "Up"
        context: Qt.ApplicationShortcut
        onActivated: if (root.visible && !root.collectionsOpen && !root.organizerOpen)
            root.selectedIndex = Math.max(0, root.selectedIndex - 1)
    }
    Shortcut {
        sequence: "Return"
        context: Qt.ApplicationShortcut
        onActivated: if (root.visible && !root.collectionsOpen && !root.organizerOpen && root.selectedApp)
            root.launchApp(root.selectedApp.id)
    }
    Shortcut {
        sequence: "/"
        context: Qt.ApplicationShortcut
        onActivated: if (root.visible) searchField.forceActiveFocus()
    }

    Rectangle {
        anchors.fill: parent
        color: "#B8000000"
        opacity: root.closing ? 0 : 1
        Behavior on opacity { NumberAnimation { duration: 150; easing.type: Easing.OutCubic } }
        MouseArea {
            anchors.fill: parent
            onClicked: root.closeLauncher()
        }
    }

    Rectangle {
        id: window
        anchors.centerIn: parent
        width: Math.min(parent.width - 44, 1220)
        height: Math.min(parent.height - 44, 790)
        radius: 28
        color: root.backgroundColor
        border.width: 1
        border.color: "#34313A"
        clip: true
        opacity: root.closing ? 0 : 1
        scale: root.closing ? 0.985 : 1
        Behavior on opacity { NumberAnimation { duration: 170; easing.type: Easing.OutCubic } }
        Behavior on scale { NumberAnimation { duration: 190; easing.type: Easing.OutCubic } }

        Rectangle {
            width: 520
            height: 420
            radius: 210
            x: parent.width - 390
            y: -250
            color: "#33243A"
            opacity: 0.18
        }

        Row {
            anchors.fill: parent
            spacing: 0

            Rectangle {
                id: sidebar
                width: 238
                height: parent.height
                color: root.sidebarColor

                Column {
                    anchors.fill: parent
                    anchors.margins: 22
                    spacing: 0

                    Row {
                        width: parent.width
                        height: 52
                        spacing: 11
                        Rectangle {
                            width: 40
                            height: 40
                            radius: 13
                            color: root.themeTokens["accent.subtle"] || "#29232D"
                            border.color: "#5B4B60"
                            Text {
                                anchors.centerIn: parent
                                text: "Y"
                                color: root.accentColor
                                font.pixelSize: 22
                                font.weight: Font.DemiBold
                            }
                        }
                        Column {
                            anchors.verticalCenter: parent.verticalCenter
                            spacing: 3
                            Text {
                                text: "YUJRUU"
                                color: root.textColor
                                font.pixelSize: 14
                                font.weight: Font.Bold
                                font.letterSpacing: 2.4
                            }
                            Text {
                                text: "APPLICATION SPACE"
                                color: root.mutedColor
                                font.pixelSize: 8
                                font.letterSpacing: 1.5
                            }
                        }
                    }

                    Item { width: 1; height: 28 }

                    Text {
                        text: "LIBRARY"
                        color: root.themeTokens["text.muted"] || "#77727D"
                        font.pixelSize: 9
                        font.bold: true
                        font.letterSpacing: 1.8
                    }

                    Item { width: 1; height: 9 }

                    Rectangle {
                        width: parent.width
                        height: 43
                        radius: 12
                        color: root.selectedCategory === "All" ? "#29232D" : "transparent"
                        border.width: root.selectedCategory === "All" ? 1 : 0
                        border.color: root.themeTokens["border.focus"] || "#514455"
                        Row {
                            anchors.fill: parent
                            anchors.leftMargin: 12
                            anchors.rightMargin: 12
                            spacing: 11
                            Text {
                                anchors.verticalCenter: parent.verticalCenter
                                text: "▦"
                                color: root.selectedCategory === "All" ? root.accentColor : root.mutedColor
                                font.pixelSize: 18
                            }
                            Text {
                                anchors.verticalCenter: parent.verticalCenter
                                text: "All applications"
                                color: root.selectedCategory === "All" ? root.textColor : "#C5C2CA"
                                font.pixelSize: 12
                                font.weight: root.selectedCategory === "All" ? Font.DemiBold : Font.Normal
                            }
                            Item { width: Math.max(0, parent.width - 160); height: 1 }
                            Text {
                                anchors.verticalCenter: parent.verticalCenter
                                text: root.apps.length
                                color: root.mutedColor
                                font.pixelSize: 10
                            }
                        }
                        MouseArea {
                            anchors.fill: parent
                            onClicked: { root.selectedCategory = "All"; root.selectedIndex = 0 }
                        }
                    }

                    Repeater {
                        model: root.planets
                        delegate: Rectangle {
                            required property var modelData
                            width: sidebar.width - 44
                            height: 42
                            radius: 11
                            color: root.selectedCategory === modelData.name ? "#29232D" : "transparent"
                            border.width: root.selectedCategory === modelData.name ? 1 : 0
                            border.color: root.themeTokens["border.focus"] || "#514455"
                            Row {
                                anchors.fill: parent
                                anchors.leftMargin: 12
                                anchors.rightMargin: 12
                                spacing: 11
                                Rectangle {
                                    width: 8
                                    height: 8
                                    radius: 4
                                    anchors.verticalCenter: parent.verticalCenter
                                    color: modelData.color || root.accentColor
                                }
                                Text {
                                    anchors.verticalCenter: parent.verticalCenter
                                    text: modelData.name
                                    color: root.selectedCategory === modelData.name ? root.textColor : "#C5C2CA"
                                    font.pixelSize: 12
                                    font.weight: root.selectedCategory === modelData.name ? Font.DemiBold : Font.Normal
                                }
                                Item { width: Math.max(0, parent.width - 150); height: 1 }
                                Text {
                                    anchors.verticalCenter: parent.verticalCenter
                                    text: root.categoryCount(modelData.name)
                                    color: root.mutedColor
                                    font.pixelSize: 10
                                }
                            }
                            MouseArea {
                                anchors.fill: parent
                                onClicked: { root.selectedCategory = modelData.name; root.selectedIndex = 0 }
                            }
                        }
                    }

                    Item { width: 1; height: 14 }

                    Rectangle {
                        width: parent.width
                        height: 1
                        color: "#29272F"
                    }

                    Item { width: 1; height: 14 }

                    Rectangle {
                        width: parent.width
                        height: 43
                        radius: 12
                        color: root.collectionsOpen ? "#29232D" : "#1C1A21"
                        border.color: "#37313D"
                        Text {
                            anchors.centerIn: parent
                            text: "▤    Your collections"
                            color: root.textColor
                            font.pixelSize: 11
                        }
                        MouseArea {
                            anchors.fill: parent
                            onClicked: root.collectionsOpen = true
                        }
                    }

                    Item { width: 1; height: 8 }

                    Rectangle {
                        width: parent.width
                        height: 43
                        radius: 12
                        color: root.organizerOpen ? "#29232D" : "transparent"
                        border.color: "#37313D"
                        border.width: 1
                        Text {
                            anchors.centerIn: parent
                            text: "✦    Organize apps"
                            color: "#D2C5D5"
                            font.pixelSize: 11
                        }
                        MouseArea {
                            anchors.fill: parent
                            onClicked: { root.organizerOpen = true; root.organizerSearch = "" }
                        }
                    }

                    Item { width: 1; height: 18 }

                    Text {
                        width: parent.width
                        text: root.statusText
                        color: root.themeTokens["text.muted"] || "#77727D"
                        font.pixelSize: 9
                        wrapMode: Text.WordWrap
                    }
                }
            }

            Rectangle {
                width: 1
                height: parent.height
                color: "#25232A"
            }

            Item {
                width: parent.width - sidebar.width - 1
                height: parent.height
                Column {
                    id: content
                    anchors.fill: parent
                    anchors.margins: 30
                    spacing: 20

                Row {
                    width: parent.width
                    height: 44
                    spacing: 12
                    Column {
                        anchors.verticalCenter: parent.verticalCenter
                        spacing: 4
                        Text {
                            text: root.selectedCategory === "All" ? "Your applications" : root.selectedCategory
                            color: root.textColor
                            font.pixelSize: 24
                            font.weight: Font.DemiBold
                        }
                        Text {
                            text: root.visibleApps.length + " apps  ·  Search, explore, and launch"
                            color: root.mutedColor
                            font.pixelSize: 10
                        }
                    }
                    Item { width: Math.max(0, parent.width - 430); height: 1 }
                    Rectangle {
                        width: 250
                        height: 42
                        radius: 13
                        color: "#17171D"
                        border.width: 1
                        border.color: searchField.activeFocus ? "#806A83" : root.borderColor
                        Row {
                            anchors.fill: parent
                            anchors.leftMargin: 12
                            anchors.rightMargin: 10
                            spacing: 8
                            Text {
                                anchors.verticalCenter: parent.verticalCenter
                                text: "⌕"
                                color: root.accentColor
                                font.pixelSize: 22
                            }
                            TextInput {
                                id: searchField
                                width: parent.width - 62
                                anchors.verticalCenter: parent.verticalCenter
                                color: root.textColor
                                font.pixelSize: 12
                                clip: true
                                selectByMouse: true
                                onTextChanged: { root.searchText = text; root.selectedIndex = 0 }
                                Text {
                                    anchors.fill: parent
                                    text: "Search applications…"
                                    color: root.themeTokens["text.muted"] || "#77727D"
                                    font: parent.font
                                    verticalAlignment: Text.AlignVCenter
                                    visible: !parent.text && !parent.activeFocus
                                }
                            }
                            Text {
                                anchors.verticalCenter: parent.verticalCenter
                                text: "⌘"
                                color: root.themeTokens["text.muted"] || "#77727D"
                                font.pixelSize: 11
                            }
                        }
                    }
                }

                Rectangle {
                    width: parent.width
                    height: 1
                    color: "#29272F"
                }

                Row {
                    width: parent.width
                    height: 22
                    spacing: 8
                    Text {
                        text: root.searchText.length ? "SEARCH RESULTS" : "APPLICATIONS"
                        color: "#8E8794"
                        font.pixelSize: 9
                        font.bold: true
                        font.letterSpacing: 1.6
                    }
                    Item { width: Math.max(0, parent.width - 170); height: 1 }
                    Text {
                        text: "RIGHT CLICK TO ORGANIZE"
                        color: "#66616C"
                        font.pixelSize: 8
                        font.letterSpacing: 1
                    }
                }

                Flickable {
                    id: appScroll
                    width: parent.width
                    height: parent.height - 170
                    contentWidth: width
                    contentHeight: appGrid.implicitHeight
                    clip: true
                    boundsBehavior: Flickable.StopAtBounds
                    Grid {
                        id: appGrid
                        width: appScroll.width
                        columns: Math.max(2, Math.floor(width / 178))
                        spacing: 10
                        height: implicitHeight
                        Repeater {
                            model: root.visibleApps
                            delegate: Rectangle {
                                required property var modelData
                                required property int index
                                width: (appGrid.width - (appGrid.columns - 1) * appGrid.spacing) / appGrid.columns
                                height: 76
                                radius: 14
                                color: root.selectedIndex === index ? "#29232D" : (appMouse.containsMouse ? "#222027" : "#17171D")
                                border.width: root.selectedIndex === index ? 1 : 1
                                border.color: root.selectedIndex === index ? "#806A83" : "#29272F"
                                Behavior on color { ColorAnimation { duration: 120 } }

                                Row {
                                    anchors.fill: parent
                                    anchors.margins: 12
                                    spacing: 11
                                    IconImage {
                                        width: 36
                                        height: 36
                                        anchors.verticalCenter: parent.verticalCenter
                                        source: root.iconFor(modelData)
                                    }
                                    Column {
                                        width: parent.width - 52
                                        anchors.verticalCenter: parent.verticalCenter
                                        spacing: 4
                                        Text {
                                            width: parent.width
                                            text: modelData.name || modelData.id
                                            color: root.textColor
                                            font.pixelSize: 11
                                            font.weight: Font.DemiBold
                                            elide: Text.ElideRight
                                        }
                                        Text {
                                            width: parent.width
                                            text: modelData.genericName || modelData.comment || modelData.planet || "Application"
                                            color: root.mutedColor
                                            font.pixelSize: 9
                                            elide: Text.ElideRight
                                        }
                                    }
                                }

                                MouseArea {
                                    id: appMouse
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    acceptedButtons: Qt.LeftButton | Qt.RightButton
                                    onEntered: root.selectedIndex = index
                                    onClicked: {
                                        if (mouse.button === Qt.RightButton) {
                                            root.organizerOpen = true
                                            root.organizerSearch = modelData.name
                                        } else {
                                            root.launchApp(modelData.id)
                                        }
                                    }
                                }
                            }
                        }
                    }

                    Column {
                        anchors.centerIn: parent
                        visible: root.visibleApps.length === 0
                        spacing: 8
                        Text {
                            anchors.horizontalCenter: parent.horizontalCenter
                            text: "No applications found"
                            color: root.textColor
                            font.pixelSize: 16
                            font.weight: Font.DemiBold
                        }
                        Text {
                            anchors.horizontalCenter: parent.horizontalCenter
                            text: "Try another search or category."
                            color: root.mutedColor
                            font.pixelSize: 11
                        }
                    }
                }

                Row {
                    width: parent.width
                    height: 24
                    spacing: 8
                    Text { text: "↑  ↓"; color: root.accentColor; font.pixelSize: 10 }
                    Text { text: "Navigate"; color: root.mutedColor; font.pixelSize: 9 }
                    Item { width: 10; height: 1 }
                    Text { text: "↵"; color: root.accentColor; font.pixelSize: 10 }
                    Text { text: "Launch"; color: root.mutedColor; font.pixelSize: 9 }
                    Item { width: 10; height: 1 }
                    Text { text: "ESC"; color: root.accentColor; font.pixelSize: 10 }
                    Text { text: "Close"; color: root.mutedColor; font.pixelSize: 9 }
                    Item { width: Math.max(0, parent.width - 430); height: 1 }
                    Text { text: "YUJRUU OS  ·  DESKTOP"; color: "#66616C"; font.pixelSize: 8; font.letterSpacing: 1.2 }
                }
                }
            }
        }

        CustomListsPanel {
            anchors.fill: parent
            themeTokens: root.themeTokens
            z: 30
            visible: root.collectionsOpen
            apps: root.apps
            onClosed: root.collectionsOpen = false
        }

        Rectangle {
            anchors.fill: parent
            z: 40
            visible: root.organizerOpen
            color: "#D909090B"

            Rectangle {
                anchors.centerIn: parent
                width: Math.min(parent.width - 50, 850)
                height: Math.min(parent.height - 50, 650)
                radius: 22
                color: "#141318"
                border.color: root.themeTokens["border.focus"] || "#514455"
                border.width: 1

                Column {
                    anchors.fill: parent
                    anchors.margins: 24
                    spacing: 16

                    Row {
                        width: parent.width
                        height: 44
                        Column {
                            spacing: 3
                            Text { text: "ORGANIZE LIBRARY"; color: root.accentColor; font.pixelSize: 9; font.bold: true; font.letterSpacing: 1.8 }
                            Text { text: "Move apps between categories"; color: root.textColor; font.pixelSize: 21; font.weight: Font.DemiBold }
                        }
                        Item { width: Math.max(0, parent.width - 440); height: 1 }
                        Rectangle {
                            width: 84
                            height: 36
                            radius: 10
                            color: root.themeTokens["accent.subtle"] || "#29232D"
                            Text { anchors.centerIn: parent; text: "DONE  ×"; color: root.textColor; font.pixelSize: 10; font.bold: true }
                            MouseArea { anchors.fill: parent; onClicked: root.organizerOpen = false }
                        }
                    }

                    Rectangle {
                        width: parent.width
                        height: 42
                        radius: 11
                        color: "#1D1B22"
                        border.color: "#37313D"
                        TextInput {
                            id: organizerField
                            anchors.fill: parent
                            anchors.leftMargin: 13
                            anchors.rightMargin: 13
                            verticalAlignment: Text.AlignVCenter
                            color: root.textColor
                            font.pixelSize: 12
                            text: root.organizerSearch
                            onTextChanged: root.organizerSearch = text
                            Text {
                                anchors.fill: parent
                                text: "Find an application…"
                                color: root.themeTokens["text.muted"] || "#77727D"
                                font: parent.font
                                verticalAlignment: Text.AlignVCenter
                                visible: !parent.text && !parent.activeFocus
                            }
                        }
                    }

                    Flickable {
                        width: parent.width
                        height: parent.height - 120
                        contentWidth: width
                        contentHeight: organizeColumn.height
                        clip: true
                        Column {
                            id: organizeColumn
                            width: parent.width
                            spacing: 7
                            Repeater {
                                model: root.apps.filter(app => {
                                    const q = root.organizerSearch.trim().toLowerCase()
                                    return !q || [app.name, app.genericName, app.id].join(" ").toLowerCase().includes(q)
                                }).sort((a,b) => String(a.name).localeCompare(String(b.name)))
                                delegate: Rectangle {
                                    required property var modelData
                                    id: organizerAppRow
                                    readonly property var appEntry: modelData
                                    width: organizeColumn.width
                                    height: 66
                                    radius: 11
                                    color: "#1D1B22"
                                    border.color: root.themeTokens["border.default"] || "#302C36"
                                    Row {
                                        anchors.fill: parent
                                        anchors.margins: 10
                                        spacing: 10
                                        IconImage { width: 32; height: 32; anchors.verticalCenter: parent.verticalCenter; source: root.iconFor(organizerAppRow.appEntry) }
                                        Column {
                                            width: 150
                                            anchors.verticalCenter: parent.verticalCenter
                                            spacing: 3
                                            Text { width: parent.width; text: organizerAppRow.appEntry.name || organizerAppRow.appEntry.id; color: root.textColor; font.pixelSize: 10; elide: Text.ElideRight }
                                            Text { width: parent.width; text: organizerAppRow.appEntry.planet || "Other"; color: root.mutedColor; font.pixelSize: 9 }
                                        }
                                        Item { width: Math.max(0, parent.width - 205 - root.planets.length * 66); height: 1 }
                                        Repeater {
                                            model: root.planets
                                            delegate: Rectangle {
                                                required property var modelData
                                                width: 62
                                                height: 30
                                                radius: 8
                                                anchors.verticalCenter: parent.verticalCenter
                                                color: modelData.name === organizerAppRow.appEntry.planet ? "#29232D" : "#24212A"
                                                border.color: modelData.name === appEntry.planet ? root.accentColor : "#393440"
                                                Text {
                                                    anchors.centerIn: parent
                                                    text: modelData.name
                                                    color: "#DDD5E0"
                                                    font.pixelSize: 8
                                                }
                                                MouseArea {
                                                    anchors.fill: parent
                                                    onClicked: root.assignCategory(organizerAppRow.appEntry, modelData.name)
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

    Timer {
        id: closeTimer
        interval: 160
        onTriggered: {
            root.visible = false
            root.closing = false
        }
    }

    onVisibleChanged: {
        if (visible) {
            closing = false
            Qt.callLater(() => searchField.forceActiveFocus())
        }
    }
}
