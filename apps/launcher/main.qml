import Quickshell
import Quickshell.Io
import Quickshell.Wayland
import Quickshell.Widgets
import QtQuick

PanelWindow {
    id: root

    property var targetScreen: Quickshell.screens.length > 0 ? Quickshell.screens[0] : null

    implicitWidth: targetScreen ? targetScreen.width : 1280
    implicitHeight: targetScreen ? targetScreen.height : 900

    visible: true
    color: "#0D0E14"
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

    property string projectRoot: Quickshell.shellDir + "/../.."
    property string scannerPath: projectRoot + "/core/launcher/app_scanner.py"
    property string planetsPath: Quickshell.shellDir + "/planets.json"
    property string categoryOverridesPath: Quickshell.shellDir + "/app_categories.json"
    property string categoryManagerPath: Quickshell.shellDir + "/category_manager.py"

    property var apps: []
    property var planets: []
    property var categoryOverrides: ({})
    property bool categoryManagerOpen: false
    property string managerPlanetId: "development"
    property string managerSearch: ""

    property string design: "cosmic"
    property string selectedPlanetId: "development"
    property string searchText: ""
    property int selectedResultIndex: 0

    property bool planetFocused: false
    property bool settingsOpen: false
    property bool motionEnabled: true
    property bool closing: false

    property real sideMargin: Math.max(20, Math.min(42, width * 0.035))
    property real uiScale: Math.max(0.7, Math.min(1.15, Math.min(width / 1280, height / 900)))

    property var selectedPlanet: {
        for (let i = 0; i < planets.length; i++) {
            if (planets[i].id === selectedPlanetId)
                return planets[i]
        }
        return null
    }

    property var selectedApps: selectedPlanet
    ? apps.filter(app => app.planet === selectedPlanet.name)
    : []

    property var searchResults: {
        let q = searchText.trim().toLowerCase()
        if (!q)
            return []

            return apps.filter(app => {
                let values = [
                    app.name || "",
                    app.genericName || "",
                    app.comment || "",
                    app.id || "",
                    app.planet || "",
                    ...(app.keywords || [])
                ]

                return values.join(" ").toLowerCase().includes(q)
            }).sort((a, b) => {
                let an = (a.name || "").toLowerCase()
                let bn = (b.name || "").toLowerCase()

                return (bn.startsWith(q) ? 1 : 0) -
                (an.startsWith(q) ? 1 : 0) ||
                an.localeCompare(bn)
            })
    }

    function applyCategoryOverrides() {
        if (!apps || apps.length === 0) return
        let changed = false
        let next = apps.map(app => {
            let category = categoryOverrides[app.id]
            if (category && app.planet !== category) {
                changed = true
                return Object.assign({}, app, { planet: category })
            }
            return app
        })
        if (changed) apps = next
    }

    function assignAppToPlanet(app, planet) {
        if (!app || !planet) return
        let next = Object.assign({}, categoryOverrides)
        next[app.id] = planet.name
        categoryOverrides = next
        apps = apps.map(item => item.id === app.id
            ? Object.assign({}, item, { planet: planet.name }) : item)
        Quickshell.execDetached([
            "python3", categoryManagerPath, app.id, planet.name
        ])
    }

    function planetApps(planet) {
        if (!planet)
            return []

            return apps.filter(app => app.planet === planet.name)
    }

    function openLauncher() {
        closing = false
        planetFocused = false
        settingsOpen = false
        searchText = ""
        searchInput.text = ""
        selectedResultIndex = 0
        visible = true

        Qt.callLater(() => searchInput.forceActiveFocus())
    }

    function closeLauncher() {
        if (!visible || closing)
            return

            closing = true
            closeTimer.restart()
    }

    function back() {
        if (categoryManagerOpen) {
            categoryManagerOpen = false
            return
        }

        if (settingsOpen) {
            settingsOpen = false
            return
        }

        if (searchText.length > 0) {
            searchText = ""
            searchInput.text = ""
            selectedResultIndex = 0
            return
        }

        if (planetFocused) {
            planetFocused = false
            return
        }

        closeLauncher()
    }

    function selectPlanet(id) {
        selectedPlanetId = id
        planetFocused = true
    }

    function launchApp(appId) {
        if (!appId)
            return

            Quickshell.execDetached([
                "python3",
                scannerPath,
                "launch",
                appId
            ])

            closeLauncher()
    }

    function appIconPath(app) {
        return Quickshell.iconPath(
            app.icon || "application-x-executable",
            "application-x-executable"
        )
    }

    Timer {
        id: closeTimer
        interval: 210

        onTriggered: {
            root.visible = false
            root.closing = false
        }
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
                    console.log("Launcher loaded", root.apps.length, "apps")
                } catch (e) {
                    console.warn("App scanner error:", e)
                }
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
                    let config = JSON.parse(text)
                    root.planets = config.planets || []
                } catch (e) {
                    console.warn("Planet config error:", e)
                }
            }
        }
    }

    Process {
        id: categoryOverridesReader
        command: ["cat", root.categoryOverridesPath]
        running: true

        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    root.categoryOverrides = JSON.parse(text) || ({})
                    root.applyCategoryOverrides()
                } catch (e) {
                    console.warn("Category overrides unavailable; using automatic categories:", e)
                }
            }
        }
    }

    IpcHandler {
        target: "yujruuLauncher"

        function toggle() {
            root.visible ? root.closeLauncher() : root.openLauncher()
        }

        function open() {
            root.openLauncher()
        }

        function close() {
            root.closeLauncher()
        }
    }

    Shortcut {
        sequence: "Escape"
        context: Qt.ApplicationShortcut
        onActivated: {
            if (root.visible)
                root.back()
        }
    }

    Shortcut {
        sequence: "/"
        context: Qt.ApplicationShortcut
        onActivated: {
            if (root.visible)
                searchInput.forceActiveFocus()
        }
    }

    Shortcut {
        sequence: "Down"
        context: Qt.ApplicationShortcut
        onActivated: {
            if (root.searchResults.length > 0) {
                root.selectedResultIndex = Math.min(
                    root.searchResults.length - 1,
                    root.selectedResultIndex + 1
                )
            }
        }
    }

    Shortcut {
        sequence: "Up"
        context: Qt.ApplicationShortcut
        onActivated: {
            root.selectedResultIndex = Math.max(
                0,
                root.selectedResultIndex - 1
            )
        }
    }

    Shortcut {
        sequence: "Return"
        context: Qt.ApplicationShortcut
        onActivated: {
            if (root.searchResults.length > 0 &&
                root.searchText.length > 0) {
                root.launchApp(
                    root.searchResults[root.selectedResultIndex].id
                )
                }
        }
    }

    Rectangle {
        id: background
        anchors.fill: parent
        color: "#0D0E14"
        opacity: root.closing ? 0 : 1

        Behavior on opacity {
            NumberAnimation {
                duration: 210
                easing.type: Easing.OutCubic
            }
        }

        Canvas {
            id: starfield
            anchors.fill: parent

            onPaint: {
                let ctx = getContext("2d")
                ctx.clearRect(0, 0, width, height)

                // Subtle nebula clouds, drawn once with the starfield.
                const nebulae = [
                    { x: width * 0.20, y: height * 0.28, r: width * 0.25, color: "rgba(91, 62, 158, 0.20)" },
                    { x: width * 0.78, y: height * 0.34, r: width * 0.23, color: "rgba(35, 105, 145, 0.16)" },
                    { x: width * 0.52, y: height * 0.82, r: width * 0.29, color: "rgba(126, 62, 124, 0.13)" }
                ]

                for (let n = 0; n < nebulae.length; n++) {
                    const cloud = nebulae[n]
                    const gradient = ctx.createRadialGradient(
                        cloud.x, cloud.y, 0, cloud.x, cloud.y, cloud.r
                    )
                    gradient.addColorStop(0, cloud.color)
                    gradient.addColorStop(1, "rgba(13, 14, 20, 0)")
                    ctx.fillStyle = gradient
                    ctx.fillRect(cloud.x - cloud.r, cloud.y - cloud.r, cloud.r * 2, cloud.r * 2)
                }

                for (let i = 0; i < 190; i++) {
                    let x = (i * 137.5 + 23) % width
                    let y = (i * 79.3 + 41) % height

                    ctx.beginPath()
                    ctx.arc(
                        x,
                        y,
                        i % 6 === 0 ? 1.45 : 0.75,
                        0,
                        Math.PI * 2
                    )

                    ctx.fillStyle = i % 4 === 0
                    ? "#9189A5"
                    : "#5A5667"

                    ctx.fill()
                }
            }

            onWidthChanged: requestPaint()
            onHeightChanged: requestPaint()
        }

        Column {
            id: mainLayout
            anchors.fill: parent
            anchors.margins: root.sideMargin
            spacing: 13

            Row {
                width: parent.width
                height: 58
                spacing: 12

                Column {
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: 3

                    Text {
                        text: "Y U J R U U   O S"
                        color: "#D6B67A"
                        font.pixelSize: 10
                        font.bold: true
                    }

                    Text {
                        text: root.planetFocused && root.selectedPlanet
                        ? root.selectedPlanet.name
                        : root.design === "cosmic"
                        ? "Cosmic Launcher"
                        : root.design === "focus"
                        ? "Planet Focus"
                        : "Constellation"

                        color: "#F0EDF4"
                        font.pixelSize: 24 * root.uiScale
                        font.weight: Font.Light
                    }
                }

                Item {
                    width: Math.max(0, parent.width - 410)
                    height: 1
                }

                Rectangle {
                    id: settingsButton
                    width: 43
                    height: 43
                    radius: 13
                    color: settingsHover.containsMouse ? "#34303C" : "#1C1B24"
                    border.color: "#393541"
                    anchors.verticalCenter: parent.verticalCenter

                    Text {
                        anchors.centerIn: parent
                        text: "⚙"
                        color: "#D6B67A"
                        font.pixelSize: 20
                    }

                    MouseArea {
                        id: settingsHover
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: root.settingsOpen = !root.settingsOpen
                    }
                }
            }

            Rectangle {
                width: parent.width
                height: 47
                radius: 13
                color: "#191A22"
                border.width: 1
                border.color: searchInput.activeFocus
                ? "#B99A68"
                : "#302F39"

                Row {
                    anchors.fill: parent
                    anchors.leftMargin: 14
                    anchors.rightMargin: 14
                    spacing: 10

                    Text {
                        text: "⌕"
                        color: "#D6B67A"
                        font.pixelSize: 25
                        anchors.verticalCenter: parent.verticalCenter
                    }

                    Item {
                        width: 1
                        height: 1
                    }

                    TextInput {
                        id: searchInput
                        width: parent.width - 55
                        height: parent.height
                        verticalAlignment: TextInput.AlignVCenter
                        color: "#F0EDF4"
                        font.pixelSize: 16
                        selectByMouse: true

                        onTextChanged: {
                            root.searchText = text
                            root.selectedResultIndex = 0
                        }
                    }
                }

                Text {
                    anchors.left: parent.left
                    anchors.leftMargin: 54
                    anchors.verticalCenter: parent.verticalCenter
                    text: "Search applications..."
                    color: "#77727F"
                    font.pixelSize: 13
                    visible: searchInput.text.length === 0

                    MouseArea {
                        anchors.fill: parent
                        onClicked: searchInput.forceActiveFocus()
                    }
                }
            }

            Item {
                id: content
                width: parent.width
                height: parent.height - 58 - 47 - 34 - 26
                clip: true

                // ORIGINAL COSMIC
                Item {
                    id: cosmicView
                    anchors.fill: parent
                    visible: root.design === "cosmic" &&
                    !root.settingsOpen &&
                    root.searchText.length === 0

                    Repeater {
                        model: root.planets

                        delegate: Item {
                            id: cosmicPlanet

                            required property var modelData
                            required property int index

                            property var planetApplications:
                            root.planetApps(modelData)

                            property int ringCount:
                            Math.max(1, Math.ceil(planetApplications.length / 8))

                            property real drift: 0

                            width: (cosmicView.width - 32) / 3
                            height: (cosmicView.height - 24) / 2

                            x: (index % 3) * (width + 16)
                            y: Math.floor(index / 3) * (height + 24)

                            opacity: root.planetFocused &&
                            root.selectedPlanetId !== modelData.id
                            ? 0.12 : 1

                            scale: root.planetFocused &&
                            root.selectedPlanetId === modelData.id
                            ? 1.04 : 1

                            Behavior on opacity {
                                NumberAnimation {
                                    duration: 350
                                    easing.type: Easing.OutCubic
                                }
                            }

                            Behavior on scale {
                                NumberAnimation {
                                    duration: 450
                                    easing.type: Easing.OutBack
                                }
                            }

                            NumberAnimation {
                                target: cosmicPlanet
                                property: "drift"
                                from: 0
                                to: 360
                                duration: 90000
                                loops: Animation.Infinite
                                running: root.motionEnabled &&
                                root.visible &&
                                root.design === "cosmic"
                            }

                            Canvas {
                                anchors.fill: parent

                                onPaint: {
                                    let ctx = getContext("2d")
                                    ctx.clearRect(0, 0, width, height)

                                    let cx = width / 2
                                    let cy = height / 2
                                    let total = cosmicPlanet.planetApplications.length
                                    let rings = Math.max(1, Math.ceil(total / 8))

                                    ctx.lineWidth = 1
                                    ctx.setLineDash([3, 7])

                                    for (let r = 0; r < rings; r++) {
                                        let radius = 68 + r * 40

                                        ctx.beginPath()
                                        ctx.arc(cx, cy, radius, 0, Math.PI * 2)
                                        ctx.strokeStyle = cosmicPlanet.modelData.color || "#B99A68"
                                        ctx.globalAlpha = 0.20 - r * 0.035
                                        ctx.stroke()
                                    }

                                    ctx.setLineDash([])
                                    ctx.globalAlpha = 1
                                }
                            }

                            Repeater {
                                model: cosmicPlanet.planetApplications

                                delegate: Item {
                                    id: orbitalApp

                                    required property var modelData
                                    required property int index

                                    property int ring: Math.floor(index / 8)
                                    property int positionInRing: index % 8
                                    property int appsInRing: Math.min(
                                        8,
                                        cosmicPlanet.planetApplications.length - ring * 8
                                    )

                                    property real angle:
                                    (positionInRing * 360 /
                                    Math.max(1, appsInRing) +
                                    cosmicPlanet.drift +
                                    ring * 15 - 90) * Math.PI / 180

                                    property real orbitRadius: 68 + ring * 40

                                    property bool hovered: false

                                    width: 46
                                    height: 46

                                    x: cosmicPlanet.width / 2 +
                                    Math.cos(angle) * orbitRadius - width / 2

                                    y: cosmicPlanet.height / 2 +
                                    Math.sin(angle) * orbitRadius - height / 2

                                    Rectangle {
                                        anchors.fill: parent
                                        radius: 18
                                        color: orbitalApp.hovered
                                        ? "#403849"
                                        : "#24232D"

                                        border.width: orbitalApp.hovered ? 2 : 1
                                        border.color: cosmicPlanet.modelData.color || "#B99A68"

                                        IconImage {
                                            anchors.centerIn: parent
                                            width: 30
                                            height: 30
                                            source: root.appIconPath(orbitalApp.modelData)
                                        }
                                    }

                                    Rectangle {
                                        visible: orbitalApp.hovered
                                        anchors.top: parent.bottom
                                        anchors.horizontalCenter: parent.horizontalCenter
                                        anchors.topMargin: 5
                                        width: Math.min(190, appName.implicitWidth + 24)
                                        height: 30
                                        radius: 7
                                        color: "#292630"
                                        border.color: "#4C4554"
                                        z: 10

                                        Text {
                                            id: appName
                                            anchors.centerIn: parent
                                            text: orbitalApp.modelData.name
                                            color: "#F0EDF4"
                                            font.pixelSize: 12
                                            elide: Text.ElideRight
                                        }
                                    }

                                    MouseArea {
                                        anchors.fill: parent
                                        hoverEnabled: true
                                        cursorShape: Qt.PointingHandCursor

                                        onEntered: orbitalApp.hovered = true
                                        onExited: orbitalApp.hovered = false
                                        onClicked: root.launchApp(orbitalApp.modelData.id)
                                    }
                                }
                            }

                            Rectangle {
                                width: 148
                                height: 148
                                radius: 74
                                anchors.centerIn: parent
                                color: cosmicPlanet.modelData.color || "#8B9DFF"
                                opacity: 0.10
                            }

                            Rectangle {
                                id: planetCore
                                width: 98
                                height: 98
                                radius: 49
                                anchors.centerIn: parent
                                gradient: Gradient {
                                    GradientStop { position: 0.0; color: Qt.lighter(cosmicPlanet.modelData.color || "#343044", 1.35) }
                                    GradientStop { position: 0.52; color: "#252330" }
                                    GradientStop { position: 1.0; color: "#11121A" }
                                }
                                border.width: 2
                                border.color: cosmicPlanet.modelData.color || "#B99A68"

                                Rectangle {
                                    anchors.fill: parent
                                    anchors.margins: 10
                                    radius: 39
                                    color: "transparent"
                                    border.width: 1
                                    border.color: cosmicPlanet.modelData.color || "#B99A68"
                                    opacity: 0.30
                                }

                                Column {
                                    anchors.centerIn: parent
                                    spacing: 3

                                    Text {
                                        anchors.horizontalCenter: parent.horizontalCenter
                                        text: cosmicPlanet.modelData.name
                                        color: "#F0EDF4"
                                        font.pixelSize: 14
                                        font.bold: true
                                    }

                                    Text {
                                        anchors.horizontalCenter: parent.horizontalCenter
                                        text: cosmicPlanet.planetApplications.length + " APPS"
                                        color: "#A49DAB"
                                        font.pixelSize: 11
                                    }
                                }

                                MouseArea {
                                    anchors.fill: parent
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: root.selectPlanet(cosmicPlanet.modelData.id)
                                }
                            }

                        }
                    }

                    Text {
                        anchors.bottom: parent.bottom
                        anchors.horizontalCenter: parent.horizontalCenter
                        text: "SELECT A PLANET  ·  HOVER OVER AN APP  ·  CLICK TO LAUNCH"
                        color: "#77727F"
                        font.pixelSize: 10
                    }
                }

                // PLANET FOCUS — category rail + spacious application workspace
                Item {
                    id: focusView
                    anchors.fill: parent
                    visible: root.design === "focus" &&
                             !root.settingsOpen &&
                             root.searchText.length === 0

                    Row {
                        anchors.fill: parent
                        spacing: 20

                        Rectangle {
                            id: focusRail
                            width: Math.max(190, Math.min(230, focusView.width * 0.22))
                            height: parent.height
                            radius: 20
                            color: "#171720"
                            border.color: "#302D3A"

                            Column {
                                anchors.fill: parent
                                anchors.margins: 14
                                spacing: 9

                                Text {
                                    text: "PLANETS"
                                    color: "#92899F"
                                    font.pixelSize: 11
                                    font.letterSpacing: 2
                                    font.bold: true
                                }

                                Repeater {
                                    model: root.planets
                                    delegate: Rectangle {
                                        required property var modelData
                                        required property int index
                                        width: parent.width
                                        height: 62
                                        radius: 13
                                        color: root.selectedPlanetId === modelData.id ? "#302B3A" : "#20202A"
                                        border.width: root.selectedPlanetId === modelData.id ? 1 : 0
                                        border.color: modelData.color || "#B99A68"

                                        Row {
                                            anchors.fill: parent
                                            anchors.leftMargin: 12
                                            anchors.rightMargin: 10
                                            spacing: 11

                                            Rectangle {
                                                width: 34
                                                height: 34
                                                radius: 17
                                                anchors.verticalCenter: parent.verticalCenter
                                                color: modelData.color || "#8B9DFF"
                                                opacity: 0.22
                                                border.color: modelData.color || "#8B9DFF"
                                                Text {
                                                    anchors.centerIn: parent
                                                    text: "✦"
                                                    color: modelData.color || "#8B9DFF"
                                                    font.pixelSize: 19
                                                }
                                            }

                                            Column {
                                                anchors.verticalCenter: parent.verticalCenter
                                                spacing: 3
                                                Text {
                                                    text: modelData.name
                                                    color: "#F0EDF4"
                                                    font.pixelSize: 14
                                                    font.weight: Font.Medium
                                                }
                                                Text {
                                                    text: root.planetApps(modelData).length + " applications"
                                                    color: "#928D9A"
                                                    font.pixelSize: 10
                                                }
                                            }
                                        }

                                        MouseArea {
                                            anchors.fill: parent
                                            cursorShape: Qt.PointingHandCursor
                                            onClicked: root.selectedPlanetId = modelData.id
                                        }
                                    }
                                }
                            }
                        }

                        Rectangle {
                            id: focusWorkspace
                            width: parent.width - focusRail.width - 20
                            height: parent.height
                            radius: 20
                            color: "#15151E"
                            border.color: "#302D3A"

                            Column {
                                anchors.fill: parent
                                anchors.margins: 22
                                spacing: 16

                                Row {
                                    width: parent.width
                                    height: 54
                                    spacing: 12

                                    Rectangle {
                                        width: 46
                                        height: 46
                                        radius: 23
                                        anchors.verticalCenter: parent.verticalCenter
                                        color: root.selectedPlanet ? root.selectedPlanet.color : "#8B9DFF"
                                        opacity: 0.22
                                        border.color: root.selectedPlanet ? root.selectedPlanet.color : "#8B9DFF"
                                        Text {
                                            anchors.centerIn: parent
                                            text: "✦"
                                            color: root.selectedPlanet ? root.selectedPlanet.color : "#8B9DFF"
                                            font.pixelSize: 25
                                        }
                                    }

                                    Column {
                                        anchors.verticalCenter: parent.verticalCenter
                                        spacing: 3
                                        Text {
                                            text: root.selectedPlanet ? root.selectedPlanet.name : "Applications"
                                            color: "#F4F0F7"
                                            font.pixelSize: 23
                                            font.weight: Font.Light
                                        }
                                        Text {
                                            text: root.selectedApps.length + " APPLICATIONS AVAILABLE"
                                            color: "#918A9B"
                                            font.pixelSize: 10
                                            font.letterSpacing: 1.5
                                        }
                                    }
                                }

                                Rectangle { width: parent.width; height: 1; color: "#302D3A" }

                                Flickable {
                                    id: focusAppFlick
                                    width: parent.width
                                    height: parent.height - 78
                                    contentWidth: width
                                    contentHeight: focusAppGrid.implicitHeight
                                    clip: true

                                    Grid {
                                        id: focusAppGrid
                                        width: focusAppFlick.width
                                        columns: Math.max(1, Math.floor((width + 14) / 190))
                                        spacing: 14

                                        Repeater {
                                            model: root.selectedApps
                                            delegate: Rectangle {
                                                required property var modelData
                                                width: (focusAppGrid.width - (focusAppGrid.columns - 1) * 14) / focusAppGrid.columns
                                                height: 82
                                                radius: 15
                                                color: focusAppHover.containsMouse ? "#302B3A" : "#20202A"
                                                border.width: 1
                                                border.color: focusAppHover.containsMouse ? (root.selectedPlanet ? root.selectedPlanet.color : "#8B9DFF") : "#34313E"

                                                Row {
                                                    anchors.fill: parent
                                                    anchors.leftMargin: 15
                                                    anchors.rightMargin: 12
                                                    spacing: 13
                                                    IconImage {
                                                        width: 42
                                                        height: 42
                                                        anchors.verticalCenter: parent.verticalCenter
                                                        source: root.appIconPath(modelData)
                                                    }
                                                    Column {
                                                        width: parent.width - 58
                                                        anchors.verticalCenter: parent.verticalCenter
                                                        spacing: 4
                                                        Text {
                                                            width: parent.width
                                                            text: modelData.name || "Application"
                                                            color: "#F0EDF4"
                                                            font.pixelSize: 13
                                                            font.weight: Font.Medium
                                                            elide: Text.ElideRight
                                                        }
                                                        Text {
                                                            width: parent.width
                                                            text: modelData.genericName || modelData.comment || "Open application"
                                                            color: "#928D9A"
                                                            font.pixelSize: 10
                                                            elide: Text.ElideRight
                                                        }
                                                    }
                                                }
                                                MouseArea {
                                                    id: focusAppHover
                                                    anchors.fill: parent
                                                    hoverEnabled: true
                                                    cursorShape: Qt.PointingHandCursor
                                                    onClicked: root.launchApp(modelData.id)
                                                }
                                                Behavior on color { ColorAnimation { duration: 140 } }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }

                // CONSTELLATION — independent, organic star maps per category.
                Item {
                    id: constellationView
                    anchors.fill: parent
                    visible: root.design === "constellation" &&
                             !root.settingsOpen && root.searchText.length === 0

                    Flickable {
                        id: constellationFlick
                        anchors.fill: parent
                        clip: true
                        contentWidth: width
                        contentHeight: Math.max(height,
                            Math.ceil(root.planets.length / (width < 760 ? 1 : 2)) * 402 + 18)

                        Item {
                            id: constellationField
                            width: constellationFlick.width
                            height: constellationFlick.contentHeight

                            Repeater {
                                model: root.planets

                                delegate: Item {
                                    id: constellationGroup
                                    required property var modelData
                                    required property int index

                                    property var groupApps: root.planetApps(modelData)
                                    property bool compact: constellationField.width < 760
                                    property real centerX: width / 2
                                    property real centerY: 224

                                    width: compact ? constellationField.width : (constellationField.width - 18) / 2
                                    height: 384
                                    x: compact ? 0 : (index % 2) * (width + 18)
                                    y: Math.floor(index / (compact ? 1 : 2)) * 402

                                    function starX(i) {
                                        var n = Math.max(1, groupApps.length)
                                        var angle = i * 2.399963229728653
                                        var spread = Math.sqrt((i + 0.7) / n)
                                        var radius = Math.min(width * 0.37, 168)
                                        return centerX + Math.cos(angle) * radius * spread + Math.sin(i * 1.7) * 7
                                    }

                                    function starY(i) {
                                        var n = Math.max(1, groupApps.length)
                                        var angle = i * 2.399963229728653
                                        var spread = Math.sqrt((i + 0.7) / n)
                                        return centerY + Math.sin(angle) * 112 * spread + Math.cos(i * 1.31) * 6
                                    }

                                    Rectangle {
                                        anchors.fill: parent
                                        anchors.margins: 5
                                        radius: 22
                                        color: "#11121B"
                                        border.width: 1
                                        border.color: Qt.darker(constellationGroup.modelData.color || "#B99A68", 2.5)
                                        opacity: 0.96
                                    }

                                    Column {
                                        anchors.top: parent.top
                                        anchors.topMargin: 17
                                        anchors.horizontalCenter: parent.horizontalCenter
                                        spacing: 4
                                        z: 8

                                        Text {
                                            anchors.horizontalCenter: parent.horizontalCenter
                                            text: constellationGroup.modelData.name
                                            color: "#F0EAF4"
                                            font.pixelSize: 16
                                            font.weight: Font.DemiBold
                                        }
                                        Text {
                                            anchors.horizontalCenter: parent.horizontalCenter
                                            text: constellationGroup.groupApps.length + " APPLICATIONS"
                                            color: "#8F8999"
                                            font.pixelSize: 9
                                            font.letterSpacing: 1.8
                                        }
                                    }

                                    Canvas {
                                        id: constellationLines
                                        anchors.fill: parent
                                        onPaint: {
                                            var ctx = getContext("2d")
                                            ctx.clearRect(0, 0, width, height)
                                            var total = constellationGroup.groupApps.length
                                            if (total < 2) return
                                            ctx.lineWidth = 1.05
                                            ctx.lineCap = "round"
                                            ctx.strokeStyle = constellationGroup.modelData.color || "#B99A68"
                                            ctx.globalAlpha = 0.40
                                            ctx.beginPath()
                                            for (var i = 0; i < total; i++) {
                                                var px = constellationGroup.starX(i)
                                                var py = constellationGroup.starY(i)
                                                if (i === 0) ctx.moveTo(px, py)
                                                else ctx.lineTo(px, py)
                                            }
                                            ctx.stroke()
                                            ctx.globalAlpha = 0.16
                                            for (var j = 0; j < total - 3; j += 3) {
                                                ctx.beginPath()
                                                ctx.moveTo(constellationGroup.starX(j), constellationGroup.starY(j))
                                                ctx.lineTo(constellationGroup.starX(j + 3), constellationGroup.starY(j + 3))
                                                ctx.stroke()
                                            }
                                            ctx.globalAlpha = 1
                                        }
                                        Component.onCompleted: requestPaint()
                                        Connections {
                                            target: constellationGroup
                                            function onGroupAppsChanged() { constellationLines.requestPaint() }
                                        }
                                    }

                                    Repeater {
                                        model: constellationGroup.groupApps
                                        delegate: Item {
                                            id: constellationStar
                                            required property var modelData
                                            required property int index
                                            property bool hovered: false
                                            width: 66
                                            height: 66
                                            x: constellationGroup.starX(index) - width / 2
                                            y: constellationGroup.starY(index) - height / 2
                                            z: hovered ? 30 : 3

                                            Rectangle {
                                                anchors.centerIn: parent
                                                width: constellationStar.hovered ? 76 : 62
                                                height: width
                                                radius: width / 2
                                                color: constellationGroup.modelData.color || "#B99A68"
                                                opacity: constellationStar.hovered ? 0.22 : 0.075
                                                Behavior on opacity { NumberAnimation { duration: 150 } }
                                                Behavior on width { NumberAnimation { duration: 150 } }
                                            }
                                            Rectangle {
                                                anchors.centerIn: parent
                                                width: constellationStar.hovered ? 46 : 42
                                                height: width
                                                radius: width / 2
                                                color: constellationStar.hovered ? "#393342" : "#20212B"
                                                border.width: constellationStar.hovered ? 2 : 1
                                                border.color: constellationGroup.modelData.color || "#B99A68"
                                                IconImage {
                                                    anchors.centerIn: parent
                                                    width: 29
                                                    height: 29
                                                    source: root.appIconPath(constellationStar.modelData)
                                                }
                                            }
                                            Rectangle {
                                                anchors.top: parent.bottom
                                                anchors.horizontalCenter: parent.horizontalCenter
                                                anchors.topMargin: 3
                                                width: Math.min(150, starName.implicitWidth + 16)
                                                height: 23
                                                radius: 7
                                                color: "#1C1C27"
                                                border.color: "#393442"
                                                Text {
                                                    id: starName
                                                    anchors.centerIn: parent
                                                    width: parent.width - 10
                                                    text: constellationStar.modelData.name || "Application"
                                                    color: "#E9E4EE"
                                                    font.pixelSize: 10
                                                    horizontalAlignment: Text.AlignHCenter
                                                    elide: Text.ElideRight
                                                }
                                            }
                                            MouseArea {
                                                anchors.fill: parent
                                                hoverEnabled: true
                                                cursorShape: Qt.PointingHandCursor
                                                onEntered: constellationStar.hovered = true
                                                onExited: constellationStar.hovered = false
                                                onClicked: root.launchApp(constellationStar.modelData.id)
                                            }
                                        }
                                    }

                                    Rectangle {
                                        x: constellationGroup.centerX - 3
                                        y: constellationGroup.centerY - 3
                                        width: 6
                                        height: 6
                                        radius: 3
                                        color: constellationGroup.modelData.color || "#B99A68"
                                        opacity: 0.85
                                    }
                                }
                            }
                        }
                    }

                    Text {
                        anchors.bottom: parent.bottom
                        anchors.horizontalCenter: parent.horizontalCenter
                        text: "CONSTELLATIONS  ·  SELECT A STAR TO LAUNCH"
                        color: "#77727F"
                        font.pixelSize: 9
                        z: 30
                    }
                }

                // SEARCH RESULTS
                Rectangle {
                    anchors.fill: parent
                    visible: root.searchText.trim().length > 0
                    color: "#0D0E14"
                    z: 10

                    Column {
                        anchors.fill: parent
                        spacing: 10

                        Text {
                            text: "APPLICATIONS  ·  " + root.searchResults.length
                            color: "#D6B67A"
                            font.pixelSize: 11
                        }

                        Flickable {
                            width: parent.width
                            height: parent.height - 25
                            contentWidth: width
                            contentHeight: searchResultsColumn.implicitHeight
                            clip: true

                            Column {
                                id: searchResultsColumn
                                width: parent.width
                                spacing: 7

                                Repeater {
                                    model: root.searchResults

                                    delegate: Rectangle {
                                        required property var modelData
                                        required property int index

                                        width: searchResultsColumn.width
                                        height: 58
                                        radius: 12

                                        color: index === root.selectedResultIndex
                                        ? "#302B38"
                                        : "#1D1B24"

                                        border.color: index === root.selectedResultIndex
                                        ? "#D6B67A"
                                        : "#35313C"

                                        Row {
                                            anchors.fill: parent
                                            anchors.leftMargin: 12
                                            anchors.rightMargin: 12
                                            spacing: 12

                                            IconImage {
                                                width: 34
                                                height: 34
                                                anchors.verticalCenter: parent.verticalCenter
                                                source: root.appIconPath(modelData)
                                            }

                                            Column {
                                                anchors.verticalCenter: parent.verticalCenter
                                                spacing: 3

                                                Text {
                                                    text: modelData.name
                                                    color: "#F0EDF4"
                                                    font.pixelSize: 12
                                                }

                                                Text {
                                                    text: modelData.planet || ""
                                                    color: "#89838F"
                                                    font.pixelSize: 9
                                                }
                                            }
                                        }

                                        MouseArea {
                                            anchors.fill: parent
                                            hoverEnabled: true
                                            cursorShape: Qt.PointingHandCursor
                                            onEntered: root.selectedResultIndex = index
                                            onClicked: root.launchApp(modelData.id)
                                        }
                                    }
                                }
                            }
                        }
                    }
                }

                // SETTINGS
                Rectangle {
                    anchors.fill: parent
                    visible: root.settingsOpen
                    color: "#0D0E14"
                    z: 20

                    Flickable {
                        anchors.fill: parent
                        contentWidth: width
                        contentHeight: settingsColumn.implicitHeight
                        clip: true

                        Column {
                            id: settingsColumn
                            width: Math.min(600, parent.width - 30)
                            anchors.horizontalCenter: parent.horizontalCenter
                            spacing: 16

                            Text {
                                text: "LAUNCHER SETTINGS"
                                color: "#D6B67A"
                                font.pixelSize: 11
                                font.bold: true
                            }

                            Text {
                                text: "Choose your universe"
                                color: "#F0EDF4"
                                font.pixelSize: 25
                                font.weight: Font.Light
                            }

                            Repeater {
                                model: [
                                    {
                                        id: "cosmic",
                                        name: "Original Cosmic",
                                        description: "Planets, orbital paths and app moons"
                                    },
                                    {
                                        id: "focus",
                                        name: "Planet Focus",
                                        description: "Focused planets with a clean app grid"
                                    },
                                    {
                                        id: "constellation",
                                        name: "Constellation",
                                        description: "Connected application groups"
                                    }
                                ]

                                delegate: Rectangle {
                                    required property var modelData

                                    width: settingsColumn.width
                                    height: 78
                                    radius: 14

                                    color: root.design === modelData.id
                                    ? "#302B38"
                                    : "#1B1A23"

                                    border.width: 1
                                    border.color: root.design === modelData.id
                                    ? "#D6B67A"
                                    : "#393541"

                                    Column {
                                        anchors.left: parent.left
                                        anchors.leftMargin: 16
                                        anchors.verticalCenter: parent.verticalCenter
                                        spacing: 5

                                        Text {
                                            text: modelData.name
                                            color: "#F0EDF4"
                                            font.pixelSize: 14
                                        }

                                        Text {
                                            text: modelData.description
                                            color: "#9993A0"
                                            font.pixelSize: 10
                                        }
                                    }

                                    Text {
                                        anchors.right: parent.right
                                        anchors.rightMargin: 17
                                        anchors.verticalCenter: parent.verticalCenter
                                        text: root.design === modelData.id ? "✓" : ""
                                        color: "#D6B67A"
                                        font.pixelSize: 20
                                    }

                                    MouseArea {
                                        anchors.fill: parent
                                        cursorShape: Qt.PointingHandCursor

                                        onClicked: {
                                            root.design = modelData.id
                                            root.planetFocused = false
                                            root.settingsOpen = false
                                        }
                                    }
                                }
                            }

                            Rectangle {
                                width: settingsColumn.width
                                height: 60
                                radius: 13
                                color: "#1B1A23"
                                border.color: "#393541"

                                Row {
                                    anchors.fill: parent
                                    anchors.leftMargin: 16
                                    anchors.rightMargin: 16
                                    spacing: 12

                                    Column {
                                        y: (parent.height - height) / 2
                                        spacing: 4

                                        Text {
                                            text: "Orbital motion"
                                            color: "#F0EDF4"
                                            font.pixelSize: 13
                                        }

                                        Text {
                                            text: "Slow movement around planets"
                                            color: "#89838F"
                                            font.pixelSize: 9
                                        }
                                    }

                                    Item {
                                        width: Math.max(0, parent.width - 180)
                                        height: 1
                                    }

                                    Rectangle {
                                        width: 48
                                        height: 26
                                        radius: 13
                                        y: (parent.height - height) / 2
                                        color: root.motionEnabled ? "#A88A5B" : "#393541"

                                        Rectangle {
                                            width: 20
                                            height: 20
                                            radius: 10
                                            anchors.verticalCenter: parent.verticalCenter
                                            x: root.motionEnabled ? 25 : 3
                                            color: "#F7F1E6"

                                            Behavior on x {
                                                NumberAnimation { duration: 150 }
                                            }
                                        }
                                    }

                                    MouseArea {
                                        anchors.fill: parent
                                        cursorShape: Qt.PointingHandCursor
                                        onClicked: root.motionEnabled = !root.motionEnabled
                                    }
                                }
                            }

                            Rectangle {
                                width: settingsColumn.width
                                height: 58
                                radius: 13
                                color: "#292431"
                                border.color: "#8E76A8"

                                Row {
                                    anchors.fill: parent
                                    anchors.leftMargin: 17
                                    anchors.rightMargin: 17
                                    spacing: 12

                                    Text {
                                        text: "✦"
                                        color: "#D6B67A"
                                        font.pixelSize: 22
                                        anchors.verticalCenter: parent.verticalCenter
                                    }

                                    Column {
                                        anchors.verticalCenter: parent.verticalCenter
                                        spacing: 3
                                        Text { text: "Manage app categories"; color: "#F0EDF4"; font.pixelSize: 14; font.bold: true }
                                        Text { text: "Move apps between planets from the launcher"; color: "#A59CAB"; font.pixelSize: 10 }
                                    }
                                }

                                MouseArea {
                                    anchors.fill: parent
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: {
                                        root.managerSearch = ""
                                        root.categoryManagerOpen = true
                                    }
                                }
                            }

                            Text {
                                text: "ESC  ·  BACK"
                                color: "#89838F"
                                font.pixelSize: 10
                            }
                        }
                    }
                }
            }

            Rectangle {
                width: parent.width
                height: 34
                radius: 9
                color: "#19191F"
                border.color: "#302E37"

                Text {
                    anchors.centerIn: parent

                    text: root.settingsOpen
                    ? "CHOOSE YOUR LAUNCHER DESIGN"
                    : root.searchText.length > 0
                    ? "↑ ↓ NAVIGATE  ·  ENTER LAUNCH"
                    : " / SEARCH  ·  ESC BACK / CLOSE"

                    color: "#85818D"
                    font.pixelSize: 9
                }
            }
        }
    }

    // CATEGORY MANAGER — edit app-to-planet assignments without leaving the launcher.
    Rectangle {
        id: categoryManagerOverlay
        anchors.fill: parent
        z: 100
        visible: root.categoryManagerOpen
        color: "#E80B0C14"

        Rectangle {
            anchors.centerIn: parent
            width: Math.min(parent.width - 36, 1040)
            height: Math.min(parent.height - 36, 760)
            radius: 24
            color: "#171720"
            border.width: 1
            border.color: "#51445E"

            Column {
                anchors.fill: parent
                anchors.margins: 24
                spacing: 16

                Row {
                    width: parent.width
                    height: 54
                    spacing: 12
                    Column {
                        anchors.verticalCenter: parent.verticalCenter
                        spacing: 3
                        Text { text: "CATEGORY CONTROL"; color: "#D6B67A"; font.pixelSize: 10; font.bold: true; font.letterSpacing: 2 }
                        Text { text: "Organize your applications"; color: "#F0EDF4"; font.pixelSize: 24; font.weight: Font.Light }
                    }
                    Item { width: Math.max(0, parent.width - 300); height: 1 }
                    Rectangle {
                        width: 92; height: 38; radius: 11
                        color: "#292631"; border.color: "#51485A"
                        anchors.verticalCenter: parent.verticalCenter
                        Text { anchors.centerIn: parent; text: "DONE  ✕"; color: "#E8DFEA"; font.pixelSize: 11; font.bold: true }
                        MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: root.categoryManagerOpen = false }
                    }
                }

                Text {
                    text: "Choose a planet, then add or remove applications. Changes are saved automatically."
                    color: "#A49DAB"
                    font.pixelSize: 12
                    wrapMode: Text.WordWrap
                }

                Row {
                    width: parent.width
                    height: 46
                    spacing: 8
                    Repeater {
                        model: root.planets
                        delegate: Rectangle {
                            required property var modelData
                            width: Math.max(92, (parent.width - (root.planets.length - 1) * 8) / Math.max(1, root.planets.length))
                            height: 42
                            radius: 11
                            color: root.managerPlanetId === modelData.id ? "#393044" : "#22212B"
                            border.width: root.managerPlanetId === modelData.id ? 1.4 : 1
                            border.color: root.managerPlanetId === modelData.id ? (modelData.color || "#B99A68") : "#393541"
                            Row {
                                anchors.centerIn: parent
                                spacing: 6
                                Rectangle { width: 7; height: 7; radius: 4; color: modelData.color || "#B99A68"; anchors.verticalCenter: parent.verticalCenter }
                                Text { text: modelData.name; color: "#F0EDF4"; font.pixelSize: 11; anchors.verticalCenter: parent.verticalCenter }
                            }
                            MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: root.managerPlanetId = modelData.id }
                        }
                    }
                }

                Rectangle {
                    width: parent.width
                    height: 44
                    radius: 11
                    color: "#22212B"
                    border.color: "#3A3544"
                    Row {
                        anchors.fill: parent
                        anchors.leftMargin: 12
                        spacing: 9
                        Text { text: "⌕"; color: "#D6B67A"; font.pixelSize: 22; anchors.verticalCenter: parent.verticalCenter }
                        TextInput {
                            id: managerSearchInput
                            width: parent.width - 40
                            anchors.verticalCenter: parent.verticalCenter
                            color: "#F0EDF4"
                            font.pixelSize: 13
                            clip: true
                            selectByMouse: true
                            text: root.managerSearch
                            onTextChanged: root.managerSearch = text
                            Text { anchors.fill: parent; text: "Search installed applications…"; color: "#77717F"; font: parent.font; visible: !parent.text && !parent.activeFocus }
                        }
                    }
                }

                Row {
                    width: parent.width
                    height: 24
                    Text { text: "APPLICATION"; color: "#807989"; font.pixelSize: 9; font.bold: true; font.letterSpacing: 1 }
                    Item { width: Math.max(0, parent.width - 220); height: 1 }
                    Text { text: "CURRENT CATEGORY"; color: "#807989"; font.pixelSize: 9; font.bold: true; font.letterSpacing: 1 }
                }

                Flickable {
                    width: parent.width
                    height: Math.max(100, parent.height - 260)
                    contentWidth: width
                    contentHeight: appManagerList.implicitHeight
                    clip: true

                    Column {
                        id: appManagerList
                        width: parent.width
                        spacing: 7

                        Repeater {
                            model: root.apps.filter(app => {
                                let q = root.managerSearch.trim().toLowerCase()
                                return !q || (app.name || "").toLowerCase().includes(q) || (app.genericName || "").toLowerCase().includes(q)
                            }).sort((a, b) => (a.name || "").localeCompare(b.name || ""))

                            delegate: Rectangle {
                                required property var modelData
                                width: appManagerList.width
                                height: 58
                                radius: 11
                                color: "#201F29"
                                border.color: "#34313D"

                                Row {
                                    anchors.fill: parent
                                    anchors.leftMargin: 12
                                    anchors.rightMargin: 12
                                    spacing: 10

                                    IconImage {
                                        width: 30; height: 30
                                        anchors.verticalCenter: parent.verticalCenter
                                        source: root.appIconPath(modelData)
                                    }

                                    Column {
                                        width: Math.max(100, parent.width - 310)
                                        anchors.verticalCenter: parent.verticalCenter
                                        spacing: 3
                                        Text { width: parent.width; text: modelData.name; color: "#F0EDF4"; font.pixelSize: 12; elide: Text.ElideRight }
                                        Text { width: parent.width; text: modelData.genericName || modelData.comment || modelData.id; color: "#898391"; font.pixelSize: 9; elide: Text.ElideRight }
                                    }

                                    Item { width: Math.max(0, parent.width - 420); height: 1 }

                                    Text {
                                        width: 110
                                        anchors.verticalCenter: parent.verticalCenter
                                        text: modelData.planet || "Other"
                                        color: "#B6AFC0"
                                        font.pixelSize: 10
                                        elide: Text.ElideRight
                                    }

                                    Rectangle {
                                        width: 94; height: 32; radius: 9
                                        anchors.verticalCenter: parent.verticalCenter
                                        color: modelData.planet === (root.planets.find(p => p.id === root.managerPlanetId) || {}).name ? "#392D3B" : "#2B2934"
                                        border.color: modelData.planet === (root.planets.find(p => p.id === root.managerPlanetId) || {}).name ? "#C28A9B" : "#514A59"
                                        Text {
                                            anchors.centerIn: parent
                                            text: modelData.planet === (root.planets.find(p => p.id === root.managerPlanetId) || {}).name ? "REMOVE" : "ADD HERE"
                                            color: "#F0E7EF"
                                            font.pixelSize: 9
                                            font.bold: true
                                        }
                                        MouseArea {
                                            anchors.fill: parent
                                            cursorShape: Qt.PointingHandCursor
                                            onClicked: {
                                                let target = root.planets.find(p => p.id === root.managerPlanetId)
                                                if (!target) return
                                                if (modelData.planet === target.name) {
                                                    let other = root.planets.find(p => p.id === "other") || root.planets[root.planets.length - 1]
                                                    if (other) root.assignAppToPlanet(modelData, other)
                                                } else {
                                                    root.assignAppToPlanet(modelData, target)
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }

                Text {
                    text: "Removing an app sends it to Other. Moving an app to a new planet removes it from its previous one."
                    color: "#77717F"
                    font.pixelSize: 10
                    wrapMode: Text.WordWrap
                }
            }
        }
    }
}
