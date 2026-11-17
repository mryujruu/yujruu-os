import Quickshell
import QtQuick
import Qt5Compat.GraphicalEffects
import Quickshell.Io

PanelWindow {
    id: root

    anchors {
        left: true
        top: true
        bottom: true
    }

    margins.left: 12
    width: (powerMenuOpen || previewVisible) ? 340 : 76
    color: "transparent"
    exclusionMode: ExclusionMode.Ignore

    property var runningWindows: []

    property bool powerMenuOpen: false
    property string selectedAction: ""

    // Window Preview
    property string previewAppClass: ""
    property string previewSelectedAddress: ""
    property bool previewVisible: false
    property bool previewHovering: false
    property bool iconHovering: false
    property bool cardHovering: false
    property int previewImageRevision: 0

    property bool isLight: false
    property color accentColor: "#91a9ff"
    property real transparency: 0.95
    property real blurAmount: 20

    property color dockBackground: isLight
        ? Qt.rgba(1, 1, 1, transparency * 0.92)
        : Qt.rgba(0.067, 0.09, 0.13, transparency * 0.92)

    property color iconColor: isLight ? "#263044" : "#e8edfa"

    function safeAddress(address) {
        return String(address).replace(/[^a-zA-Z0-9_-]/g, "_")
    }

    function previewImage(address) {
        return "file:///tmp/yujruu-dock-previews/"
            + safeAddress(address)
            + ".png?rev=" + previewImageRevision
    }

    function getAppIcon(appClass) {
        var name = appClass.toLowerCase()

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
            "hl.dsp.focus({ window = 'address:" + address + "' })"
        ])
    }

    function updatePreviewHover() {
        previewHovering = iconHovering || cardHovering

        if (previewHovering) {
            hidePreviewTimer.stop()
        } else {
            showPreviewTimer.stop()
            hidePreviewTimer.restart()
        }
    }

    function openPreview(appClass, address) {
        previewAppClass = appClass
        previewSelectedAddress = address
        previewVisible = false

        iconHovering = true
        updatePreviewHover()
        showPreviewTimer.restart()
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

        if (direction > 0)
            currentIndex = (currentIndex + 1) % windows.length
        else
            currentIndex = (currentIndex - 1 + windows.length) % windows.length

        previewSelectedAddress = windows[currentIndex].address
        focusWindow(previewSelectedAddress)
    }

    function executePowerAction() {
        switch (root.selectedAction) {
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
            Quickshell.execDetached(["hyprctl", "dispatch", "exit"])
            break
        }

        root.powerMenuOpen = false
        root.selectedAction = ""
    }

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
                root.previewHovering = false
                root.previewVisible = false
                root.previewAppClass = ""
                root.previewSelectedAddress = ""
            }
        }
    }

    FileView {
        id: appearanceFile
        path: "/home/yujruu/Projects/yujruu-os/core/appearance.json"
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
            } catch (error) {
                console.error("Dock appearance error:", error)
            }
        }

        onFileChanged: reload()
    }

    Process {
        id: windowScanner

        command: [
            "python",
            "/home/yujruu/Projects/yujruu-os/core/dock/window_scanner.py"
        ]

        running: false

        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    var result = JSON.parse(text)
                    if (Array.isArray(result))
                        root.runningWindows = result
                } catch (error) {
                    console.error("Dock scan error:", error)
                }
            }
        }

        onExited: scanTimer.start()
    }

    Timer {
        id: scanTimer
        interval: 1200
        repeat: true
        running: true

        onTriggered: {
            if (!windowScanner.running)
                windowScanner.running = true
        }
    }

    // Capture screenshots only while the preview is visible.
    Process {
        id: previewCapture

        command: [
            "python",
            "/home/yujruu/Projects/yujruu-os/core/dock/window_capture.py",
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

    // Main Dock
    Rectangle {
        anchors.verticalCenter: parent.verticalCenter
        x: 8
        width: 60
        height: 360
        radius: 30
        color: root.dockBackground

        layer.enabled: true
        layer.effect: DropShadow {
            transparentBorder: true
            horizontalOffset: 0
            verticalOffset: 4
            radius: 18
            samples: 37
            color: "#55000000"
        }

        border.color: root.isLight ? "#30000000" : "#35ffffff"
        border.width: 1

        Column {
            anchors.centerIn: parent
            spacing: 12

            Repeater {
                model: root.getRunningApps()

                delegate: Rectangle {
                    required property var modelData
                    property bool hovered: false

                    width: 46
                    height: 46
                    radius: 16

                    color: modelData.focusHistoryID === 0
                        ? Qt.rgba(root.accentColor.r,
                                  root.accentColor.g,
                                  root.accentColor.b, 0.25)
                        : hovered
                            ? Qt.rgba(root.accentColor.r,
                                      root.accentColor.g,
                                      root.accentColor.b, 0.12)
                            : "transparent"

                    border.color: modelData.focusHistoryID === 0
                        ? root.accentColor
                        : hovered
                            ? Qt.rgba(root.accentColor.r,
                                      root.accentColor.g,
                                      root.accentColor.b, 0.35)
                            : "transparent"

                    border.width: modelData.focusHistoryID === 0 || hovered ? 1 : 0

                    scale: modelData.focusHistoryID === 0
                        ? 1.06 : hovered ? 1.10 : 1.0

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
                        width: 26
                        height: 26
                        source: Qt.resolvedUrl("assets/icons/" + modelData.icon)
                        sourceSize: Qt.size(64, 64)
                        smooth: true
                    }

                    Rectangle {
                        width: 4
                        height: 4
                        radius: 2
                        color: root.accentColor
                        anchors.left: parent.left
                        anchors.verticalCenter: parent.verticalCenter
                    }

                    Rectangle {
                        visible: modelData.windowCount > 1
                        anchors.right: parent.right
                        anchors.top: parent.top
                        anchors.rightMargin: -3
                        anchors.topMargin: -3
                        width: 15
                        height: 15
                        radius: 7.5
                        color: root.accentColor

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
                        hoverEnabled: true

                        onEntered: {
                            parent.hovered = true
                            root.openPreview(modelData.class, modelData.address)
                        }

                        onExited: {
                            parent.hovered = false
                            root.iconHovering = false
                            root.updatePreviewHover()
                        }

                        onClicked: root.focusWindow(modelData.address)

                        onWheel: function(wheel) {
                            root.previewAppClass = modelData.class

                            if (root.previewSelectedAddress === "")
                                root.previewSelectedAddress = modelData.address

                            root.switchPreviewWindow(wheel.angleDelta.y)
                            wheel.accepted = true
                        }
                    }
                }
            }

            // Power Button
            Rectangle {
                width: 46
                height: 46
                radius: 16
                color: root.powerMenuOpen
                    ? Qt.rgba(root.accentColor.r,
                              root.accentColor.g,
                              root.accentColor.b, 0.25)
                    : "transparent"

                Image {
                    id: powerIcon
                    anchors.centerIn: parent
                    width: 23
                    height: 23
                    source: Qt.resolvedUrl("assets/icons/power.svg")
                    sourceSize: Qt.size(64, 64)
                    visible: false
                }

                ColorOverlay {
                    anchors.centerIn: parent
                    width: 23
                    height: 23
                    source: powerIcon
                    color: root.iconColor
                }

                MouseArea {
                    anchors.fill: parent
                    onClicked: {
                        root.powerMenuOpen = !root.powerMenuOpen
                        root.selectedAction = ""
                    }
                }
            }
        }
    }

    // Window Preview Card
    Rectangle {
        id: previewCard
        x: 82
        anchors.verticalCenter: parent.verticalCenter
        width: 244

        height: Math.min(
            360,
            86 + Math.min(root.getPreviewWindows().length, 2) * 140
        )

        radius: 22

        visible: root.previewVisible
            && root.previewAppClass !== ""
            && root.getPreviewWindows().length > 0

        color: root.dockBackground
        border.color: root.isLight ? "#30000000" : "#35ffffff"
        border.width: 1

        layer.enabled: true
        layer.effect: DropShadow {
            transparentBorder: true
            horizontalOffset: 0
            verticalOffset: 4
            radius: 16
            samples: 33
            color: "#55000000"
        }

        Column {
            anchors.fill: parent
            anchors.margins: 12
            spacing: 9

            Row {
                width: parent.width
                spacing: 8

                Text {
                    width: parent.width - 40
                    text: root.previewAppClass
                    color: root.iconColor
                    font.pixelSize: 15
                    font.bold: true
                    elide: Text.ElideRight
                }

                Text {
                    text: root.getPreviewWindows().length + " windows"
                    color: root.accentColor
                    font.pixelSize: 10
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
                height: parent.height - 48
                clip: true
                contentWidth: width
                contentHeight: previewRows.height
                boundsBehavior: Flickable.StopAtBounds

                Column {
                    id: previewRows
                    width: parent.width
                    spacing: 9

                    Repeater {
                        model: root.getPreviewWindows()

                        delegate: Rectangle {
                            required property var modelData

                            width: previewRows.width
                            height: 134
                            radius: 11

                            color: root.previewSelectedAddress === modelData.address
                                ? Qt.rgba(root.accentColor.r,
                                          root.accentColor.g,
                                          root.accentColor.b, 0.20)
                                : "transparent"

                            border.color: root.previewSelectedAddress === modelData.address
                                ? root.accentColor : "transparent"
                            border.width: 1

                            Column {
                                anchors.fill: parent
                                anchors.margins: 5
                                spacing: 4

                                Image {
                                    id: previewThumbnail

                                    width: 112
                                    height: 112
                                    anchors.horizontalCenter: parent.horizontalCenter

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
                                        visible: previewThumbnail.status !== Image.Ready
                                        opacity: 0.96

                                        Text {
                                            anchors.centerIn: parent
                                            text: previewThumbnail.status === Image.Loading
                                                ? "Loading preview..."
                                                : "Preview unavailable"
                                            color: root.iconColor
                                            font.pixelSize: 10
                                        }
                                    }
                                }

                                Text {
                                    width: parent.width
                                    text: modelData.title || "Untitled window"
                                    color: root.iconColor
                                    font.pixelSize: 10
                                    font.bold: root.previewSelectedAddress === modelData.address
                                    elide: Text.ElideRight
                                }
                            }

                            MouseArea {
                                anchors.fill: parent
                                hoverEnabled: true

                                onEntered: {
                                    root.previewSelectedAddress = modelData.address
                                }

                                onClicked: {
                                    root.previewSelectedAddress = modelData.address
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

        MouseArea {
            anchors.fill: parent
            acceptedButtons: Qt.NoButton
            hoverEnabled: false
            z: -1

            onWheel: function(wheel) {
                root.switchPreviewWindow(wheel.angleDelta.y)
                wheel.accepted = true
            }
        }
    }

    // Power Menu
    Rectangle {
        x: 82
        anchors.verticalCenter: parent.verticalCenter
        width: 230
        height: 360
        radius: 24
        visible: root.powerMenuOpen
        color: root.dockBackground
        border.color: root.isLight ? "#30000000" : "#35ffffff"
        border.width: 1

        Column {
            anchors.fill: parent
            anchors.margins: 16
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
                    width: 198
                    height: 43
                    radius: 12

                    color: root.selectedAction === modelData.action
                        ? Qt.rgba(root.accentColor.r,
                                  root.accentColor.g,
                                  root.accentColor.b, 0.22)
                        : "transparent"

                    border.color: root.selectedAction === modelData.action
                        ? root.accentColor : "transparent"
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
                            color: root.accentColor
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
                        onClicked: root.selectedAction = modelData.action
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
                    width: 96
                    height: 38
                    radius: 11
                    color: "#35ffffff"

                    Text {
                        anchors.centerIn: parent
                        text: "Cancel"
                        color: root.iconColor
                        font.pixelSize: 12
                    }

                    MouseArea {
                        anchors.fill: parent
                        onClicked: {
                            root.selectedAction = ""
                            root.powerMenuOpen = false
                        }
                    }
                }

                Rectangle {
                    width: 96
                    height: 38
                    radius: 11
                    color: root.selectedAction !== ""
                        ? root.accentColor : "#55808080"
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
                        enabled: root.selectedAction !== ""
                        onClicked: root.executePowerAction()
                    }
                }
            }
        }
    }
}
