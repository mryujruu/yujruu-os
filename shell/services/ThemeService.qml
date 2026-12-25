import Quickshell
import Quickshell.Io
import QtQuick

Item {
    id: root
    visible: false
    width: 0
    height: 0

    property string homeDirectory: String(Quickshell.env("HOME") || "")
    property string requestedConfigHome: String(Quickshell.env("XDG_CONFIG_HOME") || "")
    property string configHome: requestedConfigHome.startsWith("/") ? requestedConfigHome : homeDirectory + "/.config"
    property string tokenPath: configHome + "/yujruu-os/theme-tokens.json"
    property var tokens: ({
        "background.canvas": "#09090B",
        "background.sidebar": "#101014",
        "surface.card": "#18181D",
        "surface.elevated": "#202027",
        "surface.overlay": "#09090B",
        "text.primary": "#F4F4F5",
        "text.secondary": "#A1A1AA",
        "text.muted": "#77727D",
        "accent.primary": "#AC8FAB",
        "accent.foreground": "#17141A",
        "accent.subtle": "#18181D",
        "border.default": "#303038",
        "border.focus": "#AC8FAB",
        "status.success": "#3F8F68",
        "status.warning": "#B8873B",
        "status.error": "#C45A62"
    })

    signal tokensChanged()

    function reload() {
        tokenFile.reload()
    }

    Process {
        id: tokenInitializer
        command: ["python3", decodeURIComponent(Qt.resolvedUrl("../../core/theme/tokens.py").toString().replace("file://", "")), "refresh"]
        onExited: (exitCode) => {
            if (exitCode === 0)
                root.reload()
            else
                console.warn("Yujruu theme token initialization failed:", exitCode)
        }
    }

    Component.onCompleted: tokenInitializer.running = true

    FileView {
        id: tokenFile
        path: root.tokenPath
        watchChanges: true
        onLoaded: {
            try {
                const parsed = JSON.parse(text())
                const required = [
                    "background.canvas", "background.sidebar", "surface.card",
                    "surface.elevated", "surface.overlay", "text.primary",
                    "text.secondary", "text.muted", "accent.primary",
                    "accent.foreground", "accent.subtle", "border.default",
                    "border.focus", "status.success", "status.warning", "status.error"
                ]
                for (let i = 0; i < required.length; i++) {
                    if (typeof parsed[required[i]] !== "string")
                        throw new Error("Missing theme token: " + required[i])
                }
                root.tokens = parsed
                root.tokensChanged()
            } catch (error) {
                console.warn("Yujruu theme tokens:", error)
            }
        }
        onFileChanged: reload()
    }
}
