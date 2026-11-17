
import Quickshell
import Quickshell.Io
import Quickshell.Wayland
import QtQuick
import QtQuick.Dialogs

PanelWindow {
    id: root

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

    property var wallpapers: []
    property int selectedIndex: 0
    property string previousWallpaper: ""
    property bool loading: true
    property bool closing: false
    property bool previewBusy: false
    property string pendingPreview: ""

    // DESIGN SETTINGS
    property color accentColor: "#36D6C5"
    property real cardSkew: -0.28
    property int visibleCards: 5
    property int cardWidth: 290
    property int cardHeight: 340
    property int cardSpacing: 190

    property string mascotPath:
        "/home/yujruu/.config/yujruu-os/assets/slime-headphones.png"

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
        if (selectedPath() === "")
            return

        pendingPreview = selectedPath()
        previewDebounce.restart()
    }

    function startPreview(path) {
        if (path === "" || closing)
            return

        if (previewBusy) {
            pendingPreview = path
            return
        }

        previewBusy = true
        previewWallpaper.imagePath = path
        previewWallpaper.running = true
    }

    function confirmSelection() {
        if (wallpapers.length === 0 || closing)
            return

        closing = true
        saveWallpaper.imagePath = selectedPath()
        saveWallpaper.running = true
    }

    function cancelSelection() {
        if (closing)
            return

        closing = true

        if (previousWallpaper !== "") {
            restoreWallpaper.imagePath = previousWallpaper
            restoreWallpaper.running = true
        }

        root.visible = false
    }

    function refreshCache() {
        loading = true
        cacheWallpapers.running = true
    }

    Component.onCompleted: {
        loadStatus.running = true
        keyboardTarget.forceActiveFocus()
    }

    Process {
        id: loadStatus

        command: [
            "python",
            "/home/yujruu/Projects/yujruu-os/core/wallpaper/wallpaper.py",
            "status"
        ]

        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    const data = JSON.parse(text)
                    root.previousWallpaper =
                        data.currentWallpaper || ""
                } catch (error) {
                    console.error("Status error:", error)
                }

                cacheWallpapers.running = true
            }
        }
    }

    Process {
        id: cacheWallpapers

        command: [
            "python",
            "/home/yujruu/Projects/yujruu-os/core/wallpaper/wallpaper.py",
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
    }

    Process {
        id: previewWallpaper

        property string imagePath: ""

        command: [
            "awww", "img",
            "--transition-type", "fade",
            "--transition-duration", "1.2",
            imagePath
        ]

        onExited: (exitCode, exitStatus) => {
            root.previewBusy = false

            if (root.pendingPreview !== "") {
                const next = root.pendingPreview
                root.pendingPreview = ""

                if (next !== imagePath)
                    root.startPreview(next)
            }
        }
    }

    Process {
        id: restoreWallpaper

        property string imagePath: ""

        command: [
            "awww", "img",
            "--transition-type", "fade",
            "--transition-duration", "1.2",
            imagePath
        ]
    }

    Process {
        id: saveWallpaper

        property string imagePath: ""

        command: [
            "python",
            "/home/yujruu/Projects/yujruu-os/core/wallpaper/wallpaper.py",
            "apply",
            imagePath
        ]

        onExited: (exitCode, exitStatus) => {
            if (exitCode === 0) {
                root.visible = false
            } else {
                root.closing = false
                console.error("Could not apply wallpaper")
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
            root.refreshCache()
        }
    }

    Timer {
        id: previewDebounce

        interval: 120
        repeat: false

        onTriggered: {
            root.startPreview(root.selectedPath())
        }
    }

    Item {
        id: scene
        anchors.fill: parent

        Rectangle {
            anchors.fill: parent
            color: "#A9080D18"
        }

        Rectangle {
            anchors.fill: parent

            gradient: Gradient {
                GradientStop {
                    position: 0
                    color: "#25000000"
                }

                GradientStop {
                    position: 0.5
                    color: "#08000000"
                }

                GradientStop {
                    position: 1
                    color: "#C9000000"
                }
            }
        }

        // BACKGROUND INDEX

        Text {
            anchors.centerIn: parent

            anchors.verticalCenterOffset: -5

            text: root.wallpapers.length > 0
                ? ("0" + (root.selectedIndex + 1)).slice(-2)
                : "00"

            color: root.accentColor

            opacity: 0.13

            font.pixelSize: 245
            font.weight: Font.Black
            font.letterSpacing: -15

            z: 0
        }

        // KEYBOARD INPUT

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

                    root.cancelSelection()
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

        // HEADER

        Column {
            anchors.horizontalCenter: parent.horizontalCenter
            y: parent.height * 0.12

            spacing: 10
            z: 20

            Text {
                anchors.horizontalCenter: parent.horizontalCenter

                text: "YUJRUU OS  /  PERSONALIZATION"

                color: root.accentColor
                font.pixelSize: 11
                font.letterSpacing: 4
                font.weight: Font.Bold
            }

            Text {
                anchors.horizontalCenter: parent.horizontalCenter

                text: root.loading
                    ? "Preparing wallpapers"
                    : "Choose your atmosphere"

                color: "#F1F4FA"
                font.pixelSize: 27
                font.weight: Font.DemiBold
            }

            Text {
                anchors.horizontalCenter: parent.horizontalCenter

                text: root.wallpapers.length + " WALLPAPERS AVAILABLE"

                color: "#82909F"
                font.pixelSize: 10
                font.letterSpacing: 2
            }
        }

        // CAROUSEL

        Item {
            id: carousel

            width: parent.width
            height: 430

            anchors.centerIn: parent
            anchors.verticalCenterOffset: 15

            clip: false
            z: 10

            Repeater {
                model: root.wallpapers.length

                delegate: Item {
                    id: card

                    required property int index

                    property int distance:
                        index - root.selectedIndex

                    property bool isSelected:
                        distance === 0

                    width: root.cardWidth
                    height: root.cardHeight

                    x: carousel.width / 2
                       - width / 2
                       + distance * root.cardSpacing

                    y: 35 + (isSelected ? -8 : 18)

                    z: 100 - Math.abs(distance)

                    scale: isSelected ? 1.08 : 0.88

                    opacity: Math.abs(distance) > 2
                        ? 0
                        : (isSelected ? 1 : 0.68)

                    visible: Math.abs(distance) <= 2

                    Behavior on x {
                        NumberAnimation {
                            duration: 480
                            easing.type: Easing.OutCubic
                        }
                    }

                    Behavior on y {
                        NumberAnimation {
                            duration: 480
                            easing.type: Easing.OutCubic
                        }
                    }

                    Behavior on scale {
                        NumberAnimation {
                            duration: 480
                            easing.type: Easing.OutCubic
                        }
                    }

                    Behavior on opacity {
                        NumberAnimation {
                            duration: 350
                            easing.type: Easing.OutCubic
                        }
                    }

                    // SHADOW

                    Rectangle {
                        anchors.fill: parent
                        anchors.topMargin: 12
                        anchors.leftMargin: 8
                        anchors.rightMargin: 8

                        radius: 14
                        color: "#A0000000"

                        transform: Matrix4x4 {
                            matrix: Qt.matrix4x4(
                                1, root.cardSkew, 0, 0,
                                0, 1, 0, 0,
                                0, 0, 1, 0,
                                0, 0, 0, 1
                            )
                        }
                    }

                    // WALLPAPER CARD

                    Rectangle {
                        id: cardSurface

                        anchors.fill: parent

                        color: "#171E29"
                        radius: 14

                        clip: true

                        transform: Matrix4x4 {
                            matrix: Qt.matrix4x4(
                                1, root.cardSkew, 0, 0,
                                0, 1, 0, 0,
                                0, 0, 1, 0,
                                0, 0, 0, 1
                            )
                        }

                        border.width: card.isSelected ? 2 : 1

                        border.color: card.isSelected
                            ? root.accentColor
                            : "#55FFFFFF"

                        Image {
                            anchors.fill: parent
                            anchors.margins: 3

                            source: "file://" +
                                root.wallpapers[card.index].thumbnail

                            fillMode: Image.PreserveAspectCrop

                            asynchronous: true
                            cache: true
                            smooth: true
                        }

                        // DARK IMAGE OVERLAY

                        Rectangle {
                            anchors.fill: parent

                            color: card.isSelected
                                ? "#08000000"
                                : "#50000000"
                        }

                        // BOTTOM GRADIENT

                        Rectangle {
                            anchors.left: parent.left
                            anchors.right: parent.right
                            anchors.bottom: parent.bottom

                            height: 85

                            gradient: Gradient {
                                GradientStop {
                                    position: 0
                                    color: "#00000000"
                                }

                                GradientStop {
                                    position: 1
                                    color: "#E8000000"
                                }
                            }
                        }

                        // IMAGE NAME

                        Text {
                            anchors.left: parent.left
                            anchors.right: parent.right
                            anchors.bottom: parent.bottom

                            anchors.margins: 16

                            text: root.wallpapers[card.index].name

                            color: "#FFFFFF"

                            font.pixelSize: 12
                            font.weight: Font.DemiBold

                            elide: Text.ElideMiddle
                        }

                        MouseArea {
                            anchors.fill: parent

                            cursorShape: Qt.PointingHandCursor

                            onClicked: {
                                if (card.index === root.selectedIndex) {
                                    root.confirmSelection()
                                } else {
                                    root.selectedIndex = card.index
                                    root.schedulePreview()
                                    keyboardTarget.forceActiveFocus()
                                }
                            }
                        }
                    }

                    // SELECTED GLOW

                    Rectangle {
                        anchors.fill: parent

                        color: "transparent"
                        radius: 14

                        border.width: card.isSelected ? 2 : 0
                        border.color: root.accentColor

                        opacity: card.isSelected ? 0.9 : 0

                        transform: Matrix4x4 {
                            matrix: Qt.matrix4x4(
                                1, root.cardSkew, 0, 0,
                                0, 1, 0, 0,
                                0, 0, 1, 0,
                                0, 0, 0, 1
                            )
                        }

                        Behavior on opacity {
                            NumberAnimation {
                                duration: 300
                            }
                        }
                    }
                }
            }

            // OPTIONAL MASCOT

            Image {
                id: mascot

                source: "file://" + root.mascotPath

                width: 85
                height: 85

                x: carousel.width / 2 - width / 2
                y: -48

                z: 200

                fillMode: Image.PreserveAspectFit
                smooth: true

                visible: status === Image.Ready

                SequentialAnimation on y {
                    running: mascot.visible
                    loops: Animation.Infinite

                    NumberAnimation {
                        to: -58
                        duration: 1000
                        easing.type: Easing.InOutSine
                    }

                    NumberAnimation {
                        to: -48
                        duration: 1000
                        easing.type: Easing.InOutSine
                    }
                }
            }
        }

        // FOOTER

        Column {
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.bottom: parent.bottom

            anchors.bottomMargin: 75

            spacing: 20
            z: 30

            Text {
                anchors.horizontalCenter: parent.horizontalCenter

                text: root.wallpapers.length > 0
                    ? (root.selectedIndex + 1)
                      + "  /  " + root.wallpapers.length
                    : "NO WALLPAPERS"

                color: root.accentColor

                font.pixelSize: 13
                font.weight: Font.Bold
                font.letterSpacing: 3
            }

            Row {
                anchors.horizontalCenter: parent.horizontalCenter

                spacing: 35

                Text {
                    text: "←  →   NAVIGATE"
                    color: "#BBC5D3"
                    font.pixelSize: 11
                    font.letterSpacing: 1
                }

                Text {
                    text: "ENTER   APPLY"
                    color: "#FFFFFF"
                    font.pixelSize: 11
                    font.weight: Font.Bold
                    font.letterSpacing: 1
                }

                Text {
                    text: "ESC   CANCEL"
                    color: "#BBC5D3"
                    font.pixelSize: 11
                    font.letterSpacing: 1
                }

                Text {
                    text: "+ ADD WALLPAPER"

                    color: root.accentColor

                    font.pixelSize: 11
                    font.weight: Font.Bold
                    font.letterSpacing: 1

                    MouseArea {
                        anchors.fill: parent
                        anchors.margins: -12

                        cursorShape: Qt.PointingHandCursor

                        onClicked: {
                            wallpaperFileDialog.open()
                        }
                    }
                }
            }
        }
    }
}
