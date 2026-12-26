
import Quickshell
import QtQuick
import Qt5Compat.GraphicalEffects
import Quickshell.Io

PanelWindow {
    id: root

    property var targetScreen: Quickshell.screens.length > 0 ? Quickshell.screens[0] : null
    screen: targetScreen

    anchors {
        left: true
        right: true
        bottom: true
    }

    height: 460
    color: "transparent"
    exclusionMode: ExclusionMode.Ignore
    mask: Region {
        Region { item: dockSurface }
        Region {
            x: previewCard.x
            y: previewCard.y
            width: previewCard.width
            height: previewCard.visible ? previewCard.height : 0
        }
        Region {
            x: powerMenu.x
            y: powerMenu.y
            width: powerMenu.width
            height: powerMenu.visible ? powerMenu.height : 0
        }
    }

    property var windowService: null
    property var themeTokens: ({})
    readonly property var runningWindows: root.windowService ? root.windowService.windows : []
    signal settingsRequested()

    property string homeDirectory: String(Quickshell.env("HOME") || "")
    property string requestedConfigHome: String(Quickshell.env("XDG_CONFIG_HOME") || "")
    property string requestedCacheHome: String(Quickshell.env("XDG_CACHE_HOME") || "")
    property string configHome: root.requestedConfigHome.startsWith("/") ? root.requestedConfigHome : (root.homeDirectory + "/.config")
    property string cacheHome: root.requestedCacheHome.startsWith("/") ? root.requestedCacheHome : (root.homeDirectory + "/.cache")
    property string previewDirectory: root.cacheHome + "/yujruu-os/dock-previews"

    function projectFile(relativePath) {
        return decodeURIComponent(Qt.resolvedUrl(relativePath).toString().replace("file://", ""))
    }

    property bool powerMenuOpen: false
    property string selectedAction: ""

    // Window Preview
    property string previewAppClass: ""
    property string previewSelectedAddress: ""
    property bool previewVisible: false
    property bool iconHovering: false
    property bool cardHovering: false
    property int previewImageRevision: 0

    // Appearance
    property bool isLight: false
    property color accentColor: "#91a9ff"
    property real transparency: 0.95
    property real blurAmount: 20

    // Chromatic Engine
    property var chromaticPalette: ({})
    property bool chromaticEnabled: false

    property color effectiveAccentColor:
    root.themeTokens["accent.primary"] || (
        !isLight && chromaticEnabled && chromaticPalette.accent
        ? chromaticPalette.accent
        : accentColor
    )

    property color dockBackground:
    root.themeTokens["surface.card"]
    ? Qt.rgba(Qt.color(root.themeTokens["surface.card"]).r,
              Qt.color(root.themeTokens["surface.card"]).g,
              Qt.color(root.themeTokens["surface.card"]).b,
              transparency * 0.92)
    : !isLight && chromaticEnabled && chromaticPalette.surface
    ? Qt.rgba(Qt.color(chromaticPalette.surface).r, Qt.color(chromaticPalette.surface).g, Qt.color(chromaticPalette.surface).b, transparency * 0.92)
    : isLight ? Qt.rgba(1, 1, 1, transparency * 0.92) : Qt.rgba(0.067, 0.09, 0.13, transparency * 0.92)

    property color iconColor:
    root.themeTokens["text.primary"] || (
        !isLight && chromaticEnabled && chromaticPalette.text
        ? chromaticPalette.text
        : isLight ? "#263044" : "#e8edfa"
    )

    property color borderColor:
    root.themeTokens["border.default"] || (
        isLight ? "#30000000" : Qt.rgba(iconColor.r, iconColor.g, iconColor.b, 0.20)
    )

    // --------------------------------------------------
    // HELPERS
    // --------------------------------------------------

    function accessibleLabel(item) {
        if (!item) return "Dock action"
        if (typeof item.text === "string" && /[A-Za-z]/.test(item.text)) return item.text.trim()
        const children = item.children || []
        for (let i = 0; i < children.length; i++) {
            const label = root.accessibleLabel(children[i])
            if (label !== "Dock action") return label
        }
        return "Dock action"
    }

    function safeAddress(address) {
        return String(address).replace(/[^a-zA-Z0-9_-]/g, "_")
    }

    function previewImage(address) {
        const directoryUrl = encodeURI(previewDirectory).replace(/#/g, "%23").replace(/\?/g, "%3F")
        return "file://" + directoryUrl + "/" + safeAddress(address) + ".png?rev=" + previewImageRevision
    }

    function getAppIcon(appClass) {
        var name = String(appClass || "").toLowerCase()

        if (name.includes("brave"))
            return "brave-browser-nightly.svg"

            if (name.includes("firefox"))
                return "firefox.svg"

                if (name.includes("discord"))
                    return "discord.svg"

                    if (name.includes("spotify"))
                        return "spotify-client.svg"

                        if (name.includes("foot") || name.includes("kitty"))
                            return "foot.svg"

                            if (name.includes("thunar"))
                                return "thunar.svg"

                                if (name.includes("dolphin"))
                                    return "files.svg"

                                    if (name.includes("kate"))
                                        return "settings.svg"

                                        if (name.includes("settings"))
                                            return "settings.svg"

                                            return "home.svg"
    }

    function getRunningApps() {
        var apps = []

        for (var i = 0; i < runningWindows.length; i++) {
            var win = runningWindows[i]
            var found = -1

            for (var j = 0; j < apps.length; j++) {
                if (apps[j].class === win.class) {
                    found = j
                    break
                }
            }

            if (found === -1) {
                apps.push({
                    class: win.class,
                    address: win.address,
                    icon: getAppIcon(win.class),
                          focusHistoryID: win.focusHistoryID,
                          windowCount: 1,
                          windows: [win]
                })
            } else {
                apps[found].windowCount++
                apps[found].windows.push(win)

                if (win.focusHistoryID < apps[found].focusHistoryID) {
                    apps[found].address = win.address
                    apps[found].focusHistoryID = win.focusHistoryID
                }
            }
        }

        apps.sort(function(a, b) {
            return a.focusHistoryID - b.focusHistoryID
        })

        return apps
    }

    function getPreviewWindows() {
        var windows = []

        for (var i = 0; i < runningWindows.length; i++) {
            if (runningWindows[i].class === previewAppClass)
                windows.push(runningWindows[i])
        }

        windows.sort(function(a, b) {
            return a.focusHistoryID - b.focusHistoryID
        })

        return windows
    }

    function focusWindow(address) {
        if (!address)
            return

            Quickshell.execDetached([
                "hyprctl",
                "dispatch",
                "focuswindow",
                "address:" + address
            ])
    }

    function updatePreviewHover() {
        if (iconHovering || cardHovering) {
            hidePreviewTimer.stop()
        } else {
            showPreviewTimer.stop()
            hidePreviewTimer.restart()
        }
    }

    function openPreview(appClass, address) {
        powerMenuOpen = false

        previewAppClass = appClass
        previewSelectedAddress = address
        iconHovering = true

        showPreviewTimer.restart()
        updatePreviewHover()
    }

    function switchPreviewWindow(direction) {
        var windows = getPreviewWindows()

        if (windows.length < 2)
            return

            var currentIndex = -1

            for (var i = 0; i < windows.length; i++) {
                if (windows[i].address === previewSelectedAddress) {
                    currentIndex = i
                    break
                }
            }

            if (currentIndex === -1)
                currentIndex = 0

                if (direction > 0) {
                    currentIndex = (currentIndex + 1) % windows.length
                } else {
                    currentIndex = (currentIndex - 1 + windows.length) % windows.length
                }

                previewSelectedAddress = windows[currentIndex].address
                focusWindow(previewSelectedAddress)
    }

    function executePowerAction() {
        switch (selectedAction) {
            case "sleep":
                Quickshell.execDetached(["systemctl", "suspend"])
                break

            case "restart":
                Quickshell.execDetached(["systemctl", "reboot"])
                break

            case "shutdown":
                Quickshell.execDetached(["systemctl", "poweroff"])
                break

            case "logout":
                Quickshell.execDetached([
                    "hyprctl",
                    "dispatch",
                    "exit"
                ])
                break
        }

        powerMenuOpen = false
        selectedAction = ""
    }

    // --------------------------------------------------
    // PREVIEW TIMERS
    // --------------------------------------------------

    Timer {
        id: showPreviewTimer
        interval: 450
        repeat: false

        onTriggered: {
            if (root.previewAppClass !== "" && root.iconHovering)
                root.previewVisible = true
        }
    }

    Timer {
        id: hidePreviewTimer
        interval: 300
        repeat: false

        onTriggered: {
            if (!root.iconHovering && !root.cardHovering) {
                root.previewVisible = false
                root.previewAppClass = ""
                root.previewSelectedAddress = ""
            }
        }
    }

    // --------------------------------------------------
    // APPEARANCE READER
    // --------------------------------------------------

    FileView {
        id: appearanceFile

        path: root.configHome + "/yujruu-os/appearance.json"
        watchChanges: true

        onLoaded: {
            try {
                const settings = JSON.parse(text())

                if (typeof settings.isLight === "boolean")
                    root.isLight = settings.isLight

                    if (typeof settings.accentColor === "string")
                        root.accentColor = settings.accentColor

                        if (typeof settings.transparency === "number")
                            root.transparency = settings.transparency

                            if (typeof settings.blurAmount === "number")
                                root.blurAmount = settings.blurAmount

                                if (settings.chromatic &&
                                    typeof settings.chromatic === "object") {

                                    root.chromaticPalette = settings.chromatic
                                    root.chromaticEnabled =
                                    settings.chromatic.enabled === true

                                    } else {
                                        root.chromaticPalette = ({})
                                        root.chromaticEnabled = false
                                    }

            } catch (error) {
                console.error("Dock appearance error:", error)
            }
        }

        onFileChanged: reload()
    }

    // --------------------------------------------------
    // WINDOW PREVIEW CAPTURE
    // --------------------------------------------------

    Process {
        id: previewCapture

        command: [
            "python3",
            root.projectFile("../core/dock/window_capture.py"),
            root.previewAppClass
        ]

        running: false

        onExited: {
            root.previewImageRevision++
        }
    }

    Timer {
        id: previewCaptureTimer

        interval: 1100
        repeat: true
        running: root.previewVisible

        onTriggered: {
            if (root.previewVisible
                && root.previewAppClass !== ""
                && !previewCapture.running) {

                previewCapture.running = true
                }
        }
    }

    Component.onCompleted: {
        windowScanner.running = true
    }

    // ==================================================
    // MAIN HORIZONTAL DOCK
    // ==================================================

    Rectangle {
        id: dockSurface

        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 18

        width: Math.min(
            root.width - 32,
            Math.max(240, root.getRunningApps().length * 56 + 144)
        )

        height: 62
        radius: 31

        color: root.dockBackground
        border.color: root.borderColor
        border.width: 1

        layer.enabled: true

        layer.effect: DropShadow {
            transparentBorder: true
            horizontalOffset: 0
            verticalOffset: 5
            radius: 22
            samples: 45
            color: "#66000000"
        }

        Behavior on width {
            NumberAnimation {
                duration: 240
                easing.type: Easing.OutCubic
            }
        }

        Flickable {
            anchors.fill: parent
            anchors.margins: 10

            clip: true
            interactive: contentWidth > width

            contentWidth: appRow.width
            contentHeight: height

            boundsBehavior: Flickable.StopAtBounds

            Row {
                id: appRow

                width: childrenRect.width
                height: parent.height

                spacing: 8

                Repeater {
                    model: root.getRunningApps()

                    delegate: Rectangle {
                        required property var modelData

                        property bool hovered: false

                        width: 40
                        height: 40

                        anchors.verticalCenter: parent.verticalCenter

                        radius: 17

                        color: modelData.focusHistoryID === 0
                        ? Qt.rgba(
                            root.effectiveAccentColor.r,
                            root.effectiveAccentColor.g,
                            root.effectiveAccentColor.b,
                            0.25
                        )
                        : hovered
                        ? Qt.rgba(
                            root.effectiveAccentColor.r,
                            root.effectiveAccentColor.g,
                            root.effectiveAccentColor.b,
                            0.13
                        )
                        : "transparent"

                        border.color: modelData.focusHistoryID === 0
                        ? root.effectiveAccentColor
                        : hovered
                        ? Qt.rgba(
                            root.effectiveAccentColor.r,
                            root.effectiveAccentColor.g,
                            root.effectiveAccentColor.b,
                            0.35
                        )
                        : "transparent"

                        border.width:
                        modelData.focusHistoryID === 0 || hovered ? 1 : 0

                        scale: modelData.focusHistoryID === 0
                        ? 1.07
                        : hovered ? 1.12 : 1.0

                        Behavior on color {
                            ColorAnimation { duration: 160 }
                        }

                        Behavior on border.color {
                            ColorAnimation { duration: 160 }
                        }

                        Behavior on scale {
                            NumberAnimation {
                                duration: 180
                                easing.type: Easing.OutCubic
                            }
                        }

                        Image {
                            anchors.centerIn: parent

                            width: 27
                            height: 27

                            source: Qt.resolvedUrl(
                                "assets/icons/" + modelData.icon
                            )

                            sourceSize: Qt.size(64, 64)
                            smooth: true
                        }

                        // Running indicator
                        Rectangle {
                            anchors.horizontalCenter: parent.horizontalCenter
                            anchors.bottom: parent.bottom
                            anchors.bottomMargin: -5

                            width: modelData.focusHistoryID === 0 ? 13 : 5
                            height: 4
                            radius: 2

                            color: root.effectiveAccentColor

                            Behavior on width {
                                NumberAnimation { duration: 160 }
                            }
                        }

                        // Multiple windows counter
                        Rectangle {
                            visible: modelData.windowCount > 1

                            anchors.right: parent.right
                            anchors.top: parent.top
                            anchors.rightMargin: -4
                            anchors.topMargin: -4

                            width: 16
                            height: 16
                            radius: 8

                            color: root.effectiveAccentColor

                            Text {
                                anchors.centerIn: parent

                                text: modelData.windowCount
                                color: "#10131a"

                                font.pixelSize: 9
                                font.bold: true
                            }
                        }

                        MouseArea {
                            anchors.fill: parent
                            focus: true
                            activeFocusOnTab: true
                            Accessible.role: Accessible.Button
                            Accessible.name: root.accessibleLabel(parent)
                            Keys.onReturnPressed: if (enabled) clicked(null)
                            Keys.onEnterPressed: if (enabled) clicked(null)
                            Keys.onSpacePressed: if (enabled) clicked(null)
                            hoverEnabled: true

                            onEntered: {
                                parent.hovered = true

                                root.openPreview(
                                    modelData.class,
                                    modelData.address
                                )
                            }

                            onExited: {
                                parent.hovered = false
                                root.iconHovering = false
                                root.updatePreviewHover()
                            }

                            onClicked: {
                                root.focusWindow(modelData.address)
                            }

                            onWheel: function(wheel) {
                                root.previewAppClass = modelData.class

                                if (root.previewSelectedAddress === "")
                                    root.previewSelectedAddress =
                                    modelData.address

                                    root.switchPreviewWindow(
                                        wheel.angleDelta.y
                                    )

                                    wheel.accepted = true
                            }
                        }
                    }
                }

                // Divider
                Rectangle {
                    width: 1
                    height: 30

                    anchors.verticalCenter: parent.verticalCenter

                    color: root.iconColor
                    opacity: 0.16
                }

                // SETTINGS BUTTON
                Rectangle {
                    width: 40
                    height: 40
                    anchors.verticalCenter: parent.verticalCenter
                    radius: 17
                    color: settingsMouse.containsMouse ? Qt.rgba(root.effectiveAccentColor.r, root.effectiveAccentColor.g, root.effectiveAccentColor.b, 0.16) : "transparent"

                    Text {
                        anchors.centerIn: parent
                        text: "⚙"
                        color: root.iconColor
                        font.pixelSize: 23
                    }

                    MouseArea {
                        id: settingsMouse
                        anchors.fill: parent
                        hoverEnabled: true
                        onClicked: root.settingsRequested()
                    }
                }

                // POWER BUTTON
                Rectangle {
                    width: 40
                    height: 40

                    anchors.verticalCenter: parent.verticalCenter

                    radius: 17

                    color: root.powerMenuOpen
                    ? Qt.rgba(
                        root.effectiveAccentColor.r,
                        root.effectiveAccentColor.g,
                        root.effectiveAccentColor.b,
                        0.25
                    )
                    : "transparent"

                    border.color: root.powerMenuOpen
                    ? root.effectiveAccentColor
                    : "transparent"

                    border.width: 1

                    Image {
                        id: powerIcon

                        anchors.centerIn: parent

                        width: 24
                        height: 24

                        source: Qt.resolvedUrl(
                            "assets/icons/power.svg"
                        )

                        sourceSize: Qt.size(64, 64)
                        visible: false
                    }

                    ColorOverlay {
                        anchors.centerIn: parent

                        width: 24
                        height: 24

                        source: powerIcon
                        color: root.iconColor
                    }

                    MouseArea {
                            anchors.fill: parent
                            focus: true
                            activeFocusOnTab: true
                            Accessible.role: Accessible.Button
                            Accessible.name: root.accessibleLabel(parent)
                            Keys.onReturnPressed: if (enabled) clicked(null)
                            Keys.onEnterPressed: if (enabled) clicked(null)
                            Keys.onSpacePressed: if (enabled) clicked(null)

                        onClicked: {
                            root.previewVisible = false
                            root.previewAppClass = ""
                            root.iconHovering = false
                            root.cardHovering = false

                            root.powerMenuOpen = !root.powerMenuOpen
                            root.selectedAction = ""
                        }
                    }

                    Behavior on color {
                        ColorAnimation { duration: 160 }
                    }
                }
            }
        }
    }

    // ==================================================
    // WINDOW PREVIEW CARD
    // ==================================================

    Rectangle {
        id: previewCard

        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: dockSurface.top
        anchors.bottomMargin: 16

        width: 310

        height: Math.min(
            310,
            72 + Math.min(root.getPreviewWindows().length, 2) * 105
        )

        radius: 22

        visible: root.previewVisible
        && root.previewAppClass !== ""
        && root.getPreviewWindows().length > 0

        color: root.dockBackground
        border.color: root.borderColor
        border.width: 1

        layer.enabled: true

        layer.effect: DropShadow {
            transparentBorder: true
            horizontalOffset: 0
            verticalOffset: 4
            radius: 18
            samples: 37
            color: "#55000000"
        }

        Column {
            anchors.fill: parent
            anchors.margins: 12

            spacing: 8

            Row {
                width: parent.width
                spacing: 8

                Text {
                    width: parent.width - 90

                    text: root.previewAppClass

                    color: root.iconColor

                    font.pixelSize: 15
                    font.bold: true

                    elide: Text.ElideRight
                }

                Text {
                    width: 82

                    text: root.getPreviewWindows().length + " windows"

                    color: root.effectiveAccentColor

                    font.pixelSize: 10

                    horizontalAlignment: Text.AlignRight
                    verticalAlignment: Text.AlignVCenter
                }
            }

            Rectangle {
                width: parent.width
                height: 1

                color: root.iconColor
                opacity: 0.12
            }

            Flickable {
                width: parent.width
                height: parent.height - 45

                clip: true

                contentWidth: width
                contentHeight: previewRows.height

                boundsBehavior: Flickable.StopAtBounds

                Column {
                    id: previewRows

                    width: parent.width
                    spacing: 7

                    Repeater {
                        model: root.getPreviewWindows()

                        delegate: Rectangle {
                            required property var modelData

                            width: previewRows.width
                            height: 94

                            radius: 12

                            color: root.previewSelectedAddress === modelData.address
                            ? Qt.rgba(
                                root.effectiveAccentColor.r,
                                root.effectiveAccentColor.g,
                                root.effectiveAccentColor.b,
                                0.18
                            )
                            : "transparent"

                            border.color:
                            root.previewSelectedAddress === modelData.address
                            ? root.effectiveAccentColor
                            : "transparent"

                            border.width: 1

                            Row {
                                anchors.fill: parent
                                anchors.margins: 7

                                spacing: 10

                                Image {
                                    id: previewThumbnail

                                    width: 112
                                    height: 78

                                    anchors.verticalCenter: parent.verticalCenter

                                    source: root.previewImage(modelData.address)

                                    sourceSize: Qt.size(240, 240)

                                    fillMode: Image.PreserveAspectCrop
                                    cache: false
                                    asynchronous: true
                                    smooth: true

                                    Rectangle {
                                        anchors.fill: parent

                                        radius: 9

                                        color: "transparent"
                                        border.color: "#30ffffff"
                                        border.width: 1
                                    }

                                    Rectangle {
                                        anchors.fill: parent

                                        radius: 9

                                        color: root.dockBackground

                                        visible:
                                        previewThumbnail.status !== Image.Ready

                                        opacity: 0.96

                                        Text {
                                            anchors.centerIn: parent

                                            text:
                                            previewThumbnail.status === Image.Loading
                                            ? "Loading..."
                                            : "Preview unavailable"

                                            color: root.iconColor
                                            font.pixelSize: 9
                                        }
                                    }
                                }

                                Item {
                                    width: parent.width - 125
                                    height: parent.height

                                    Text {
                                        anchors.verticalCenter: parent.verticalCenter

                                        width: parent.width

                                        text: modelData.title || "Untitled window"

                                        color: root.iconColor

                                        font.pixelSize: 11
                                        font.bold:
                                        root.previewSelectedAddress === modelData.address

                                        wrapMode: Text.Wrap
                                        elide: Text.ElideRight
                                        maximumLineCount: 3
                                    }
                                }
                            }

                            MouseArea {
                            anchors.fill: parent
                            focus: true
                            activeFocusOnTab: true
                            Accessible.role: Accessible.Button
                            Accessible.name: root.accessibleLabel(parent)
                            Keys.onReturnPressed: if (enabled) clicked(null)
                            Keys.onEnterPressed: if (enabled) clicked(null)
                            Keys.onSpacePressed: if (enabled) clicked(null)

                                hoverEnabled: true

                                onEntered: {
                                    root.previewSelectedAddress =
                                    modelData.address
                                }

                                onClicked: {
                                    root.previewSelectedAddress =
                                    modelData.address

                                    root.focusWindow(modelData.address)
                                }
                            }
                        }
                    }
                }
            }
        }

        HoverHandler {
            onHoveredChanged: {
                root.cardHovering = hovered
                root.updatePreviewHover()
            }
        }
    }

    // ==================================================
    // POWER MENU
    // ==================================================

    Rectangle {
        id: powerMenu

        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: dockSurface.top
        anchors.bottomMargin: 16

        width: 238
        height: 340

        radius: 23

        visible: root.powerMenuOpen

        color: root.dockBackground

        border.color: root.borderColor
        border.width: 1

        layer.enabled: true

        layer.effect: DropShadow {
            transparentBorder: true
            horizontalOffset: 0
            verticalOffset: 4
            radius: 18
            samples: 37
            color: "#55000000"
        }

        Column {
            anchors.fill: parent
            anchors.margins: 15

            spacing: 9

            Text {
                text: "Power Menu"

                color: root.iconColor

                font.pixelSize: 19
                font.bold: true
            }

            Text {
                text: "Choose an action"

                color: root.iconColor
                opacity: 0.6

                font.pixelSize: 12
            }

            Rectangle {
                width: parent.width
                height: 1

                color: root.iconColor
                opacity: 0.12
            }

            Repeater {
                model: [
                    { label: "Sleep", action: "sleep", symbol: "Zz" },
                    { label: "Restart", action: "restart", symbol: "↻" },
                    { label: "Shut Down", action: "shutdown", symbol: "⏻" },
                    { label: "Log Out", action: "logout", symbol: "↗" }
                ]

                delegate: Rectangle {
                    required property var modelData

                    width: 206
                    height: 42

                    radius: 12

                    color: root.selectedAction === modelData.action
                    ? Qt.rgba(
                        root.effectiveAccentColor.r,
                        root.effectiveAccentColor.g,
                        root.effectiveAccentColor.b,
                        0.22
                    )
                    : "transparent"

                    border.color:
                    root.selectedAction === modelData.action
                    ? root.effectiveAccentColor
                    : "transparent"

                    border.width: 1

                    Row {
                        anchors.fill: parent

                        anchors.leftMargin: 12
                        anchors.rightMargin: 12

                        spacing: 12

                        Text {
                            width: 24
                            height: parent.height

                            text: modelData.symbol

                            color: root.effectiveAccentColor

                            font.pixelSize: 17

                            verticalAlignment: Text.AlignVCenter
                            horizontalAlignment: Text.AlignHCenter
                        }

                        Text {
                            height: parent.height

                            text: modelData.label

                            color: root.iconColor

                            font.pixelSize: 14

                            verticalAlignment: Text.AlignVCenter
                        }
                    }

                    MouseArea {
                            anchors.fill: parent
                            focus: true
                            activeFocusOnTab: true
                            Accessible.role: Accessible.Button
                            Accessible.name: root.accessibleLabel(parent)
                            Keys.onReturnPressed: if (enabled) clicked(null)
                            Keys.onEnterPressed: if (enabled) clicked(null)
                            Keys.onSpacePressed: if (enabled) clicked(null)

                        onClicked: {
                            root.selectedAction = modelData.action
                        }
                    }
                }
            }

            Item {
                width: 1
                height: 1
            }

            Row {
                spacing: 8

                Rectangle {
                    width: 99
                    height: 38

                    radius: 11

                    color: Qt.rgba(
                        root.iconColor.r,
                        root.iconColor.g,
                        root.iconColor.b,
                        0.12
                    )

                    Text {
                        anchors.centerIn: parent

                        text: "Cancel"

                        color: root.iconColor
                        font.pixelSize: 12
                    }

                    MouseArea {
                            anchors.fill: parent
                            focus: true
                            activeFocusOnTab: true
                            Accessible.role: Accessible.Button
                            Accessible.name: root.accessibleLabel(parent)
                            Keys.onReturnPressed: if (enabled) clicked(null)
                            Keys.onEnterPressed: if (enabled) clicked(null)
                            Keys.onSpacePressed: if (enabled) clicked(null)

                        onClicked: {
                            root.selectedAction = ""
                            root.powerMenuOpen = false
                        }
                    }
                }

                Rectangle {
                    width: 99
                    height: 38

                    radius: 11

                    color: root.selectedAction !== ""
                    ? root.effectiveAccentColor
                    : "#55808080"

                    opacity: root.selectedAction !== "" ? 1 : 0.5

                    Text {
                        anchors.centerIn: parent

                        text: "Confirm"

                        color: "#ffffff"

                        font.pixelSize: 12
                        font.bold: true
                    }

                    MouseArea {
                            anchors.fill: parent
                            focus: true
                            activeFocusOnTab: true
                            Accessible.role: Accessible.Button
                            Accessible.name: root.accessibleLabel(parent)
                            Keys.onReturnPressed: if (enabled) clicked(null)
                            Keys.onEnterPressed: if (enabled) clicked(null)
                            Keys.onSpacePressed: if (enabled) clicked(null)

                        enabled: root.selectedAction !== ""

                        onClicked: root.executePowerAction()
                    }
                }
            }
        }
    }
}
