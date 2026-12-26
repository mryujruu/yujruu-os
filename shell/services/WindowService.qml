import Quickshell
import Quickshell.Io
import QtQuick

Scope {
    id: root

    readonly property string scannerPath: decodeURIComponent(
        Qt.resolvedUrl("../../core/dock/window_scanner.py").toString().replace("file://", "")
    )
    property var windows: []
    property string status: "Starting window scanner"

    Process {
        id: scanner
        command: ["python3", root.scannerPath]

        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    const result = JSON.parse(text)
                    if (Array.isArray(result)) {
                        root.windows = result
                        root.status = "Window list updated"
                    } else {
                        root.windows = []
                        root.status = result.error || "Window scanner returned invalid data"
                        console.warn("Yujruu window scanner:", root.status)
                    }
                } catch (error) {
                    root.windows = []
                    root.status = "Could not parse window list"
                    console.error("Yujruu window scanner:", error)
                }
            }
        }

        stderr: StdioCollector {
            id: scannerErrors
            onStreamFinished: {
                if (text.trim().length)
                    console.warn("Yujruu window scanner:", text.trim())
            }
        }
        onExited: (exitCode) => {
            if (exitCode !== 0) {
                root.windows = []
                root.status = scannerErrors.text.trim() || "Window scanner failed; no current window data is available"
            }
        }
    }

    Timer {
        interval: 1200
        repeat: true
        running: true
        onTriggered: {
            if (!scanner.running)
                scanner.running = true
        }
    }

    Component.onCompleted: scanner.running = true
}
