
import Quickshell
import Quickshell.Io
import Quickshell.Wayland
import QtQuick
import QtQuick.Dialogs
import "."

PanelWindow {
    id: root

    property var themeTokens: ({})

    visible: false
    property var targetScreen: Quickshell.screens.length > 0 ? Quickshell.screens[0] : null
    screen: targetScreen

    anchors {
        top: true
        bottom: true
        left: true
        right: true
    }

    WlrLayershell.layer: WlrLayer.Overlay

    focusable: true
    exclusiveZone: -1
    color: "transparent"

    property string enginePath: decodeURIComponent(
        Qt.resolvedUrl("../../core/wallpaper/wallpaper.py").toString().replace("file://", "")
    )

    property var wallpapers: []
    property int selectedIndex: 0

    property string previousWallpaper: ""
    property string pendingPreview: ""
    property string previewStatus: ""

    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 30
        width: Math.min(parent.width - 40, 520)
        height: 42
        radius: 10
        color: "#302027"
        border.color: "#8D555F"
        visible: root.previewStatus !== ""
        z: 100
        Text { anchors.centerIn: parent; width: parent.width - 24; text: root.previewStatus; color: "#F1D6D8"; font.pixelSize: 11; horizontalAlignment: Text.AlignHCenter; wrapMode: Text.WordWrap }
    }

    property bool loading: true
    property bool closing: false
    property bool previewBusy: false
    property bool confirmRequested: false
    property bool cancelRequested: false
    property bool previewActive: false
    property bool libraryOpen: false

    property color accentColor: root.themeTokens["accent.primary"] || "#e5b96b"
    property color surfaceColor: root.themeTokens["surface.card"] || "#171B24"

    property int thumbnailWidth: 142
    property int thumbnailHeight: 88
    property int thumbnailSpacing: 19

    function selectedPath() {
        if (wallpapers.length === 0)
            return ""

            return wallpapers[selectedIndex].path
    }

    function moveSelection(step) {
        if (wallpapers.length === 0 || closing)
            return

            const next = Math.max(
                0,
                Math.min(wallpapers.length - 1, selectedIndex + step)
            )

            if (next === selectedIndex)
                return

                selectedIndex = next
                schedulePreview()
    }

    function schedulePreview() {
        if (closing || selectedPath() === "")
            return
        if (selectedPath() === previousWallpaper && !previewActive)
            return

            pendingPreview = selectedPath()
            previewDebounce.restart()
    }

    function startPreview(path) {
        if (path === "" || cancelRequested)
            return

            if (previewBusy) {
                pendingPreview = path
                return
            }

            previewBusy = true
            previewWallpaper.imagePath = path
            previewWallpaper.running = true
    }

    function finishPreviewQueue(exitCode) {
        previewBusy = false

        if (cancelRequested) {
            cancelWallpaper.running = true
            return
        }

        if (exitCode !== 0) {
            console.error("Wallpaper preview failed.")
            previewStatus = "Wallpaper preview failed. The previous wallpaper is unchanged."
            if (pendingPreview !== "") {
                const next = pendingPreview
                pendingPreview = ""
                if (next !== previewWallpaper.imagePath) {
                    startPreview(next)
                    return
                }
            }
            if (confirmRequested) {
                confirmRequested = false
                closing = false
            }
            return
        }

        previewActive = true
        previewStatus = ""

        if (pendingPreview !== "") {
            const next = pendingPreview
            pendingPreview = ""

            if (next !== previewWallpaper.imagePath) {
                startPreview(next)
                return
            }
        }

        if (confirmRequested) {
            confirmRequested = false
            commitWallpaper.running = true
        }
    }

    function confirmSelection() {
        if (wallpapers.length === 0 || closing)
            return

            closing = true
            confirmRequested = true
            previewDebounce.stop()

            const path = selectedPath()

            if (previewBusy)
                pendingPreview = path
                else
                    startPreview(path)
    }

    function cancelSelection() {
        if (closing)
            return

            closing = true
            cancelRequested = true
            confirmRequested = false
            pendingPreview = ""

            previewDebounce.stop()

            if (!previewBusy)
                cancelWallpaper.running = true
    }

    function loadWallpapers() {
        loading = true
        loadStatus.running = true
    }

    function addWallpaper(path) {
        if (!path)
            return

            for (let i = 0; i < wallpapers.length; i++) {
                if (wallpapers[i].path === path) {
                    selectedIndex = i
                    schedulePreview()
                    return
                }
            }

            const name = path.substring(path.lastIndexOf("/") + 1)

            wallpapers = wallpapers.concat([{
                "path": path,
                "thumbnail": path,
                "name": name
            }])

            selectedIndex = wallpapers.length - 1
            schedulePreview()
    }

    function openCenter() {
        libraryOpen = false
        if (!visible)
            visible = true
        keyboardTarget.forceActiveFocus()
        loadWallpapers()
    }

    IpcHandler {
        target: "yujruuWallpaper"
        function open() { root.openCenter() }
        function close() {
            if (root.previewActive || root.previewBusy || root.pendingPreview !== "" || root.previewWallpaper.running)
                root.cancelSelection()
            else
                root.visible = false
        }
    }

    onVisibleChanged: {
        if (visible)
            Qt.callLater(() => keyboardTarget.forceActiveFocus())
    }

    Process {
        id: loadStatus

        command: [
            "python3",
            root.enginePath,
            "status"
        ]

        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    const data = JSON.parse(text)
                    root.previousWallpaper = data.currentWallpaper || ""
                } catch (error) {
                    console.error("Wallpaper status error:", error)
                }

                loadCache.running = true
            }
        }

        onExited: (exitCode) => {
            if (exitCode !== 0)
                loadCache.running = true
        }
    }

    Process {
        id: loadCache

        command: [
            "python3",
            root.enginePath,
            "cache"
        ]

        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    root.wallpapers = JSON.parse(text)
                    root.selectedIndex = 0

                    for (let i = 0; i < root.wallpapers.length; i++) {
                        if (root.wallpapers[i].path ===
                            root.previousWallpaper) {
                            root.selectedIndex = i
                            break
                            }
                    }

                    root.loading = false

                    if (root.wallpapers.length > 0)
                        root.schedulePreview()

                } catch (error) {
                    console.error("Wallpaper cache error:", error)
                    root.loading = false
                }
            }
        }

        onExited: (exitCode) => {
            if (exitCode !== 0)
                root.loading = false
        }
    }

    Process {
        id: previewWallpaper

        property string imagePath: ""

        command: [
            "python3",
            root.enginePath,
            "preview",
            imagePath
        ]

        onExited: (exitCode) => {
            root.finishPreviewQueue(exitCode)
        }
    }

    Process {
        id: commitWallpaper

        command: [
            "python3",
            root.enginePath,
            "commit"
        ]

        onExited: (exitCode) => {
            if (exitCode === 0) {
                root.previewActive = false
                root.visible = false
                root.libraryOpen = false
                root.closing = false
            } else {
                console.error("Could not commit wallpaper.")
                root.closing = false
            }
        }
    }

    Process {
        id: cancelWallpaper

        command: [
            "python3",
            root.enginePath,
            "cancel"
        ]

        onExited: (exitCode) => {
            if (exitCode === 0) {
                root.previewActive = false
                root.visible = false
                root.libraryOpen = false
                root.closing = false
            } else {
                // Keep the wallpaper center open so the user can retry or
                // choose another action if rollback did not complete.
                console.error("Wallpaper rollback failed; preview remains active.")
                root.cancelRequested = false
                root.closing = false
            }
        }
    }

    FileDialog {
        id: wallpaperFileDialog

        title: "Choose a Wallpaper"

        nameFilters: [
            "Images (*.png *.jpg *.jpeg *.webp *.bmp *.gif)"
        ]

        fileMode: FileDialog.OpenFile

        onAccepted: {
            const path = decodeURIComponent(
                selectedFile.toString().replace("file://", "")
            )

            root.addWallpaper(path)
        }
    }

    Timer {
        id: previewDebounce

        interval: 140
        repeat: false

        onTriggered: {
            root.startPreview(root.selectedPath())
        }
    }

    Item {
        id: scene

        anchors.fill: parent

        // Subtle cinematic overlay

        Rectangle {
            anchors.fill: parent
            color: "#16000000"
        }

        Rectangle {
            anchors.fill: parent

            gradient: Gradient {
                GradientStop {
                    position: 0
                    color: "#35000000"
                }

                GradientStop {
                    position: 0.45
                    color: "#00000000"
                }

                GradientStop {
                    position: 1
                    color: "#99000000"
                }
            }
        }

        // Keyboard navigation

        Item {
            id: keyboardTarget

            anchors.fill: parent
            focus: true

            Keys.onPressed: event => {
                if (event.key === Qt.Key_Right ||
                    event.key === Qt.Key_Down) {
                    root.moveSelection(1)
                    event.accepted = true
                    } else if (event.key === Qt.Key_Left ||
                        event.key === Qt.Key_Up) {
                        root.moveSelection(-1)
                        event.accepted = true
                        } else if (event.key === Qt.Key_Return ||
                            event.key === Qt.Key_Enter) {
                            root.confirmSelection()
                            event.accepted = true
                            } else if (event.key === Qt.Key_Escape) {
                                if (root.libraryOpen)
                                    root.libraryOpen = false
                                else if (root.previewActive || root.previewBusy || root.pendingPreview !== "")
                                    root.cancelSelection()
                                else
                                    root.visible = false
                                event.accepted = true
                            }
            }
        }

        WheelHandler {
            onWheel: event => {
                root.moveSelection(
                    event.angleDelta.y < 0 ? 1 : -1
                )
            }
        }

        // Minimal top label

        Column {
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.top: parent.top
            anchors.topMargin: 42

            spacing: 7
            z: 5

            Text {
                anchors.horizontalCenter: parent.horizontalCenter

                text: "W A L L P A P E R S"

                color: "#DFFFFFFF"

                font.pixelSize: 10
                font.weight: Font.DemiBold
                font.letterSpacing: 4
            }

            Rectangle {
                anchors.horizontalCenter: parent.horizontalCenter

                width: 30
                height: 2
                radius: 2

                color: root.accentColor
                opacity: 0.85
            }
        }

        // Selected wallpaper information

        Column {
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.bottom: carouselBackground.top
            anchors.bottomMargin: 24

            spacing: 7
            z: 5

            Text {
                anchors.horizontalCenter: parent.horizontalCenter

                text: root.loading
                ? "Preparing collection..."
                : root.wallpapers.length > 0
                ? root.wallpapers[root.selectedIndex].name
                : "No wallpapers found"

                color: "#FFFFFF"

                font.pixelSize: 17
                font.weight: Font.Medium

                elide: Text.ElideMiddle
                width: Math.min(root.width - 60, 500)
                horizontalAlignment: Text.AlignHCenter
            }

            Text {
                anchors.horizontalCenter: parent.horizontalCenter

                text: root.wallpapers.length > 0
                ? (root.selectedIndex + 1) + "  /  " +
                root.wallpapers.length
                : "EMPTY COLLECTION"

                color: "#B8FFFFFF"

                font.pixelSize: 9
                font.letterSpacing: 2
            }
        }

        // Floating wallpaper carousel

        Rectangle {
            id: carouselBackground

            anchors.horizontalCenter: parent.horizontalCenter
            anchors.bottom: parent.bottom
            anchors.bottomMargin: 75

            width: Math.min(parent.width - 36, 850)
            height: 132

            radius: 25

            color: Qt.rgba(root.surfaceColor.r, root.surfaceColor.g, root.surfaceColor.b, 0.68)

            border.width: 1
            border.color: Qt.rgba(Qt.color(root.themeTokens["border.default"] || "#FFFFFF").r, Qt.color(root.themeTokens["border.default"] || "#FFFFFF").g, Qt.color(root.themeTokens["border.default"] || "#FFFFFF").b, 0.20)

            z: 10

            Rectangle {
                anchors.fill: parent
                anchors.margins: 1

                radius: 24
                color: "transparent"

                gradient: Gradient {
                    GradientStop {
                        position: 0
                        color: "#19FFFFFF"
                    }

                    GradientStop {
                        position: 1
                        color: "#03000000"
                    }
                }
            }

            Item {
                id: carousel

                anchors.fill: parent
                anchors.leftMargin: 48
                anchors.rightMargin: 48

                clip: true

                Repeater {
                    model: root.wallpapers.length

                    delegate: Item {
                        id: thumbnailCard

                        required property int index

                        property int distance:
                        index - root.selectedIndex

                        property bool selected:
                        distance === 0

                        width: root.thumbnailWidth
                        height: root.thumbnailHeight

                        x: carousel.width / 2
                        - width / 2
                        + distance * (
                            root.thumbnailWidth +
                            root.thumbnailSpacing
                        )

                        y: (carousel.height - height) / 2

                        z: 100 - Math.abs(distance)

                        scale: selected ? 1.08 : 0.88

                        opacity: Math.abs(distance) > 3
                        ? 0
                        : selected ? 1 : 0.58

                        visible: Math.abs(distance) <= 3

                        Behavior on x {
                            NumberAnimation {
                                duration: 430
                                easing.type: Easing.OutCubic
                            }
                        }

                        Behavior on scale {
                            NumberAnimation {
                                duration: 380
                                easing.type: Easing.OutCubic
                            }
                        }

                        Behavior on opacity {
                            NumberAnimation {
                                duration: 280
                            }
                        }

                        Rectangle {
                            anchors.fill: parent

                            radius: 13
                            color: "#151922"

                            border.width: thumbnailCard.selected ? 2 : 1

                            border.color: thumbnailCard.selected
                            ? root.accentColor
                            : "#38FFFFFF"

                            clip: true

                            Image {
                                anchors.fill: parent
                                anchors.margins: 3

                                source: "file://" +
                                root.wallpapers[thumbnailCard.index].thumbnail

                                fillMode: Image.PreserveAspectCrop

                                asynchronous: true
                                cache: true
                                smooth: true
                            }

                            Rectangle {
                                anchors.fill: parent
                                radius: 11

                                color: thumbnailCard.selected
                                ? "#05000000"
                                : "#45000000"
                            }

                            Rectangle {
                                anchors.left: parent.left
                                anchors.right: parent.right
                                anchors.bottom: parent.bottom

                                height: 31

                                gradient: Gradient {
                                    GradientStop {
                                        position: 0
                                        color: "#00000000"
                                    }

                                    GradientStop {
                                        position: 1
                                        color: "#B8000000"
                                    }
                                }
                            }

                            Text {
                                anchors.left: parent.left
                                anchors.right: parent.right
                                anchors.bottom: parent.bottom

                                anchors.leftMargin: 8
                                anchors.rightMargin: 8
                                anchors.bottomMargin: 7

                                text: root.wallpapers[thumbnailCard.index].name

                                color: "#FFFFFF"

                                font.pixelSize: 9
                                font.weight: Font.Medium

                                elide: Text.ElideMiddle
                            }

                            MouseArea {
                                anchors.fill: parent

                                cursorShape: Qt.PointingHandCursor

                                onClicked: {
                                    if (thumbnailCard.index ===
                                        root.selectedIndex) {
                                        root.confirmSelection()
                                        } else {
                                            root.selectedIndex =
                                            thumbnailCard.index

                                            root.schedulePreview()
                                            keyboardTarget.forceActiveFocus()
                                        }
                                }
                            }
                        }
                    }
                }
            }

            // Previous wallpaper

            Rectangle {
                anchors.left: parent.left
                anchors.verticalCenter: parent.verticalCenter
                anchors.leftMargin: 11

                width: 29
                height: 29
                radius: 15

                color: "#20FFFFFF"

                Text {
                    anchors.centerIn: parent

                    text: "‹"
                    color: "#FFFFFF"
                    font.pixelSize: 23
                }

                MouseArea {
                    anchors.fill: parent
                    cursorShape: Qt.PointingHandCursor

                    onClicked: root.moveSelection(-1)
                }
            }

            // Next wallpaper

            Rectangle {
                anchors.right: parent.right
                anchors.verticalCenter: parent.verticalCenter
                anchors.rightMargin: 11

                width: 29
                height: 29
                radius: 15

                color: "#20FFFFFF"

                Text {
                    anchors.centerIn: parent

                    text: "›"
                    color: "#FFFFFF"
                    font.pixelSize: 23
                }

                MouseArea {
                    anchors.fill: parent
                    cursorShape: Qt.PointingHandCursor

                    onClicked: root.moveSelection(1)
                }
            }
        }

        // Bottom controls

        Row {
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.bottom: parent.bottom
            anchors.bottomMargin: 27

            spacing: 23
            z: 20

            Text {
                text: "←  →"
                color: "#FFFFFF"

                font.pixelSize: 10
                font.weight: Font.DemiBold

                opacity: 0.8
            }

            Text {
                text: "SELECT"
                color: "#FFFFFF"

                font.pixelSize: 9
                font.letterSpacing: 1
                opacity: 0.65
            }

            Rectangle {
                width: 1
                height: 12
                color: "#55FFFFFF"
            }

            Text {
                text: "ENTER  APPLY"

                color: root.accentColor

                font.pixelSize: 9
                font.weight: Font.Bold
                font.letterSpacing: 1
            }

            Rectangle {
                width: 1
                height: 12
                color: "#55FFFFFF"
            }

            Text {
                text: "ESC  CANCEL"

                color: "#D0FFFFFF"

                font.pixelSize: 9
                font.letterSpacing: 1
            }

            Rectangle {
                width: 1
                height: 12
                color: "#55FFFFFF"
            }

            Text {
                text: "+ ADD"

                color: root.accentColor

                font.pixelSize: 9
                font.weight: Font.Bold
                font.letterSpacing: 1

                MouseArea {
                    anchors.fill: parent
                    anchors.margins: -10

                    cursorShape: Qt.PointingHandCursor

                    onClicked: wallpaperFileDialog.open()
                }
            }

            Text {
                text: "LIBRARY"
                color: "#FFFFFF"
                font.pixelSize: 9
                font.weight: Font.Bold
                font.letterSpacing: 1

                MouseArea {
                    anchors.fill: parent
                    anchors.margins: -10
                    cursorShape: Qt.PointingHandCursor
                    onClicked: root.libraryOpen = true
                }
            }
        }

        // Loading indicator

        Rectangle {
            anchors.centerIn: parent

            width: 180
            height: 42

            radius: 14

            color: "#D9161C27"

            visible: root.loading
            z: 100

            Text {
                anchors.centerIn: parent

                text: "Loading collection..."

                color: "#FFFFFF"
                font.pixelSize: 11
            }
        }

        // Applying / restoring indicator

        Rectangle {
            anchors.centerIn: parent

            width: 190
            height: 44

            radius: 14

            color: "#E0161C27"

            visible: root.closing
            z: 110

            Text {
                anchors.centerIn: parent

                text: root.cancelRequested
                ? "Restoring wallpaper..."
                : "Applying wallpaper..."

                color: "#FFFFFF"
                font.pixelSize: 11
            }
        }
    }


    WallpaperLibraryPanel {
        anchors.fill: parent
        themeTokens: root.themeTokens
        z: 200
        visible: root.libraryOpen
        selectedWallpaper: root.selectedPath()
        onClosed: root.libraryOpen = false
        onWallpaperImported: (path) => root.addWallpaper(path)
    }
}
