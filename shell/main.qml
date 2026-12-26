import Quickshell
import Quickshell.Wayland
import Quickshell.Io
import QtQuick
import "../apps/launcher" as LauncherModule
import "../apps/wallpaper" as WallpaperModule
import "../apps/settings" as SettingsModule
import "." as ShellModule
import "components" as Components
import "services" as Services

ShellRoot {
    id: root

    property string clockText: Qt.formatDateTime(new Date(), "hh:mm")
    property string dateText: Qt.formatDateTime(new Date(), "ddd, d MMM")
    property color accentColor: themeService.tokens["accent.primary"] || "#AC8FAB"
    property bool fullExperienceEnabled: true
    property string homeDirectory: String(Quickshell.env("HOME") || "")
    property string requestedStateHome: String(Quickshell.env("XDG_STATE_HOME") || "")
    property string stateHome: root.requestedStateHome.startsWith("/") ? root.requestedStateHome : (root.homeDirectory + "/.local/state")

    function openLauncher() { launcher.openLauncher() }
    function openWallpaper() { wallpaperCenter.openCenter() }
    function openSettings() {
        settingsWindow.visible = true
        settingsWindow.raise()
        settingsWindow.requestActivate()
    }
    function openWorkspaceOverview() { if (root.fullExperienceEnabled) workspaceOverview.open() }
    function openWidgets() { if (root.fullExperienceEnabled) widgetsPanel.visible = true }
    function openDesktopLayouts() { if (root.fullExperienceEnabled) { desktopLayouts.visible = true; desktopLayouts.refresh() } }
    function openNotifications() {
        notificationCenter.visible = true
        notificationService.markAllRead()
    }
    function openQuickSettings() {
        quickSettings.visible = true
        quickSettings.refresh()
    }
    function openSmartLayouts() {
        if (!root.fullExperienceEnabled) return
        smartLayoutPanel.visible = true
        smartLayoutPanel.refresh()
    }
    function openSessionDrawer() {
        sessionDrawer.visible = true
        sessionDrawer.refresh()
    }

    function handleEdgeAction(action) {
        if (action === "launcher") openLauncher()
        else if (action === "workspace") openWorkspaceOverview()
        else if (action === "quicksettings") openQuickSettings()
        else if (action === "notifications") openNotifications()
        else if (action === "widgets") openWidgets()
        else if (action === "wallpaper") openWallpaper()
        else if (action === "settings") openSettings()
    }

    Timer {
        interval: 1000
        repeat: true
        running: true
        onTriggered: {
            root.clockText = Qt.formatDateTime(new Date(), "hh:mm")
            root.dateText = Qt.formatDateTime(new Date(), "ddd, d MMM")
        }
    }

    FileView {
        id: experienceModeState
        path: root.stateHome + "/yujruu-os/experience-mode.json"
        watchChanges: true
        onLoaded: {
            try {
                const state = JSON.parse(text())
                root.fullExperienceEnabled = state.fullExperienceEnabled !== false
                if (!root.fullExperienceEnabled) {
                    widgetsPanel.visible = false
                    desktopLayouts.visible = false
                    smartLayoutPanel.visible = false
                    workspaceOverview.visible = false
                }
            } catch (error) {
                console.warn("Experience mode state is invalid; keeping the Full Experience default:", error)
            }
        }
        onFileChanged: reload()
    }

    Services.ThemeService {
        id: themeService
    }

    Services.NotificationService {
        id: notificationService
    }

    Services.WindowService {
        id: windowService
    }

    LauncherModule.Launcher {
        id: launcher
        themeTokens: themeService.tokens
    }

    WallpaperModule.WallpaperCenter {
        id: wallpaperCenter
        accentColor: root.accentColor
        themeTokens: themeService.tokens
    }

    SettingsModule.Settings {
        id: settingsWindow
        themeTokens: themeService.tokens
        notificationService: notificationService
        onOpenNotificationCenterRequested: root.openNotifications()
    }

    Components.NotificationCenter {
        id: notificationCenter
        notificationService: notificationService
        themeTokens: themeService.tokens
    }

    Components.NotificationPopups {
        notificationService: notificationService
    }

    Components.WorkspaceOverview {
        id: workspaceOverview
        themeTokens: themeService.tokens
        windowService: windowService
    }

    Components.DesktopWidgets {
        id: widgetsPanel
        themeTokens: themeService.tokens
        clockText: root.clockText
        dateText: root.dateText
    }

    Components.DesktopLayoutPanel {
        id: desktopLayouts
        themeTokens: themeService.tokens
        onLayoutApplied: (widgets) => { widgetsPanel.widgetVisibility = widgets }
        onReducedMotionChanged: (enabled) => { themeService.reducedMotion = enabled }
    }

    Components.SmartLayoutPanel {
        id: smartLayoutPanel
        themeTokens: themeService.tokens
    }

    Components.SessionDrawer {
        id: sessionDrawer
        themeTokens: themeService.tokens
    }

    Components.QuickSettingsPanel {
        id: quickSettings
        notificationService: notificationService
        themeTokens: themeService.tokens
    }

    Connections {
        target: quickSettings
        function onOpenLauncherRequested() { root.openLauncher() }
        function onOpenWallpaperRequested() { root.openWallpaper() }
        function onOpenSettingsRequested() { root.openSettings() }
        function onOpenWorkspaceRequested() { root.openWorkspaceOverview() }
        function onOpenWidgetsRequested() { root.openWidgets() }
        function onOpenSmartLayoutsRequested() { root.openSmartLayouts() }
        function onOpenNotificationsRequested() { root.openNotifications() }
    }

    Variants {
        model: Quickshell.screens
        delegate: Component {
            PanelWindow {
                required property var modelData
                screen: modelData
                anchors {
                    top: true
                    left: true
                    right: true
                }
                anchors.leftMargin: 66
                implicitHeight: 62
                color: "transparent"
                exclusiveZone: 62

                Rectangle {
                    anchors.fill: parent
                    color: themeService.tokens["background.sidebar"] || "#101014"
                    border.color: themeService.tokens["border.default"] || "#302B35"
                    border.width: 1

                    Row {
                        anchors.fill: parent
                        anchors.leftMargin: 18
                        anchors.rightMargin: 16
                        spacing: 12

                        Column {
                            anchors.verticalCenter: parent.verticalCenter
                            spacing: 2
                            Text {
                                text: "YUJRuu OS"
                                color: themeService.tokens["text.primary"] || "#F4F4F5"
                                font.pixelSize: 12
                                font.bold: true
                                font.letterSpacing: 1.5
                            }
                            Text {
                                text: "INTELLIGENT SYSTEM"
                                color: "#827A89"
                                font.pixelSize: 7
                                font.letterSpacing: 1.2
                            }
                        }

                        Item { width: Math.max(0, (parent.width - 780) / 2); height: 1 }

                        Components.DynamicIsland {
                            visible: root.fullExperienceEnabled
                            anchors.verticalCenter: parent.verticalCenter
                            notificationService: notificationService
                            themeTokens: themeService.tokens
                            reducedMotion: themeService.reducedMotion
                            accentColor: root.accentColor
                            surfaceColor: themeService.tokens["surface.card"] || "#17171d"
                            textColor: themeService.tokens["text.primary"] || "#f3eff5"
                            mutedColor: themeService.tokens["text.secondary"] || "#aaa3b0"
                            onOpenQuickSettingsRequested: root.openQuickSettings()
                        }

                        Item { width: Math.max(0, (parent.width - 780) / 2); height: 1 }

                        Text {
                            anchors.verticalCenter: parent.verticalCenter
                            text: root.dateText + "   " + root.clockText
                            color: "#A1A1AA"
                            font.pixelSize: 9
                        }

                        Rectangle {
                            visible: root.fullExperienceEnabled
                            width: 34; height: 34; radius: 10
                            anchors.verticalCenter: parent.verticalCenter
                            color: "#211D26"
                            Text { anchors.centerIn: parent; text: "▦"; color: "#D9D1DE"; font.pixelSize: 16 }
                            MouseArea { anchors.fill: parent; onClicked: root.openWorkspaceOverview() }
                        }

                        Rectangle {
                            visible: root.fullExperienceEnabled
                            width: 34; height: 34; radius: 10
                            anchors.verticalCenter: parent.verticalCenter
                            color: "#211D26"
                            Text { anchors.centerIn: parent; text: "◷"; color: "#D9D1DE"; font.pixelSize: 16 }
                            MouseArea { anchors.fill: parent; onClicked: root.openWidgets() }
                        }

                        Rectangle {
                            width: 34; height: 34; radius: 10
                            anchors.verticalCenter: parent.verticalCenter
                            color: "#211D26"
                            Text { anchors.centerIn: parent; text: "♧"; color: "#D9D1DE"; font.pixelSize: 15 }
                            MouseArea { anchors.fill: parent; onClicked: root.openNotifications() }
                            Rectangle {
                                visible: notificationService.unreadCount > 0
                                width: 7; height: 7; radius: 4
                                color: "#AC8FAB"
                                anchors.right: parent.right
                                anchors.top: parent.top
                                anchors.margins: 4
                            }
                        }

                        Rectangle {
                            width: 36; height: 36; radius: 11
                            anchors.verticalCenter: parent.verticalCenter
                            color: "#29232D"
                            border.color: "#514455"
                            Text { anchors.centerIn: parent; text: "☷"; color: "#E5DCE9"; font.pixelSize: 17 }
                            MouseArea { anchors.fill: parent; onClicked: root.openQuickSettings() }
                        }

                        Rectangle {
                            width: 36; height: 36; radius: 11
                            anchors.verticalCenter: parent.verticalCenter
                            color: "#211D26"
                            border.color: themeService.tokens["border.default"] || "#302C36"
                            Text { anchors.centerIn: parent; text: "▤"; color: themeService.tokens["text.primary"] || "#F4F4F5"; font.pixelSize: 16 }
                            MouseArea { anchors.fill: parent; onClicked: root.openDesktopLayouts() }
                        }

                        Rectangle {
                            width: 36; height: 36; radius: 11
                            anchors.verticalCenter: parent.verticalCenter
                            color: "#211D26"
                            border.color: themeService.tokens["border.default"] || "#302C36"
                            Text { anchors.centerIn: parent; text: "⏻"; color: themeService.tokens["text.primary"] || "#F4F4F5"; font.pixelSize: 17 }
                            MouseArea { anchors.fill: parent; onClicked: root.openSessionDrawer() }
                        }
                    }
                }
            }
        }
    }

    Variants {
        model: Quickshell.screens
        delegate: Component {
            Components.EdgePanel {
                required property var modelData
                targetScreen: modelData
                themeTokens: themeService.tokens
                onActionRequested: action => root.handleEdgeAction(action)
            }
        }
    }

    Variants {
        model: Quickshell.screens
        delegate: Component {
            ShellModule.Dock {
                required property var modelData
                targetScreen: modelData
                windowService: windowService
                themeTokens: themeService.tokens
                onSettingsRequested: root.openSettings()
            }
        }
    }

    Process {
        id: wallpaperScheduler
        command: ["python3", decodeURIComponent(Qt.resolvedUrl("../core/wallpaper/scheduler.py").toString().replace("file://", ""))]
    }

    Timer {
        interval: 300000
        repeat: true
        running: true
        onTriggered: {
            if (!wallpaperScheduler.running)
                wallpaperScheduler.running = true
        }
    }

    Component.onCompleted: wallpaperScheduler.running = true
}
