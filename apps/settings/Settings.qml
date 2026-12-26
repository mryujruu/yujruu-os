
import Quickshell
import Quickshell.Io
import QtQuick
import QtQuick.Controls
import QtQuick.Dialogs
import "." as SettingsComponents

FloatingWindow {
    id: root

    visible: false
    title: "Yujruu Settings"
    implicitWidth: 1000
    implicitHeight: 680
    color: "transparent"

    // STATE
    property bool loadingAppearance: true
    property bool isLight: false
    property string accentColor: "#AC8FAB"
    property string themePreset: "deep-dark"
    property real transparency: 0.95
    property real blurAmount: 20
    property int currentPage: 0
    property var integrationSnapshot: ({})
    property bool integrationsLoading: false
    property string integrationMessage: ""
    property bool powerProfileAvailable: false
    property string powerProfileMessage: "Checking power-profile support…"
    property string serviceResultMessage: ""
    property string appearanceMessage: ""
    property bool appearanceSavePending: false
    property bool blurApplyPending: false
    property string servicesMessage: ""
    property var notificationService: null

    signal openNotificationCenterRequested()

    property string homeDirectory: String(Quickshell.env("HOME") || "")
    property string requestedConfigHome: String(Quickshell.env("XDG_CONFIG_HOME") || "")
    property string configHome: root.requestedConfigHome.startsWith("/") ? root.requestedConfigHome : (root.homeDirectory + "/.config")

    function projectFile(relativePath) {
        return decodeURIComponent(Qt.resolvedUrl(relativePath).toString().replace("file://", ""))
    }

    // CHROMATIC ENGINE
    property var chromaticPalette: ({})
    property bool chromaticEnabled: false
    property var themeTokens: ({})
    property var customThemes: []
    property string customThemeName: ""
    property string selectedCustomThemeName: ""
    property string customThemeMessage: ""
    property string pendingCustomThemeAction: "manage"
    property var customPaletteDraft: ({
        background: "#09090B", sidebar: "#101014", surface: "#18181D",
        elevated: "#202027", text: "#F4F4F5", secondary: "#A1A1AA",
        muted: "#77727D", accent: "#AC8FAB"
    })

    function refreshCustomThemes() {
        if (!customThemeReader.running)
            customThemeReader.running = true
    }

    function runCustomTheme(args, action) {
        if (customThemeAction.running) return
        pendingCustomThemeAction = action || "manage"
        customThemeAction.command = ["python3", root.projectFile("../../core/theme/presets.py")].concat(args)
        customThemeAction.running = true
    }

    function refreshPaletteDraft() {
        customPaletteDraft = currentThemeColors()
    }

    function restoreDefaultAppearance() {
        root.loadingAppearance = true
        root.isLight = false
        root.accentColor = "#AC8FAB"
        root.themePreset = "deep-dark"
        root.transparency = 0.95
        root.blurAmount = 20
        root.chromaticPalette = ({})
        root.chromaticEnabled = false
        root.loadingAppearance = false
        root.customPaletteDraft = ({
            background: "#09090B", sidebar: "#101014", surface: "#18181D",
            elevated: "#202027", text: "#F4F4F5", secondary: "#A1A1AA",
            muted: "#77727D", accent: "#AC8FAB"
        })
        root.saveTimer.restart()
    }

    function applyPaletteDraft() {
        const name = root.customThemeName.trim() || "Custom Palette"
        root.runCustomTheme(["save", name, JSON.stringify(root.customPaletteDraft)], "apply")
    }

    function applyCustomTheme(item) {
        if (!item || !item.colors) return
        root.loadingAppearance = true
        root.themePreset = "chromatic"
        root.isLight = false
        root.chromaticEnabled = true
        root.chromaticPalette = Object.assign({}, item.colors, {enabled: true, autoExtract: false})
        root.accentColor = item.colors.accent
        root.customPaletteDraft = Object.assign({}, item.colors)
        root.loadingAppearance = false
        saveTimer.restart()
        customThemeMessage = "Applied " + item.name
    }

    function currentThemeColors() {
        const hex = value => String(value).toUpperCase().slice(-7)
        const palette = root.chromaticPalette || ({})
        return {
            background: palette.background || hex(root.backgroundBaseColor),
            sidebar: palette.sidebar || hex(root.sidebarBaseColor),
            surface: palette.surface || hex(root.cardBaseColor),
            elevated: palette.elevated || hex(root.cardBaseColor),
            text: palette.text || hex(root.mainTextColor),
            secondary: palette.secondary || hex(root.secondaryTextColor),
            muted: palette.muted || hex(root.secondaryTextColor),
            accent: root.accentColor
        }
    }

    // POWER PROFILES
    property string currentProfile: "balanced"
    property string pendingProfile: ""

    // BACKGROUND SERVICES
    property var backgroundServices: []
    property string serviceFilter: "All"
    property string serviceSearch: ""
    property bool servicesLoading: false
    property string pendingService: ""
    property string pendingAction: ""

    function refreshServices() {
        if (!servicesReader.running) {
            servicesLoading = true
            servicesMessage = "Refreshing service inventory…"
            servicesReader.running = true
        }
    }

    function refreshProfile() {
        if (!profileReader.running)
            profileReader.running = true
    }

    function refreshIntegrations() {
        if (!integrationReader.running) {
            integrationsLoading = true
            integrationReader.running = true
        }
    }

    function runIntegration(args) {
        if (integrationAction.running) return
        integrationAction.command = ["python3", root.projectFile("../../core/integrations/desktop.py")].concat(args)
        integrationAction.running = true
        integrationMessage = "Applying change…"
    }

    function selectProfile(profile) {
        if (root.currentProfile === profile || !root.powerProfileAvailable || profileSetter.running)
            return

        root.pendingProfile = profile
        root.powerProfileMessage = "Applying " + profile.replace("-", " ") + "…"
        profileSetter.running = true
    }

    // SINGLE INSTANCE IPC
    IpcHandler {
        target: "yujruuSettings"

        function open() {
            root.currentPage = 0
            root.visible = false

            Qt.callLater(function() {
                root.visible = true
                root.raise()
                root.requestActivate()
            })
        }
    }


    // COLORS
    // Deep Dark palette — independent from Chromatic wallpaper colors.

    property color backgroundBaseColor: themeTokens["background.canvas"] || (isLight ? "#edf1f8" : "#09090B")
    property color sidebarBaseColor: themeTokens["background.sidebar"] || (isLight ? "#f8faff" : "#101014")
    property color cardBaseColor: themeTokens["surface.card"] || (isLight ? "#ffffff" : "#18181D")
    property color mainTextColor: themeTokens["text.primary"] || (isLight ? "#202738" : "#F4F4F5")
    property color secondaryTextColor: themeTokens["text.secondary"] || (isLight ? "#68748a" : "#A1A1AA")
    property color accent: themeTokens["accent.primary"] || accentColor

    property color backgroundSurfaceColor: Qt.rgba(
        backgroundBaseColor.r,
        backgroundBaseColor.g,
        backgroundBaseColor.b,
        transparency
    )

    property color sidebarSurfaceColor: Qt.rgba(
        sidebarBaseColor.r,
        sidebarBaseColor.g,
        sidebarBaseColor.b,
        transparency
    )

    property color cardSurfaceColor: Qt.rgba(
        cardBaseColor.r,
        cardBaseColor.g,
        cardBaseColor.b,
        transparency
    )

    function loadAppearance(rawText) {
        try {
            const data = JSON.parse(rawText)

            root.loadingAppearance = true

            if (typeof data.isLight === "boolean")
                root.isLight = data.isLight

            if (typeof data.themePreset === "string")
                root.themePreset = data.themePreset

            if (typeof data.accentColor === "string")
                root.accentColor = data.accentColor

            if (typeof data.transparency === "number" && Number.isFinite(data.transparency))
                root.transparency = Math.max(0.3, Math.min(1.0, data.transparency))

            if (typeof data.blurAmount === "number" && Number.isFinite(data.blurAmount))
                root.blurAmount = Math.max(0, Math.min(40, data.blurAmount))

            if (data.chromatic && typeof data.chromatic === "object" && !Array.isArray(data.chromatic)) {
                root.chromaticPalette = data.chromatic
                root.chromaticEnabled = data.chromatic.enabled === true
            } else {
                root.chromaticPalette = ({})
                root.chromaticEnabled = false
            }

            root.loadingAppearance = false
            root.refreshPaletteDraft()
            blurApplyTimer.restart()

        } catch (error) {
            root.loadingAppearance = false
            console.error("Appearance JSON error:", error)
        }
    }

    FileView {
        id: appearanceFile
        path: root.configHome + "/yujruu-os/appearance.json"
        watchChanges: true
        onLoaded: {
            root.loadAppearance(text())
            root.refreshCustomThemes()
        }
        onFileChanged: reload()
    }

    Process {
        id: customThemeReader
        command: ["python3", root.projectFile("../../core/theme/presets.py"), "list"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    root.customThemes = JSON.parse(text)
                } catch (error) {
                    root.pendingCustomThemeAction = "manage"
                    root.customThemeMessage = "Could not read custom theme response"
                    console.warn("Custom themes:", error)
                }
            }
        }
    }

    Process {
        id: customThemeAction
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    const result = JSON.parse(text)
                    const action = root.pendingCustomThemeAction
                    if (result.deleted && result.deleted.toLowerCase() === root.selectedCustomThemeName.toLowerCase())
                        root.selectedCustomThemeName = ""
                    if (action === "apply" && result.colors)
                        root.applyCustomTheme(result)
                    root.pendingCustomThemeAction = "manage"
                    root.customThemeMessage = result.name ? (action === "apply" ? "Applied " + result.name : "Saved " + result.name) : "Theme action completed"
                } catch (error) {
                    root.pendingCustomThemeAction = "manage"
                    root.customThemeMessage = "Could not read custom theme action result"
                }
            }
        }
        stderr: StdioCollector {
            id: customThemeErrors
        }
        onExited: (exitCode) => {
            if (exitCode === 0) {
                root.refreshCustomThemes()
            } else {
                root.customThemeMessage = customThemeErrors.text.trim() || "Theme action failed — check the selected file and theme name"
                root.pendingCustomThemeAction = "manage"
            }
        }
    }

    FileDialog {
        id: themeImportDialog
        title: "Import Yujruu Theme"
        nameFilters: ["Yujruu theme files (*.json)"]
        fileMode: FileDialog.OpenFile
        onAccepted: root.runCustomTheme(["import", decodeURIComponent(selectedFile.toString().replace("file://", ""))])
    }

    FileDialog {
        id: themeExportDialog
        title: "Export Yujruu Theme"
        nameFilters: ["Yujruu theme files (*.json)"]
        fileMode: FileDialog.SaveFile
        onAccepted: root.runCustomTheme(["export", root.selectedCustomThemeName, decodeURIComponent(selectedFile.toString().replace("file://", ""))])
    }

    Dialog {
        id: restoreAppearanceDialog
        title: "Restore Default Appearance"
        modal: true
        anchors.centerIn: parent
        standardButtons: Dialog.Yes | Dialog.No
        Label {
            text: "Restore Deep Dark, the default accent, transparency, and blur? Your saved custom themes will not be deleted."
            wrapMode: Text.WordWrap
            color: root.mainTextColor
        }
        onAccepted: root.restoreDefaultAppearance()
    }

    Process {
        id: appearanceWriter

        command: [
            "python3",
            root.projectFile("../../core/appearance.py"),
            "update",
            JSON.stringify({
                accentColor: root.accentColor,
                isLight: root.isLight,
                transparency: root.transparency,
                blurAmount: root.blurAmount,
                themePreset: root.themePreset,
                chromatic: Object.assign({}, root.chromaticPalette, { enabled: root.chromaticEnabled })
            })
        ]
        stderr: StdioCollector { id: appearanceWriterErrors }
        onExited: (exitCode) => {
            if (root.appearanceSavePending) {
                root.appearanceSavePending = false
                Qt.callLater(() => { if (!appearanceWriter.running) appearanceWriter.running = true })
                return
            }
            root.appearanceMessage = exitCode === 0 ? "Appearance saved" : (appearanceWriterErrors.text.trim() || "Could not save appearance settings")
        }
    }

    onThemePresetChanged: {
        if (!loadingAppearance)
            saveTimer.restart()
    }

    onIsLightChanged: {
        if (!loadingAppearance)
            saveTimer.restart()
    }

    onAccentColorChanged: {
        if (!loadingAppearance) {
            if (chromaticEnabled && chromaticPalette && chromaticPalette.accent !== accentColor)
                chromaticPalette = Object.assign({}, chromaticPalette, {accent: accentColor})
            saveTimer.restart()
        }
    }

    onTransparencyChanged: {
        if (!loadingAppearance)
            saveTimer.restart()
    }

    onBlurAmountChanged: {
        if (!loadingAppearance) {
            saveTimer.restart()
            blurApplyTimer.restart()
        }
    }

    Process {
        id: blurApplier

        command: [
            "hyprctl",
            "eval",
            "hl.config({ decoration = { blur = { size = " +
            Math.round(root.blurAmount) +
            " } } })"
        ]
        stderr: StdioCollector { id: blurApplierErrors }
        onExited: (exitCode) => {
            if (root.blurApplyPending) {
                root.blurApplyPending = false
                Qt.callLater(() => { if (!blurApplier.running) blurApplier.running = true })
                return
            }
            root.appearanceMessage = exitCode === 0 ? "Blur applied" : (blurApplierErrors.text.trim() || "Could not apply blur settings")
        }
    }

    Timer {
        id: blurApplyTimer
        interval: 120
        repeat: false

        onTriggered: {
            if (!root.loadingAppearance) {
                if (blurApplier.running) root.blurApplyPending = true
                else blurApplier.running = true
            }
        }
    }

    Timer {
        id: saveTimer
        interval: 400
        repeat: false

        onTriggered: {
            if (!root.loadingAppearance) {
                if (appearanceWriter.running) root.appearanceSavePending = true
                else appearanceWriter.running = true
            }
        }
    }

    // READ CURRENT POWER PROFILE
    Process {
        id: profileReader
        command: ["python3", root.projectFile("../../core/integrations/desktop.py"), "power-profile-get"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    const result = JSON.parse(text)
                    root.powerProfileAvailable = result.available === true
                    if (root.powerProfileAvailable) {
                        root.currentProfile = result.current
                        root.powerProfileMessage = "Power profile support is available"
                    } else {
                        root.powerProfileMessage = result.reason || "Power profiles are unavailable"
                    }
                } catch (error) {
                    root.powerProfileAvailable = false
                    root.powerProfileMessage = "Could not read power-profile status"
                    console.error("Power profile response:", error)
                }
            }
        }
        stderr: StdioCollector { id: profileReaderErrors }
        onExited: (exitCode) => {
            if (exitCode !== 0) {
                root.powerProfileAvailable = false
                root.powerProfileMessage = profileReaderErrors.text.trim() || "Could not query power-profile support"
            }
        }
    }

    // CHANGE POWER PROFILE
    Process {
        id: profileSetter
        command: [
            "python3",
            root.projectFile("../../core/integrations/desktop.py"),
            "power-profile-set",
            root.pendingProfile
        ]
        stderr: StdioCollector { id: profileSetterErrors }
        onExited: (exitCode) => {
            root.powerProfileMessage = exitCode === 0
                ? "Active power profile: " + root.pendingProfile.replace("-", " ")
                : (profileSetterErrors.text.trim() || "The power-profile change failed")
            root.pendingProfile = ""
            root.refreshProfile()
        }
    }

    Process {
        id: integrationReader
        command: ["python3", root.projectFile("../../core/integrations/desktop.py"), "snapshot"]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    root.integrationSnapshot = JSON.parse(text)
                    root.integrationMessage = "System integrations refreshed"
                } catch (error) {
                    root.integrationMessage = "Could not read integration status"
                    console.error("Integration snapshot:", error)
                }
                root.integrationsLoading = false
            }
        }
        stderr: StdioCollector { id: integrationReaderErrors }
        onExited: (exitCode) => {
            if (exitCode !== 0) {
                root.integrationsLoading = false
                root.integrationMessage = integrationReaderErrors.text.trim() || "One or more integrations could not be queried"
            }
        }
    }

    Process {
        id: integrationAction
        stdout: StdioCollector { id: integrationActionOutput }
        stderr: StdioCollector { id: integrationActionErrors }
        onExited: (exitCode) => {
            root.integrationMessage = exitCode === 0
                ? "Change applied"
                : (integrationActionErrors.text.trim() || integrationActionOutput.text.trim() || "The requested change failed")
            root.refreshIntegrations()
        }
    }

    Rectangle {
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        height: 28
        z: 1000
        visible: root.appearanceMessage !== ""
        color: "#18181D"
        Text { anchors.centerIn: parent; text: root.appearanceMessage; color: "#D8CADB"; font.pixelSize: 10 }
    }

    Component.onCompleted: {
        root.refreshProfile()
        root.refreshServices()
        root.refreshIntegrations()
    }

    // BACKGROUND SERVICES READER
    Process {
        id: servicesReader

        command: [
            "python3",
            root.projectFile("../../core/services_monitor.py")
        ]

        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    const result = JSON.parse(text)
                    if (!Array.isArray(result))
                        throw new Error("Service inventory response is not an array")
                    root.backgroundServices = result.filter(service =>
                        service && typeof service === "object"
                        && typeof service.name === "string"
                        && typeof service.description === "string"
                        && typeof service.category === "string"
                        && typeof service.status === "string"
                    )
                    root.servicesMessage = root.backgroundServices.length
                        ? "" : "No service units were returned"
                } catch (error) {
                    console.error("Services JSON error:", error)
                    root.backgroundServices = []
                    root.servicesMessage = "Could not read the service inventory"
                }
                root.servicesLoading = false
            }
        }

        stderr: StdioCollector { id: servicesReaderErrors }
        onExited: (exitCode) => {
            if (exitCode !== 0) {
                root.backgroundServices = []
                root.servicesMessage = servicesReaderErrors.text.trim() || "Service inventory is unavailable"
            } else if (servicesReaderErrors.text.trim()) {
                root.servicesMessage = servicesReaderErrors.text.trim()
            }
            root.servicesLoading = false
        }
    }


    // BACKGROUND SERVICES CONTROLLER
    Process {
        id: serviceController

        stdout: StdioCollector {
            id: serviceControllerStdout
        }

        stderr: StdioCollector {
            id: serviceControllerStderr
        }

        onExited: (exitCode) => {
            const service = root.pendingService
            const action = root.pendingAction

            if (exitCode === 0) {
                root.serviceResultMessage =
                (action === "start" ? "Started " : "Stopped ")
                + service + " successfully."
            } else {
                const errorText = serviceControllerStderr.text.trim()
                || serviceControllerStdout.text.trim()

                root.serviceResultMessage =
                "Failed to " + action + " " + service + ".\n\n"
                + (errorText || "Process exited with code " + exitCode)
            }

            root.pendingService = ""
            root.pendingAction = ""

            root.refreshServices()
            serviceResultDialog.open()
        }
    }

    // SERVICE CONFIRMATION
    Dialog {
        id: serviceConfirmDialog
        title: "Confirm Service Action"
        modal: true
        anchors.centerIn: parent
        standardButtons: Dialog.Yes | Dialog.No

        Label {
            text: "Are you sure you want to "
            + root.pendingAction + " "
            + root.pendingService + "?"

            wrapMode: Text.Wrap
            color: root.mainTextColor
        }

        onAccepted: {
            serviceController.command = [
                "pkexec",
                "/usr/bin/python3",
                root.projectFile("../../core/service_control.py"),
                root.pendingAction,
                root.pendingService
            ]

            serviceController.running = true
        }
    }

    // SERVICE OPERATION RESULT
    Dialog {
        id: serviceResultDialog
        title: "Service Operation Result"
        modal: true
        anchors.centerIn: parent
        standardButtons: Dialog.Ok

        Label {
            text: root.serviceResultMessage
            wrapMode: Text.Wrap
            color: root.mainTextColor
        }
    }


    // MAIN WINDOW
    Rectangle {
        anchors.fill: parent
        radius: 18
        color: root.backgroundSurfaceColor
        border.width: 1
        border.color: Qt.rgba(
            root.accent.r,
            root.accent.g,
            root.accent.b,
            0.2
        )

        Row {
            anchors.fill: parent
            spacing: 0

            // SIDEBAR
            Rectangle {
                width: 230
                height: parent.height
                color: root.sidebarSurfaceColor

                Column {
                    anchors.fill: parent
                    anchors.margins: 20
                    spacing: 12

                    Text {
                        text: "Yujruu OS"
                        color: root.mainTextColor
                        font.pixelSize: 25
                        font.bold: true
                    }

                    Text {
                        text: "SYSTEM SETTINGS"
                        color: root.secondaryTextColor
                        font.pixelSize: 10
                        font.bold: true
                        font.letterSpacing: 1.2
                    }

                    Rectangle {
                        width: parent.width
                        height: 1
                        color: root.secondaryTextColor
                        opacity: 0.2
                    }

                    Repeater {
                        model: ["Appearance", "Display", "System", "About", "Connectivity", "Notifications", "Experience"]

                        delegate: Rectangle {
                            required property string modelData
                            required property int index

                            width: parent.width
                            height: 46
                            radius: 10
                            focus: true
                            activeFocusOnTab: true
                            Accessible.role: Accessible.Button
                            Accessible.name: modelData
                            Keys.onReturnPressed: { root.currentPage = index; if (index === 1 || index === 4) root.refreshIntegrations(); if (index === 6) experienceModePanel.refresh() }
                            Keys.onEnterPressed: { root.currentPage = index; if (index === 1 || index === 4) root.refreshIntegrations(); if (index === 6) experienceModePanel.refresh() }
                            Keys.onSpacePressed: { root.currentPage = index; if (index === 1 || index === 4) root.refreshIntegrations(); if (index === 6) experienceModePanel.refresh() }

                            color: root.currentPage === index
                            ? Qt.rgba(root.accent.r, root.accent.g, root.accent.b, 0.14)
                            : "transparent"

                            Rectangle {
                                width: 3
                                height: 24
                                radius: 2
                                anchors.left: parent.left
                                anchors.verticalCenter: parent.verticalCenter
                                color: root.accent
                                visible: root.currentPage === index
                            }

                            Text {
                                anchors.verticalCenter: parent.verticalCenter
                                anchors.left: parent.left
                                anchors.leftMargin: 14
                                text: modelData
                                color: root.currentPage === index
                                ? root.accent
                                : root.mainTextColor
                                font.pixelSize: 14
                                font.bold: root.currentPage === index
                            }

                            MouseArea {
                                anchors.fill: parent
                                hoverEnabled: true
                                cursorShape: Qt.PointingHandCursor
                                onClicked: {
                                    root.currentPage = index
                                    if (index === 1 || index === 4)
                                        root.refreshIntegrations()
                                    if (index === 6)
                                        experienceModePanel.refresh()
                                }
                            }

                            Behavior on color {
                                ColorAnimation { duration: 160 }
                            }
                        }
                    }
                }
            }

            // CONTENT
            Rectangle {
                width: parent.width - 230
                height: parent.height
                color: "transparent"

                Flickable {
                    anchors.fill: parent
                    anchors.margins: 30
                    contentWidth: width
                    contentHeight: contentColumn.implicitHeight
                    clip: true

                    Column {
                        id: contentColumn
                        width: parent.width
                        spacing: 22

                        // APPEARANCE HEADER
                        Column {
                            width: parent.width
                            spacing: 8
                            visible: root.currentPage === 0

                            Text {
                                text: "Appearance"
                                color: root.mainTextColor
                                font.pixelSize: 28
                                font.bold: true
                            }

                            Text {
                                text: "Customize the look and feel of Yujruu OS."
                                color: root.secondaryTextColor
                                font.pixelSize: 13
                            }
                        }

                        // THEME CARD
                        Rectangle {
                            visible: root.currentPage === 0
                            width: parent.width
                            height: 125
                            radius: 14
                            color: root.cardSurfaceColor
                            border.width: 1
                            border.color: Qt.rgba(
                                root.secondaryTextColor.r,
                                root.secondaryTextColor.g,
                                root.secondaryTextColor.b,
                                0.12
                            )

                            Column {
                                anchors.fill: parent
                                anchors.margins: 18
                                spacing: 14

                                Text {
                                    text: "Theme"
                                    color: root.mainTextColor
                                    font.pixelSize: 17
                                    font.bold: true
                                }

                                Row {
                                    spacing: 10

                                    Repeater {
                                        model: [
                                            { label: "Dark", symbol: "☾", light: false },
                                            { label: "Light", symbol: "☀", light: true }
                                        ]

                                        delegate: Rectangle {
                                            required property var modelData

                                            width: 115
                                            height: 42
                                            radius: 10

                                            color: root.isLight === modelData.light
                                            ? Qt.rgba(root.accent.r, root.accent.g, root.accent.b, 0.16)
                                            : Qt.rgba(
                                                root.secondaryTextColor.r,
                                                root.secondaryTextColor.g,
                                                root.secondaryTextColor.b,
                                                0.06
                                            )

                                            border.width: root.isLight === modelData.light ? 1 : 0
                                            border.color: root.accent

                                            Row {
                                                anchors.centerIn: parent
                                                spacing: 9

                                                Text {
                                                    text: modelData.symbol
                                                    color: root.isLight === modelData.light
                                                    ? root.accent
                                                    : root.secondaryTextColor
                                                    font.pixelSize: 17
                                                }

                                                Text {
                                                    text: modelData.label
                                                    color: root.isLight === modelData.light
                                                    ? root.accent
                                                    : root.mainTextColor
                                                    font.pixelSize: 13
                                                    font.bold: root.isLight === modelData.light
                                                }
                                            }

                                            MouseArea {
                                                anchors.fill: parent
                                                hoverEnabled: true
                                                cursorShape: Qt.PointingHandCursor
                                                onClicked: root.isLight = modelData.light
                                            }

                                            Behavior on color {
                                                ColorAnimation { duration: 160 }
                                            }
                                        }
                                    }
                                }
                            }
                        }

                        // THEME PRESETS
                        Rectangle {
                            visible: root.currentPage === 0
                            width: parent.width
                            height: 126
                            radius: 14
                            color: root.cardSurfaceColor
                            border.width: 1
                            border.color: Qt.rgba(root.secondaryTextColor.r, root.secondaryTextColor.g, root.secondaryTextColor.b, 0.12)

                            Column {
                                anchors.fill: parent
                                anchors.margins: 18
                                spacing: 12
                                Text {
                                    text: "Theme Presets"
                                    color: root.mainTextColor
                                    font.pixelSize: 17
                                    font.bold: true
                                }
                                Row {
                                    width: parent.width
                                    spacing: 8
                                    Repeater {
                                        model: [
                                            { label: "Deep Dark", key: "deep-dark", light: false, accent: "#AC8FAB" },
                                            { label: "Midnight", key: "midnight", light: false, accent: "#91A9FF" },
                                            { label: "Paper", key: "paper", light: true, accent: "#7D5A87" },
                                            { label: "Chromatic", key: "chromatic", light: false, accent: "#AC8FAB" }
                                        ]
                                        delegate: Rectangle {
                                            required property var modelData
                                            width: (parent.width - 24) / 4
                                            height: 44
                                            radius: 9
                                            color: root.themePreset === modelData.key ? Qt.rgba(root.accent.r, root.accent.g, root.accent.b, 0.18) : Qt.rgba(root.secondaryTextColor.r, root.secondaryTextColor.g, root.secondaryTextColor.b, 0.06)
                                            border.width: root.themePreset === modelData.key ? 1 : 0
                                            border.color: root.accent
                                            Text {
                                                anchors.centerIn: parent
                                                text: modelData.label
                                                color: root.themePreset === modelData.key ? root.accent : root.mainTextColor
                                                font.pixelSize: 9
                                                font.bold: root.themePreset === modelData.key
                                            }
                                            MouseArea {
                                                anchors.fill: parent
                                                onClicked: {
                                                    root.themePreset = modelData.key
                                                    root.isLight = modelData.light
                                                    root.chromaticEnabled = modelData.key === "chromatic"
                                                    if (modelData.key !== "chromatic")
                                                        root.accentColor = modelData.accent
                                                    else if (root.chromaticPalette.accent)
                                                        root.accentColor = root.chromaticPalette.accent
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }

                        // CHROMATIC FOLLOW MODE
                        Rectangle {
                            visible: root.currentPage === 0
                            width: parent.width
                            height: 82
                            radius: 14
                            color: root.cardSurfaceColor
                            border.width: 1
                            border.color: Qt.rgba(root.secondaryTextColor.r, root.secondaryTextColor.g, root.secondaryTextColor.b, 0.12)
                            Row {
                                anchors.fill: parent
                                anchors.margins: 18
                                spacing: 12
                                Column {
                                    width: parent.width - 130
                                    anchors.verticalCenter: parent.verticalCenter
                                    spacing: 4
                                    Text { text: "Follow Wallpaper Colors"; color: root.mainTextColor; font.pixelSize: 14; font.bold: true }
                                    Text { text: "Update Chromatic colors when a new wallpaper is applied."; color: root.secondaryTextColor; font.pixelSize: 9; wrapMode: Text.WordWrap }
                                }
                                Rectangle {
                                    width: 112; height: 36; radius: 9
                                    anchors.verticalCenter: parent.verticalCenter
                                    color: root.chromaticPalette.autoExtract === true ? root.accent : "#29232D"
                                    Text {
                                        anchors.centerIn: parent
                                        text: root.chromaticPalette.autoExtract === true ? "FOLLOW ON" : "FOLLOW OFF"
                                        color: root.chromaticPalette.autoExtract === true ? "#17141A" : "#E8E4EA"
                                        font.pixelSize: 8
                                        font.bold: true
                                    }
                                    MouseArea {
                                        anchors.fill: parent
                                        onClicked: {
                                            const enabled = root.chromaticPalette.autoExtract !== true
                                            root.chromaticPalette = Object.assign({}, root.chromaticPalette, {autoExtract: enabled})
                                            if (enabled && !root.chromaticEnabled) {
                                                root.themePreset = "chromatic"
                                                root.chromaticEnabled = true
                                                root.isLight = false
                                            }
                                            root.saveTimer.restart()
                                        }
                                    }
                                }
                            }
                        }

                        // CUSTOM SEMANTIC PALETTE EDITOR
                        Rectangle {
                            visible: root.currentPage === 0
                            width: parent.width
                            height: 270
                            radius: 14
                            color: root.cardSurfaceColor
                            border.width: 1
                            border.color: Qt.rgba(root.secondaryTextColor.r, root.secondaryTextColor.g, root.secondaryTextColor.b, 0.12)
                            Column {
                                anchors.fill: parent
                                anchors.margins: 16
                                spacing: 9
                                Text { text: "Custom Palette Editor"; color: root.mainTextColor; font.pixelSize: 15; font.bold: true }
                                Text { text: "Edit the semantic colors used across the integrated desktop."; color: root.secondaryTextColor; font.pixelSize: 9 }
                                Grid {
                                    width: parent.width
                                    columns: 2
                                    spacing: 7
                                    Repeater {
                                        model: [
                                            {key:"background", label:"Canvas"},
                                            {key:"sidebar", label:"Sidebar"},
                                            {key:"surface", label:"Surface"},
                                            {key:"elevated", label:"Elevated"},
                                            {key:"text", label:"Primary text"},
                                            {key:"secondary", label:"Secondary text"},
                                            {key:"muted", label:"Muted text"},
                                            {key:"accent", label:"Accent"}
                                        ]
                                        delegate: Rectangle {
                                            required property var modelData
                                            width: (parent.width - 7) / 2
                                            height: 31
                                            radius: 7
                                            color: Qt.rgba(root.secondaryTextColor.r, root.secondaryTextColor.g, root.secondaryTextColor.b, 0.06)
                                            Row {
                                                anchors.fill: parent
                                                anchors.leftMargin: 8
                                                anchors.rightMargin: 6
                                                spacing: 6
                                                Text { width: 88; anchors.verticalCenter: parent.verticalCenter; text: modelData.label; color: root.secondaryTextColor; font.pixelSize: 8; elide: Text.ElideRight }
                                                TextInput {
                                                    width: parent.width - 94
                                                    anchors.verticalCenter: parent.verticalCenter
                                                    color: root.mainTextColor
                                                    font.pixelSize: 9
                                                    maximumLength: 7
                                                    text: root.customPaletteDraft[modelData.key] || ""
                                                    onEditingFinished: root.customPaletteDraft = Object.assign({}, root.customPaletteDraft, {[modelData.key]: text.trim()})
                                                }
                                            }
                                        }
                                    }
                                }
                                Row {
                                    spacing: 8
                                    Rectangle {
                                        width: 126; height: 32; radius: 8; color: root.accent
                                        Text { anchors.centerIn: parent; text: "SAVE & APPLY"; color: "#17141A"; font.pixelSize: 8; font.bold: true }
                                        MouseArea { anchors.fill: parent; onClicked: root.applyPaletteDraft() }
                                    }
                                    Rectangle {
                                        width: 90; height: 32; radius: 8; color: root.themeTokens["accent.subtle"] || "#29232D"
                                        Text { anchors.centerIn: parent; text: "RESET DRAFT"; color: root.mainTextColor; font.pixelSize: 8; font.bold: true }
                                        MouseArea { anchors.fill: parent; onClicked: root.refreshPaletteDraft() }
                                    }
                                }
                            }
                        }

                        // CUSTOM THEME LIBRARY
                        Rectangle {
                            visible: root.currentPage === 0
                            width: parent.width
                            height: 260
                            radius: 14
                            color: root.cardSurfaceColor
                            border.width: 1
                            border.color: Qt.rgba(root.secondaryTextColor.r, root.secondaryTextColor.g, root.secondaryTextColor.b, 0.12)
                            Column {
                                anchors.fill: parent
                                anchors.margins: 18
                                spacing: 10
                                Text { text: "Custom Themes"; color: root.mainTextColor; font.pixelSize: 17; font.bold: true }
                                Row {
                                    width: parent.width
                                    spacing: 8
                                    Rectangle {
                                        width: parent.width - 100; height: 36; radius: 8
                                        color: Qt.rgba(root.secondaryTextColor.r, root.secondaryTextColor.g, root.secondaryTextColor.b, 0.06)
                                        TextInput {
                                            anchors.fill: parent; anchors.leftMargin: 10; anchors.rightMargin: 10
                                            verticalAlignment: Text.AlignVCenter
                                            color: root.mainTextColor; font.pixelSize: 10
                                            text: root.customThemeName
                                            onTextChanged: root.customThemeName = text
                                            Text { anchors.fill: parent; text: "Name this theme…"; color: root.secondaryTextColor; font: parent.font; verticalAlignment: Text.AlignVCenter; visible: !parent.text && !parent.activeFocus }
                                        }
                                    }
                                    Rectangle {
                                        width: 82; height: 36; radius: 8; color: root.accent
                                        Text { anchors.centerIn: parent; text: "SAVE"; color: "#17141A"; font.pixelSize: 9; font.bold: true }
                                        MouseArea {
                                            anchors.fill: parent
                                            onClicked: {
                                                if (!root.customThemeName.trim()) { root.customThemeMessage = "Enter a theme name"; return }
                                                root.runCustomTheme(["save", root.customThemeName.trim(), JSON.stringify(root.currentThemeColors())])
                                                root.customThemeName = ""
                                            }
                                        }
                                    }
                                }
                                Row {
                                    spacing: 8
                                    Rectangle {
                                        width: 90; height: 30; radius: 7; color: Qt.rgba(root.secondaryTextColor.r, root.secondaryTextColor.g, root.secondaryTextColor.b, 0.08)
                                        Text { anchors.centerIn: parent; text: "IMPORT"; color: root.mainTextColor; font.pixelSize: 8; font.bold: true }
                                        MouseArea { anchors.fill: parent; onClicked: themeImportDialog.open() }
                                    }
                                    Rectangle {
                                        width: 90; height: 30; radius: 7; color: Qt.rgba(root.secondaryTextColor.r, root.secondaryTextColor.g, root.secondaryTextColor.b, 0.08)
                                        Text { anchors.centerIn: parent; text: "EXPORT SELECTED"; color: root.mainTextColor; font.pixelSize: 8; font.bold: true }
                                        MouseArea { anchors.fill: parent; enabled: root.selectedCustomThemeName.length > 0; onClicked: themeExportDialog.open() }
                                    }
                                    Rectangle {
                                        width: 112; height: 30; radius: 7; color: "#3A2529"
                                        Text { anchors.centerIn: parent; text: "RESET DEFAULT"; color: "#E5B8B8"; font.pixelSize: 8; font.bold: true }
                                        MouseArea { anchors.fill: parent; onClicked: restoreAppearanceDialog.open() }
                                    }
                                }
                                Flickable {
                                    width: parent.width
                                    height: 88
                                    contentWidth: width
                                    contentHeight: customThemeList.implicitHeight
                                    clip: true
                                    Column {
                                        id: customThemeList
                                        width: parent.width
                                        spacing: 5
                                        Repeater {
                                            model: root.customThemes
                                            delegate: Rectangle {
                                                required property var modelData
                                                width: customThemeList.width; height: 34; radius: 7
                                                color: root.selectedCustomThemeName === modelData.name ? Qt.rgba(root.accent.r, root.accent.g, root.accent.b, 0.16) : "transparent"
                                                Row {
                                                    anchors.fill: parent; anchors.leftMargin: 8; anchors.rightMargin: 4; spacing: 5
                                                    Text { width: parent.width - 155; anchors.verticalCenter: parent.verticalCenter; text: modelData.name; color: root.mainTextColor; font.pixelSize: 9; elide: Text.ElideRight }
                                                    Rectangle {
                                                        width: 65; height: 26; radius: 6; anchors.verticalCenter: parent.verticalCenter; color: "#29232D"
                                                        Text { anchors.centerIn: parent; text: "APPLY"; color: "#E8E4EA"; font.pixelSize: 8; font.bold: true }
                                                        MouseArea { anchors.fill: parent; onClicked: { root.selectedCustomThemeName = modelData.name; root.applyCustomTheme(modelData) } }
                                                    }
                                                    Rectangle {
                                                        width: 65; height: 26; radius: 6; anchors.verticalCenter: parent.verticalCenter; color: "#3A2529"
                                                        Text { anchors.centerIn: parent; text: "DELETE"; color: "#E5B8B8"; font.pixelSize: 8; font.bold: true }
                                                        MouseArea { anchors.fill: parent; onClicked: root.runCustomTheme(["delete", modelData.name]) }
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                                Text { text: root.customThemeMessage; color: root.secondaryTextColor; font.pixelSize: 9; elide: Text.ElideRight }
                            }
                        }

                        // ACCENT CARD
                        Rectangle {
                            visible: root.currentPage === 0
                            width: parent.width
                            height: 155
                            radius: 14
                            color: root.cardSurfaceColor
                            border.width: 1
                            border.color: Qt.rgba(
                                root.secondaryTextColor.r,
                                root.secondaryTextColor.g,
                                root.secondaryTextColor.b,
                                0.12
                            )

                            Column {
                                anchors.fill: parent
                                anchors.margins: 18
                                spacing: 14

                                Text {
                                    text: "Accent Color"
                                    color: root.mainTextColor
                                    font.pixelSize: 17
                                    font.bold: true
                                }

                                Row {
                                    spacing: 12

                                    Repeater {
                                        model: [
                                            "#91a9ff",
                                            "#ff6699",
                                            "#36d6c5",
                                            "#e5b96b",
                                            "#bd93f9",
                                            "#50fa7b"
                                        ]

                                        delegate: Rectangle {
                                            required property string modelData

                                            width: 32
                                            height: 32
                                            radius: 16
                                            color: modelData
                                            border.width: root.accentColor === modelData ? 3 : 0
                                            border.color: root.mainTextColor

                                            MouseArea {
                                                anchors.fill: parent
                                                hoverEnabled: true
                                                cursorShape: Qt.PointingHandCursor
                                                onClicked: root.accentColor = modelData
                                            }
                                        }
                                    }
                                }

                                Text {
                                    text: root.accentColor
                                    color: root.secondaryTextColor
                                    font.pixelSize: 12
                                }
                            }
                        }

                        // TRANSPARENCY CARD
                        Rectangle {
                            visible: root.currentPage === 0
                            width: parent.width
                            height: 125
                            radius: 14
                            color: root.cardSurfaceColor
                            border.width: 1
                            border.color: Qt.rgba(
                                root.secondaryTextColor.r,
                                root.secondaryTextColor.g,
                                root.secondaryTextColor.b,
                                0.12
                            )

                            Column {
                                anchors.fill: parent
                                anchors.margins: 18
                                spacing: 12

                                Text {
                                    text: "Transparency"
                                    color: root.mainTextColor
                                    font.pixelSize: 17
                                    font.bold: true
                                }

                                Slider {
                                    id: transparencySlider
                                    width: parent.width
                                    from: 0.3
                                    to: 1.0
                                    value: root.transparency
                                    onMoved: root.transparency = value
                                }

                                Text {
                                    text: Math.round(root.transparency * 100) + "%"
                                    color: root.accent
                                    font.pixelSize: 12
                                }
                            }
                        }

                        // BLUR CARD
                        Rectangle {
                            visible: root.currentPage === 0
                            width: parent.width
                            height: 125
                            radius: 14
                            color: root.cardSurfaceColor
                            border.width: 1
                            border.color: Qt.rgba(
                                root.secondaryTextColor.r,
                                root.secondaryTextColor.g,
                                root.secondaryTextColor.b,
                                0.12
                            )

                            Column {
                                anchors.fill: parent
                                anchors.margins: 18
                                spacing: 12

                                Text {
                                    text: "Blur Amount"
                                    color: root.mainTextColor
                                    font.pixelSize: 17
                                    font.bold: true
                                }

                                Slider {
                                    id: blurSlider
                                    width: parent.width
                                    from: 0
                                    to: 40
                                    value: root.blurAmount
                                    onMoved: root.blurAmount = value
                                }

                                Text {
                                    text: Math.round(root.blurAmount)
                                    color: root.accent
                                    font.pixelSize: 12
                                }
                            }
                        }

                        // DISPLAY PAGE — READ-ONLY CAPABILITY-AWARE INVENTORY
                        Column {
                            visible: root.currentPage === 1
                            width: parent.width
                            spacing: 14

                            Row {
                                width: parent.width
                                Text {
                                    text: "Display"
                                    color: root.mainTextColor
                                    font.pixelSize: 28
                                    font.bold: true
                                }
                                Item { width: Math.max(0, parent.width - 250); height: 1 }
                                Rectangle {
                                    width: 112
                                    height: 36
                                    radius: 9
                                    color: root.accentColor
                                    Text { anchors.centerIn: parent; text: root.integrationsLoading ? "Refreshing…" : "Refresh"; color: "#17171c"; font.pixelSize: 10; font.bold: true }
                                    MouseArea { anchors.fill: parent; enabled: !root.integrationsLoading; onClicked: root.refreshIntegrations() }
                                }
                            }

                            Text {
                                width: parent.width
                                text: "Connected displays reported by Hyprland. This page is informational; it does not change monitor modes or layout."
                                color: root.secondaryTextColor
                                font.pixelSize: 11
                                wrapMode: Text.WordWrap
                            }

                            Text {
                                width: parent.width
                                text: {
                                    const display = root.integrationSnapshot.integrations
                                        ? root.integrationSnapshot.integrations.hyprland : null
                                    if (root.integrationsLoading && !display)
                                        return "Checking Hyprland display support…"
                                    if (!display || display.available !== true)
                                        return display && (display.reason || display.error)
                                            ? (display.reason || display.error)
                                            : "Hyprland display information is unavailable."
                                    return display.monitors.length + " display(s) detected"
                                }
                                color: root.secondaryTextColor
                                font.pixelSize: 10
                                wrapMode: Text.WordWrap
                            }

                            Repeater {
                                model: {
                                    const display = root.integrationSnapshot.integrations
                                        ? root.integrationSnapshot.integrations.hyprland : null
                                    return display && display.available === true && Array.isArray(display.monitors)
                                        ? display.monitors : []
                                }
                                delegate: Rectangle {
                                    required property var modelData
                                    width: parent.width
                                    height: 104
                                    radius: 12
                                    color: root.cardSurfaceColor
                                    border.color: root.themeTokens["border.default"] || "#303038"
                                    Column {
                                        anchors.fill: parent
                                        anchors.margins: 14
                                        spacing: 6
                                        Text {
                                            text: modelData.name || "Unknown display"
                                            color: root.mainTextColor
                                            font.pixelSize: 14
                                            font.bold: true
                                        }
                                        Text {
                                            text: String(modelData.description || "Display information unavailable")
                                            color: root.secondaryTextColor
                                            font.pixelSize: 10
                                            elide: Text.ElideRight
                                        }
                                        Text {
                                            text: String(modelData.width || "—") + " × " + String(modelData.height || "—")
                                                + "  ·  " + (Number.isFinite(Number(modelData.refreshRate))
                                                    ? Number(modelData.refreshRate).toFixed(2) + " Hz" : "refresh rate unavailable")
                                                + "  ·  Scale " + (Number.isFinite(Number(modelData.scale))
                                                    ? Number(modelData.scale).toFixed(2) : "—")
                                            color: root.accent
                                            font.pixelSize: 10
                                        }
                                        Text {
                                            text: "Position " + String(modelData.x ?? "—") + ", " + String(modelData.y ?? "—")
                                                + (modelData.focused ? "  ·  Focused" : "")
                                            color: root.secondaryTextColor
                                            font.pixelSize: 9
                                        }
                                    }
                                }
                            }
                        }

                        // SYSTEM PAGE
                        Column {
                            visible: root.currentPage === 2
                            width: parent.width
                            spacing: 18

                            Column {
                                spacing: 8

                                Text {
                                    text: "Power Profiles"
                                    color: root.mainTextColor
                                    font.pixelSize: 28
                                    font.bold: true
                                }

                                Text {
                                    text: "Choose how your system balances performance and power usage."
                                    color: root.secondaryTextColor
                                    font.pixelSize: 13
                                    wrapMode: Text.WordWrap
                                }
                            }

                            Rectangle {
                                width: parent.width
                                height: 64
                                radius: 12
                                color: root.cardSurfaceColor
                                border.width: 1
                                border.color: Qt.rgba(
                                    root.accent.r,
                                    root.accent.g,
                                    root.accent.b,
                                    0.25
                                )

                                Row {
                                    anchors.fill: parent
                                    anchors.margins: 16
                                    spacing: 10

                                    Rectangle {
                                        width: 9
                                        height: 9
                                        radius: 5
                                        anchors.verticalCenter: parent.verticalCenter
                                        color: root.accent
                                    }

                                    Text {
                                        anchors.verticalCenter: parent.verticalCenter
                                        text: root.powerProfileAvailable
                                            ? "Active profile: " + root.currentProfile.replace("-", " ")
                                            : "Power profiles unavailable"
                                        color: root.mainTextColor
                                        font.pixelSize: 14
                                        font.bold: true
                                    }
                                }
                            }

                            Text {
                                width: parent.width
                                text: root.powerProfileMessage
                                color: root.powerProfileAvailable ? root.secondaryTextColor : (root.themeTokens["status.warning"] || "#B8873B")
                                font.pixelSize: 10
                                wrapMode: Text.WordWrap
                            }

                            Repeater {
                                model: [
                                    {
                                        name: "Balanced",
                                        description: "Recommended for everyday use.",
                                        profile: "balanced",
                                        symbol: "◈"
                                    },
                                    {
                                        name: "Performance",
                                        description: "Prioritize CPU performance.",
                                        profile: "performance",
                                        symbol: "↗"
                                    },
                                    {
                                        name: "Power Saver",
                                        description: "Reduce power usage when possible.",
                                        profile: "power-saver",
                                        symbol: "⌁"
                                    }
                                ]

                                delegate: Rectangle {
                                    required property var modelData

                                    width: contentColumn.width
                                    height: 100
                                    radius: 14
                                    enabled: root.powerProfileAvailable && !profileSetter.running
                                    opacity: root.powerProfileAvailable ? 1 : 0.45

                                    color: root.currentProfile === modelData.profile
                                    ? Qt.rgba(root.accent.r, root.accent.g, root.accent.b, 0.12)
                                    : root.cardSurfaceColor

                                    border.width: 1
                                    border.color: root.currentProfile === modelData.profile
                                    ? root.accent
                                    : Qt.rgba(
                                        root.secondaryTextColor.r,
                                        root.secondaryTextColor.g,
                                        root.secondaryTextColor.b,
                                        0.12
                                    )

                                    Row {
                                        anchors.fill: parent
                                        anchors.margins: 18
                                        spacing: 14

                                        Text {
                                            width: 30
                                            height: parent.height
                                            text: modelData.symbol
                                            color: root.accent
                                            font.pixelSize: 25
                                            verticalAlignment: Text.AlignVCenter
                                        }

                                        Column {
                                            anchors.verticalCenter: parent.verticalCenter
                                            width: parent.width - 100
                                            spacing: 6

                                            Text {
                                                text: modelData.name
                                                color: root.mainTextColor
                                                font.pixelSize: 16
                                                font.bold: true
                                            }

                                            Text {
                                                text: modelData.description
                                                color: root.secondaryTextColor
                                                font.pixelSize: 12
                                                wrapMode: Text.WordWrap
                                            }
                                        }

                                        Text {
                                            anchors.verticalCenter: parent.verticalCenter
                                            text: root.currentProfile === modelData.profile
                                            ? "ACTIVE"
                                            : "SELECT"
                                            color: root.currentProfile === modelData.profile
                                            ? root.accent
                                            : root.secondaryTextColor
                                            font.pixelSize: 10
                                            font.bold: true
                                        }
                                    }

                                    MouseArea {
                                        anchors.fill: parent
                                        enabled: root.powerProfileAvailable && !profileSetter.running
                                        hoverEnabled: true
                                        cursorShape: Qt.PointingHandCursor

                                        onClicked: root.selectProfile(modelData.profile)
                                    }

                                    Behavior on color {
                                        ColorAnimation { duration: 160 }
                                    }
                                }
                            }

                            Text {
                                width: parent.width
                                text: "Power profile changes are applied immediately. Available modes depend on your hardware."
                                color: root.secondaryTextColor
                                font.pixelSize: 11
                                wrapMode: Text.WordWrap
                            }
                        }

                        // BACKGROUND SERVICES
                        Column {
                            width: contentColumn.width
                            spacing: 16
                            visible: root.currentPage === 2

                            Rectangle {
                                width: parent.width
                                height: 1
                                color: Qt.rgba(
                                    root.secondaryTextColor.r,
                                    root.secondaryTextColor.g,
                                    root.secondaryTextColor.b,
                                    0.2
                                )
                            }

                            Text {
                                text: "Background Services"
                                color: root.mainTextColor
                                font.pixelSize: 21
                                font.bold: true
                            }

                            Text {
                                text: "View currently running system services."
                                color: root.secondaryTextColor
                                font.pixelSize: 13
                            }

                            Row {
                                width: parent.width
                                spacing: 12

                                Rectangle {
                                    width: 130
                                    height: 38
                                    radius: 10
                                    color: root.accentColor

                                    Text {
                                        anchors.centerIn: parent
                                        text: "Refresh"
                                        color: "#17171c"
                                        font.bold: true
                                    }

                                    MouseArea {
                                        anchors.fill: parent
                                        enabled: !root.servicesLoading
                                        cursorShape: Qt.PointingHandCursor
                                        onClicked: root.refreshServices()
                                    }
                                }

                                Text {
                                    anchors.verticalCenter: parent.verticalCenter
                                    text: root.backgroundServices.length +
                                    " services tracked"
                                    color: root.secondaryTextColor
                                    font.pixelSize: 13
                                }
                            }

                            Text {
                                visible: root.servicesLoading
                                text: "Loading services..."
                                color: root.secondaryTextColor
                            }

                            Text {
                                visible: !root.servicesLoading && root.servicesMessage.length > 0
                                width: parent.width
                                text: root.servicesMessage
                                color: root.themeTokens["status.warning"] || "#B8873B"
                                font.pixelSize: 10
                                wrapMode: Text.WordWrap
                            }

                            Row {
                                width: parent.width
                                spacing: 7

                                Repeater {
                                    model: [
                                        "All",
                                        "Essential",
                                        "System",
                                        "Optional",
                                        "User Session"
                                    ]

                                    delegate: Rectangle {
                                        required property string modelData

                                        width: modelData === "User Session" ? 112 : 88
                                        height: 34
                                        radius: 9

                                        color: root.serviceFilter === modelData
                                        ? root.accentColor
                                        : Qt.rgba(
                                            root.secondaryTextColor.r,
                                            root.secondaryTextColor.g,
                                            root.secondaryTextColor.b,
                                            0.08
                                        )

                                        Text {
                                            anchors.centerIn: parent
                                            text: modelData
                                            font.pixelSize: 10
                                            font.bold: true
                                            color: root.serviceFilter === modelData
                                            ? "#17171c"
                                            : root.mainTextColor
                                        }

                                        MouseArea {
                                            anchors.fill: parent
                                            cursorShape: Qt.PointingHandCursor
                                            onClicked: root.serviceFilter = modelData
                                        }
                                    }
                                }
                            }

                            TextField {
                                width: parent.width
                                height: 40
                                placeholderText: "Search services..."
                                text: root.serviceSearch
                                onTextChanged: root.serviceSearch = text
                                color: root.mainTextColor
                                placeholderTextColor: root.secondaryTextColor
                                font.pixelSize: 13

                                background: Rectangle {
                                    radius: 10
                                    color: root.cardSurfaceColor
                                    border.width: 1
                                    border.color: Qt.rgba(
                                        root.secondaryTextColor.r,
                                        root.secondaryTextColor.g,
                                        root.secondaryTextColor.b,
                                        0.2
                                    )
                                }
                            }

                            Repeater {
                                model: root.backgroundServices.filter(function(service) {
                                    if (root.serviceFilter !== "All" &&
                                        service.category !== root.serviceFilter)
                                        return false

                                        var query = root.serviceSearch.trim().toLowerCase()

                                        var matchesSearch =
                                        service.name.toLowerCase().includes(query) ||
                                        service.description.toLowerCase().includes(query)

                                        return matchesSearch
                                })

                                delegate: Rectangle {
                                    width: parent.width
                                    height: 148
                                    radius: 12

                                    color: root.cardSurfaceColor

                                    border.width: 1
                                    border.color: Qt.rgba(
                                        root.secondaryTextColor.r,
                                        root.secondaryTextColor.g,
                                        root.secondaryTextColor.b,
                                        0.1
                                    )

                                    Column {
                                        anchors.left: parent.left
                                        anchors.leftMargin: 14
                                        anchors.verticalCenter: parent.verticalCenter
                                        width: parent.width - 28
                                        spacing: 5

                                        Text {
                                            width: parent.width
                                            text: modelData.name
                                            color: root.mainTextColor
                                            font.pixelSize: 13
                                            font.bold: true
                                            elide: Text.ElideRight
                                        }

                                        Text {
                                            width: parent.width
                                            text: modelData.description
                                            color: root.secondaryTextColor
                                            font.pixelSize: 11
                                            elide: Text.ElideRight
                                        }

                                        Text {
                                            width: parent.width
                                            text: modelData.category + "  •  " +
                                            modelData.reason
                                            color: root.accentColor
                                            font.pixelSize: 11
                                            elide: Text.ElideRight
                                        }

                                        Text {
                                            width: parent.width
                                            text: modelData.protected
                                            ? "Protected • System changes restricted"
                                            : "Not Protected • Optional service"
                                            color: root.secondaryTextColor
                                            font.pixelSize: 10
                                            font.bold: true
                                        }

                                        Text {
                                            width: parent.width
                                            text: "CPU: " +
                                            (modelData.cpuPercent === null
                                            ? "N/A"
                                            : modelData.cpuPercent + "%") +
                                            "    RAM: " + (modelData.memoryMB === null
                                            ? "N/A" : modelData.memoryMB + " MB") +
                                            "    Tasks: " + (modelData.tasks === null
                                            ? "N/A" : modelData.tasks)
                                            color: root.accentColor
                                            font.pixelSize: 11
                                            elide: Text.ElideRight
                                        }

                                        Row {
                                            spacing: 8

                                            visible: modelData.category === "Optional" &&
                                            modelData.protected === false

                                            Rectangle {
                                                width: 76
                                                height: 27
                                                radius: 7
                                                color: root.accentColor

                                                Text {
                                                    anchors.centerIn: parent
                                                    text: modelData.status === "unknown"
                                                    ? "Unavailable"
                                                    : (modelData.status === "active" ? "Stop" : "Start")
                                                    color: "#17171c"
                                                    font.pixelSize: 11
                                                    font.bold: true
                                                }

                                                MouseArea {
                                                    anchors.fill: parent
                                                    enabled: modelData.status !== "unknown" && !serviceController.running
                                                    cursorShape: Qt.PointingHandCursor

                                                    onClicked: {
                                                        root.pendingService = modelData.name
                                                        root.pendingAction =
                                                        modelData.status === "active"
                                                        ? "stop"
                                                        : "start"

                                                        serviceConfirmDialog.open()
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }

                        // ABOUT PAGE
                        Column {
                            visible: root.currentPage === 3
                            width: parent.width
                            spacing: 12

                            Text {
                                text: "About Yujruu OS"
                                color: root.mainTextColor
                                font.pixelSize: 28
                                font.bold: true
                            }

                            Text {
                                text: "An independent, Arch-based operating-system project with a Linux-native desktop built around Hyprland, Wayland, and Quickshell."
                                width: parent.width
                                color: root.secondaryTextColor
                                font.pixelSize: 12
                                wrapMode: Text.WordWrap
                            }

                            Rectangle {
                                width: parent.width
                                height: 126
                                radius: 12
                                color: root.cardSurfaceColor
                                border.color: root.themeTokens["border.default"] || "#303038"
                                Column {
                                    anchors.fill: parent
                                    anchors.margins: 16
                                    spacing: 8
                                    Text { text: "CURRENT SESSION"; color: root.accent; font.pixelSize: 9; font.bold: true; font.letterSpacing: 1.3 }
                                    Text { text: "Desktop: " + String(Quickshell.env("XDG_CURRENT_DESKTOP") || "Not reported"); color: root.mainTextColor; font.pixelSize: 11 }
                                    Text { text: "Session type: " + String(Quickshell.env("XDG_SESSION_TYPE") || "Not reported"); color: root.mainTextColor; font.pixelSize: 11 }
                                    Text { text: "Wayland display: " + String(Quickshell.env("WAYLAND_DISPLAY") || "Not reported"); color: root.mainTextColor; font.pixelSize: 11 }
                                }
                            }

                            Rectangle {
                                width: parent.width
                                height: 126
                                radius: 12
                                color: root.cardSurfaceColor
                                border.color: root.themeTokens["border.default"] || "#303038"
                                Column {
                                    anchors.fill: parent
                                    anchors.margins: 16
                                    spacing: 8
                                    Text { text: "DETECTED INTEGRATIONS"; color: root.accent; font.pixelSize: 9; font.bold: true; font.letterSpacing: 1.3 }
                                    Text {
                                        text: {
                                            const caps = root.integrationSnapshot.capabilities || ({})
                                            return "NetworkManager: " + (caps.networkManager ? "Available" : "Unavailable")
                                                + "  ·  PipeWire: " + (caps.pipeWire ? "Available" : "Unavailable")
                                        }
                                        color: root.mainTextColor; font.pixelSize: 10
                                    }
                                    Text {
                                        text: {
                                            const caps = root.integrationSnapshot.capabilities || ({})
                                            return "BlueZ: " + (caps.bluez ? "Available" : "Unavailable")
                                                + "  ·  Hyprland: " + (caps.hyprland ? "Available" : "Unavailable")
                                                + "  ·  Power profiles: " + (caps.powerProfiles ? "Available" : "Unavailable")
                                        }
                                        color: root.mainTextColor; font.pixelSize: 10
                                        wrapMode: Text.WordWrap
                                    }
                                    Text { text: root.integrationMessage; color: root.secondaryTextColor; font.pixelSize: 9 }
                                }
                            }
                        }

                        // NOTIFICATIONS SETTINGS PAGE
                        Column {
                            visible: root.currentPage === 5
                            width: parent.width
                            spacing: 14

                            Text {
                                text: "Notifications"
                                color: root.mainTextColor
                                font.pixelSize: 28
                                font.bold: true
                            }
                            Text {
                                width: parent.width
                                text: "Manage notification delivery and local history. Per-application controls are available in Notification Center."
                                color: root.secondaryTextColor
                                font.pixelSize: 11
                                wrapMode: Text.WordWrap
                            }
                            Rectangle {
                                width: parent.width
                                height: 76
                                radius: 12
                                color: root.cardSurfaceColor
                                border.color: root.themeTokens["border.default"] || "#303038"
                                Row {
                                    anchors.fill: parent
                                    anchors.margins: 14
                                    spacing: 8
                                    Text {
                                        width: parent.width - 100
                                        anchors.verticalCenter: parent.verticalCenter
                                        text: root.notificationService
                                            ? root.notificationService.serverStatus
                                                + (root.notificationService.serverOwner ? " · " + root.notificationService.serverOwner : "")
                                                + " · " + root.notificationService.historyStatus
                                            : "Notification service is not connected."
                                        color: root.secondaryTextColor
                                        font.pixelSize: 9
                                        wrapMode: Text.WordWrap
                                    }
                                    Rectangle {
                                        width: 92; height: 32; radius: 8
                                        anchors.verticalCenter: parent.verticalCenter
                                        color: root.themeTokens["accent.subtle"] || "#29232D"
                                        Text { anchors.centerIn: parent; text: "CHECK STATUS"; color: root.mainTextColor; font.pixelSize: 7; font.bold: true }
                                        MouseArea { anchors.fill: parent; enabled: !!root.notificationService; onClicked: root.notificationService.refreshServerStatus() }
                                    }
                                }
                            }
                            Rectangle {
                                width: parent.width
                                height: 76
                                radius: 12
                                color: root.cardSurfaceColor
                                border.color: root.themeTokens["border.default"] || "#303038"
                                Row {
                                    anchors.fill: parent
                                    anchors.margins: 16
                                    spacing: 10
                                    Column {
                                        width: parent.width - 130
                                        anchors.verticalCenter: parent.verticalCenter
                                        spacing: 4
                                        Text { text: "Do Not Disturb"; color: root.mainTextColor; font.pixelSize: 13; font.bold: true }
                                        Text { text: root.notificationService ? (root.notificationService.dnd ? "Notifications are saved according to app preferences, but popups are suppressed." : "Popups are allowed according to app preferences.") : "Notification service is not connected."; color: root.secondaryTextColor; font.pixelSize: 9; wrapMode: Text.WordWrap }
                                    }
                                    Rectangle {
                                        width: 112; height: 36; radius: 9
                                        anchors.verticalCenter: parent.verticalCenter
                                        color: root.notificationService && root.notificationService.dnd ? root.accent : "#29232D"
                                        Text { anchors.centerIn: parent; text: root.notificationService && root.notificationService.dnd ? "DND ON" : "DND OFF"; color: root.notificationService && root.notificationService.dnd ? "#17141A" : "#E8E4EA"; font.pixelSize: 9; font.bold: true }
                                        MouseArea { anchors.fill: parent; enabled: !!root.notificationService; onClicked: root.notificationService.toggleDnd() }
                                    }
                                }
                            }
                            Rectangle {
                                width: parent.width
                                height: 142
                                radius: 12
                                color: root.cardSurfaceColor
                                border.color: root.themeTokens["border.default"] || "#303038"
                                Column {
                                    anchors.fill: parent
                                    anchors.margins: 16
                                    spacing: 8
                                    Text { text: root.notificationService ? root.notificationService.history.length + " / 100 notifications stored" : "Notification history unavailable"; color: root.mainTextColor; font.pixelSize: 12; font.bold: true }
                                    Row {
                                        spacing: 8
                                        Rectangle {
                                            width: 120; height: 32; radius: 8; color: root.themeTokens["accent.subtle"] || "#29232D"
                                            Text { anchors.centerIn: parent; text: "MARK ALL READ"; color: root.mainTextColor; font.pixelSize: 8; font.bold: true }
                                            MouseArea { anchors.fill: parent; enabled: !!root.notificationService; onClicked: root.notificationService.markAllRead() }
                                        }
                                        Rectangle {
                                            width: 120; height: 32; radius: 8; color: "#3A2529"
                                            Text { anchors.centerIn: parent; text: "CLEAR HISTORY"; color: "#E5B8B8"; font.pixelSize: 8; font.bold: true }
                                            MouseArea { anchors.fill: parent; enabled: !!root.notificationService; onClicked: root.notificationService.clearHistory() }
                                        }
                                    }
                                    Rectangle {
                                        width: 160; height: 32; radius: 8; color: root.accentColor
                                        Text { anchors.centerIn: parent; text: "OPEN NOTIFICATION CENTER"; color: "#17141A"; font.pixelSize: 8; font.bold: true }
                                        MouseArea { anchors.fill: parent; onClicked: root.openNotificationCenterRequested() }
                                    }
                                }
                            }
                            Text {
                                width: parent.width
                                text: "Notification bodies are handled as plain text. Rich markup and application action buttons are not advertised by the current notification server."
                                color: root.secondaryTextColor
                                font.pixelSize: 10
                                wrapMode: Text.WordWrap
                            }
                        }

                        // REAL DESKTOP INTEGRATIONS
                        Column {
                            visible: root.currentPage === 4
                            width: parent.width
                            spacing: 16

                            Row {
                                width: parent.width
                                spacing: 12
                                Column {
                                    width: parent.width - 150
                                    spacing: 5
                                    Text {
                                        text: "Connectivity & devices"
                                        color: root.mainTextColor
                                        font.pixelSize: 27
                                        font.bold: true
                                    }
                                    Text {
                                        text: "Live controls backed by NetworkManager, PipeWire, BlueZ, and Hyprland."
                                        color: root.secondaryTextColor
                                        font.pixelSize: 12
                                        wrapMode: Text.WordWrap
                                    }
                                }
                                Rectangle {
                                    width: 126
                                    height: 38
                                    radius: 10
                                    color: root.accentColor
                                    Text { anchors.centerIn: parent; text: root.integrationsLoading ? "Refreshing…" : "Refresh"; color: "#17171c"; font.pixelSize: 11; font.bold: true }
                                    MouseArea { anchors.fill: parent; onClicked: root.refreshIntegrations() }
                                }
                            }

                            Text {
                                text: root.integrationMessage
                                color: root.secondaryTextColor
                                font.pixelSize: 10
                            }

                            Rectangle {
                                width: parent.width
                                height: 130
                                radius: 14
                                color: root.cardSurfaceColor
                                border.color: "#303038"
                                Column {
                                    anchors.fill: parent
                                    anchors.margins: 17
                                    spacing: 10
                                    Row {
                                        width: parent.width
                                        Text { text: "NETWORK MANAGER"; color: root.accent; font.pixelSize: 9; font.bold: true; font.letterSpacing: 1.5 }
                                        Item { width: Math.max(0, parent.width - 250); height: 1 }
                                        Text {
                                            text: root.integrationSnapshot.integrations && root.integrationSnapshot.integrations.network && root.integrationSnapshot.integrations.network.available ? "CONNECTED TO SYSTEM" : "UNAVAILABLE"
                                            color: root.integrationSnapshot.integrations && root.integrationSnapshot.integrations.network && root.integrationSnapshot.integrations.network.available ? "#8FBFA2" : "#D49A9A"
                                            font.pixelSize: 9
                                            font.bold: true
                                        }
                                    }
                                    Row {
                                        width: parent.width
                                        spacing: 10
                                        Column {
                                            width: parent.width - 130
                                            spacing: 4
                                            Text {
                                                text: root.integrationSnapshot.integrations && root.integrationSnapshot.integrations.network && root.integrationSnapshot.integrations.network.available
                                                    ? (root.integrationSnapshot.integrations.network.wifiEnabled ? "Wi-Fi is enabled" : "Wi-Fi is disabled")
                                                    : (root.integrationSnapshot.integrations && root.integrationSnapshot.integrations.network ? (root.integrationSnapshot.integrations.network.reason || root.integrationSnapshot.integrations.network.error || "NetworkManager is unavailable") : "Checking NetworkManager…")
                                                color: root.mainTextColor
                                                font.pixelSize: 14
                                                font.bold: true
                                            }
                                            Text {
                                                text: root.integrationSnapshot.integrations && root.integrationSnapshot.integrations.network && root.integrationSnapshot.integrations.network.devices
                                                    ? root.integrationSnapshot.integrations.network.devices.length + " network devices detected"
                                                    : "Network status is not available"
                                                color: root.secondaryTextColor
                                                font.pixelSize: 10
                                            }
                                        }
                                        Rectangle {
                                            width: 112
                                            height: 36
                                            radius: 9
                                            color: root.accentColor
                                            opacity: root.integrationSnapshot.integrations && root.integrationSnapshot.integrations.network && root.integrationSnapshot.integrations.network.available ? 1 : 0.35
                                            Text {
                                                anchors.centerIn: parent
                                                text: root.integrationSnapshot.integrations && root.integrationSnapshot.integrations.network && root.integrationSnapshot.integrations.network.wifiEnabled ? "Turn Wi-Fi off" : "Turn Wi-Fi on"
                                                color: "#17171c"
                                                font.pixelSize: 10
                                                font.bold: true
                                            }
                                            MouseArea {
                                                anchors.fill: parent
                                                enabled: root.integrationSnapshot.integrations && root.integrationSnapshot.integrations.network && root.integrationSnapshot.integrations.network.available
                                                onClicked: root.runIntegration(["wifi", root.integrationSnapshot.integrations.network.wifiEnabled ? "off" : "on"])
                                            }
                                        }
                                    }
                                }
                            }

                            Rectangle {
                                width: parent.width
                                height: 166
                                radius: 14
                                color: root.cardSurfaceColor
                                border.color: "#303038"
                                Column {
                                    anchors.fill: parent
                                    anchors.margins: 17
                                    spacing: 10
                                    Text { text: "PIPEWIRE AUDIO"; color: root.accent; font.pixelSize: 9; font.bold: true; font.letterSpacing: 1.5 }
                                    Row {
                                        width: parent.width
                                        spacing: 12
                                        Column {
                                            width: parent.width - 145
                                            spacing: 4
                                            Text {
                                                text: {
                                                    const audio = root.integrationSnapshot.integrations ? root.integrationSnapshot.integrations.audio : null
                                                    const output = audio ? audio.output : null
                                                    if (output && output.available === false)
                                                        return "Output · " + (output.reason || "Default audio output unavailable")
                                                    if (output)
                                                        return "Output · " + Math.round(output.volume * 100) + "%" + (output.muted ? " · Muted" : "")
                                                    return audio && audio.error ? "Output · " + audio.error : "Output · Waiting for PipeWire"
                                                }
                                                color: root.mainTextColor
                                                font.pixelSize: 12
                                                font.bold: true
                                            }
                                            Slider {
                                                width: parent.width
                                                from: 0
                                                to: 1.5
                                                value: root.integrationSnapshot.integrations && root.integrationSnapshot.integrations.audio && root.integrationSnapshot.integrations.audio.output && root.integrationSnapshot.integrations.audio.output.available !== false ? root.integrationSnapshot.integrations.audio.output.volume : 0
                                                enabled: root.integrationSnapshot.integrations && root.integrationSnapshot.integrations.audio && root.integrationSnapshot.integrations.audio.output && root.integrationSnapshot.integrations.audio.output.available !== false
                                                onPressedChanged: if (!pressed && enabled) root.runIntegration(["audio-volume", "output", String(value)])
                                            }
                                        }
                                        Rectangle {
                                            width: 120
                                            height: 34
                                            radius: 9
                                            color: "#25212B"
                                            Text {
                                                anchors.centerIn: parent
                                                text: root.integrationSnapshot.integrations && root.integrationSnapshot.integrations.audio && root.integrationSnapshot.integrations.audio.output && root.integrationSnapshot.integrations.audio.output.muted ? "Unmute output" : "Mute output"
                                                color: root.mainTextColor
                                                font.pixelSize: 10
                                            }
                                            MouseArea {
                                                anchors.fill: parent
                                                enabled: root.integrationSnapshot.integrations && root.integrationSnapshot.integrations.audio && root.integrationSnapshot.integrations.audio.output
                                                onClicked: root.runIntegration(["audio-mute", "output", root.integrationSnapshot.integrations.audio.output.muted ? "off" : "on"])
                                            }
                                        }
                                    }
                                    Row {
                                        width: parent.width
                                        spacing: 12
                                        Column {
                                            width: parent.width - 145
                                            spacing: 4
                                            Text {
                                                text: {
                                                    const audio = root.integrationSnapshot.integrations ? root.integrationSnapshot.integrations.audio : null
                                                    const input = audio ? audio.input : null
                                                    if (input && input.available === false)
                                                        return "Microphone · " + (input.reason || "Default audio input unavailable")
                                                    if (input)
                                                        return "Microphone · " + Math.round(input.volume * 100) + "%" + (input.muted ? " · Muted" : "")
                                                    return audio && audio.error ? "Microphone · " + audio.error : "Microphone · Waiting for PipeWire"
                                                }
                                                color: root.mainTextColor
                                                font.pixelSize: 12
                                                font.bold: true
                                            }
                                            Slider {
                                                width: parent.width
                                                from: 0
                                                to: 1.5
                                                value: root.integrationSnapshot.integrations && root.integrationSnapshot.integrations.audio && root.integrationSnapshot.integrations.audio.input && root.integrationSnapshot.integrations.audio.input.available !== false ? root.integrationSnapshot.integrations.audio.input.volume : 0
                                                enabled: root.integrationSnapshot.integrations && root.integrationSnapshot.integrations.audio && root.integrationSnapshot.integrations.audio.input && root.integrationSnapshot.integrations.audio.input.available !== false
                                                onPressedChanged: if (!pressed && enabled) root.runIntegration(["audio-volume", "input", String(value)])
                                            }
                                        }
                                        Rectangle {
                                            width: 120
                                            height: 34
                                            radius: 9
                                            color: "#25212B"
                                            Text {
                                                anchors.centerIn: parent
                                                text: root.integrationSnapshot.integrations && root.integrationSnapshot.integrations.audio && root.integrationSnapshot.integrations.audio.input && root.integrationSnapshot.integrations.audio.input.muted ? "Unmute mic" : "Mute mic"
                                                color: root.mainTextColor
                                                font.pixelSize: 10
                                            }
                                            MouseArea {
                                                anchors.fill: parent
                                                enabled: root.integrationSnapshot.integrations && root.integrationSnapshot.integrations.audio && root.integrationSnapshot.integrations.audio.input
                                                onClicked: root.runIntegration(["audio-mute", "input", root.integrationSnapshot.integrations.audio.input.muted ? "off" : "on"])
                                            }
                                        }
                                    }
                                }
                            }

                            Rectangle {
                                width: parent.width
                                height: 110
                                radius: 14
                                color: root.cardSurfaceColor
                                border.color: "#303038"
                                Row {
                                    anchors.fill: parent
                                    anchors.margins: 17
                                    spacing: 12
                                    Column {
                                        width: parent.width - 145
                                        anchors.verticalCenter: parent.verticalCenter
                                        spacing: 5
                                        Text { text: "BLUETOOTH · BLUEZ"; color: root.accent; font.pixelSize: 9; font.bold: true; font.letterSpacing: 1.5 }
                                        Text {
                                            text: root.integrationSnapshot.integrations && root.integrationSnapshot.integrations.bluetooth && root.integrationSnapshot.integrations.bluetooth.available
                                                ? (root.integrationSnapshot.integrations.bluetooth.powered ? "Bluetooth is on" : "Bluetooth is off")
                                                : (root.integrationSnapshot.integrations && root.integrationSnapshot.integrations.bluetooth ? (root.integrationSnapshot.integrations.bluetooth.reason || root.integrationSnapshot.integrations.bluetooth.error || "Bluetooth service or controller unavailable") : "Checking Bluetooth…")
                                            color: root.mainTextColor
                                            font.pixelSize: 14
                                            font.bold: true
                                        }
                                        Text {
                                            text: root.integrationSnapshot.integrations && root.integrationSnapshot.integrations.bluetooth && root.integrationSnapshot.integrations.bluetooth.devices
                                                ? root.integrationSnapshot.integrations.bluetooth.devices.length + " known devices"
                                                : "No device information"
                                            color: root.secondaryTextColor
                                            font.pixelSize: 10
                                        }
                                    }
                                    Rectangle {
                                        width: 112
                                        height: 36
                                        radius: 9
                                        anchors.verticalCenter: parent.verticalCenter
                                        color: root.accentColor
                                        opacity: root.integrationSnapshot.integrations && root.integrationSnapshot.integrations.bluetooth && root.integrationSnapshot.integrations.bluetooth.available ? 1 : 0.35
                                        Text {
                                            anchors.centerIn: parent
                                            text: root.integrationSnapshot.integrations && root.integrationSnapshot.integrations.bluetooth && root.integrationSnapshot.integrations.bluetooth.powered ? "Power off" : "Power on"
                                            color: "#17171c"
                                            font.pixelSize: 10
                                            font.bold: true
                                        }
                                        MouseArea {
                                            anchors.fill: parent
                                            enabled: root.integrationSnapshot.integrations && root.integrationSnapshot.integrations.bluetooth && root.integrationSnapshot.integrations.bluetooth.available
                                            onClicked: root.runIntegration(["bluetooth", root.integrationSnapshot.integrations.bluetooth.powered ? "off" : "on"])
                                        }
                                    }
                                }
                            }

                            Rectangle {
                                width: parent.width
                                height: 105
                                radius: 14
                                color: root.cardSurfaceColor
                                border.color: "#303038"
                                Column {
                                    anchors.fill: parent
                                    anchors.margins: 17
                                    spacing: 6
                                    Text { text: "HYPRLAND DESKTOP"; color: root.accent; font.pixelSize: 9; font.bold: true; font.letterSpacing: 1.5 }
                                    Text {
                                        text: root.integrationSnapshot.integrations && root.integrationSnapshot.integrations.hyprland && root.integrationSnapshot.integrations.hyprland.available
                                            ? root.integrationSnapshot.integrations.hyprland.monitors.length + " monitors · " + root.integrationSnapshot.integrations.hyprland.workspaces.length + " workspaces · " + root.integrationSnapshot.integrations.hyprland.clients.length + " windows"
                                            : "Hyprland information is unavailable"
                                        color: root.mainTextColor
                                        font.pixelSize: 13
                                        font.bold: true
                                    }
                                    Text { text: "Monitor and workspace editing will be added with transaction previews and rollback."; color: root.secondaryTextColor; font.pixelSize: 10; wrapMode: Text.WordWrap }
                                }
                            }
                        }

                        SettingsComponents.ExperienceModePanel {
                            id: experienceModePanel
                            visible: root.currentPage === 6
                            width: parent.width
                            clientPath: root.projectFile("../../core/ipc/client.py")
                            mainTextColor: root.mainTextColor
                            secondaryTextColor: root.secondaryTextColor
                            accentColor: root.accentColor
                            cardSurfaceColor: root.cardSurfaceColor
                        }
                    }
                }
            }
        }
    }
}
