import Quickshell
import Quickshell.Io
import Quickshell.Services.Notifications
import QtQuick

QtObject {
    id: root

    property var activeNotifications: []
    readonly property var history: Array.isArray(historyStore.history) ? historyStore.history : []
    readonly property bool dnd: historyStore.dnd === true
    readonly property int unreadCount: Array.isArray(historyStore.history)
        ? historyStore.history.filter(item => item && item.read !== true).length : 0
    readonly property var knownApps: {
        const apps = ({})
        const preferences = historyStore.appPreferences || ({})
        Object.keys(preferences).forEach(key => {
            const preference = preferences[key] || ({})
            apps[key] = { key: key, name: preference.name || key.replace(/^app:/, "") }
        })
        const entries = Array.isArray(historyStore.history) ? historyStore.history : []
        entries.forEach(item => {
            const key = item.appKey || root.preferenceKey(item.appName)
            if (!apps[key])
                apps[key] = { key: key, name: item.appName || key.replace(/^app:/, "") }
            else if (item.appName)
                apps[key].name = item.appName
        })
        return Object.keys(apps).sort().map(key => apps[key])
    }

    property int recordSequence: 0
    property bool historyLoaded: false
    property var pendingHistoryEntries: []
    property string serverStatus: "Checking notification service ownership…"
    property string serverOwner: ""
    property bool serverOwnedByShell: false
    property string historyStatus: "Loading local notification history…"
    signal notificationReceived(var entry)

    function flushPendingHistory() {
        if (!root.historyLoaded || root.pendingHistoryEntries.length === 0) return
        const queued = root.pendingHistoryEntries
        root.pendingHistoryEntries = []
        historyStore.history = queued.concat(Array.isArray(historyStore.history) ? historyStore.history : []).slice(0, 100)
    }

    function refreshServerStatus() {
        if (!ownerReader.running)
            ownerReader.running = true
    }

    function preferenceKey(name) {
        const value = String(name || "Application").trim().toLowerCase().slice(0, 120)
        return "app:" + (value || "application")
    }

    function appPreference(key) {
        const preferences = historyStore.appPreferences || ({})
        const stored = preferences[key] || ({})
        return {
            enabled: stored.enabled !== false,
            showPopups: stored.showPopups !== false,
            saveHistory: stored.saveHistory !== false,
            name: stored.name || String(key).replace(/^app:/, "")
        }
    }

    function setAppPreference(key, setting, value) {
        if (!root.historyLoaded) { root.historyStatus = "Notification history is still loading"; return false }
        if (typeof key !== "string" || !key.startsWith("app:")
                || !["enabled", "showPopups", "saveHistory"].includes(setting)
                || typeof value !== "boolean")
            return false

        const preferences = Object.assign({}, historyStore.appPreferences || ({}))
        const current = Object.assign({}, appPreference(key), preferences[key] || ({}))
        const historyEntry = (Array.isArray(historyStore.history) ? historyStore.history : []).find(item => item && item.appKey === key)
        if (historyEntry && historyEntry.appName)
            current.name = historyEntry.appName
        current[setting] = value
        preferences[key] = current

        while (Object.keys(preferences).length > 50) {
            const oldest = Object.keys(preferences).find(candidate => candidate !== key)
            if (!oldest)
                break
            delete preferences[oldest]
        }
        historyStore.appPreferences = preferences

        if ((setting === "enabled" || setting === "showPopups") && !value) {
            const retained = []
            for (let i = 0; i < activeNotifications.length; i++) {
                const notification = activeNotifications[i]
                const notificationKey = root.preferenceKey(notification.desktopEntry || notification.appName)
                if (notificationKey === key)
                    notification.tracked = false
                else
                    retained.push(notification)
            }
            activeNotifications = retained
        }
        return true
    }

    function receive(notification) {
        if (!notification)
            return

        const appName = notification.appName || notification.desktopEntry || "Application"
        const appKey = preferenceKey(notification.desktopEntry || appName)
        const preference = appPreference(appKey)

        if (!preference.enabled) {
            notification.tracked = false
            return
        }

        const now = Date.now()
        recordSequence += 1
        const entry = {
            recordId: String(notification.id) + "-" + String(now) + "-" + String(recordSequence),
            id: notification.id,
            appKey: appKey,
            appName: appName,
            appIcon: notification.appIcon || "",
            summary: notification.summary || "Notification",
            body: notification.body || "",
            urgency: notification.urgency,
            timestamp: now,
            read: false
        }

        if (!notification.transient && preference.saveHistory && notification.lastGeneration !== true) {
            if (root.historyLoaded) {
                const existingHistory = Array.isArray(historyStore.history) ? historyStore.history : []
                historyStore.history = [entry].concat(existingHistory).slice(0, 100)
            } else {
                root.pendingHistoryEntries = [entry].concat(root.pendingHistoryEntries).slice(0, 100)
            }
        }

        if (!historyStore.dnd && preference.showPopups) {
            notification.tracked = true
            const nextActive = [notification].concat(activeNotifications || [])
            while (nextActive.length > 5) {
                const dropped = nextActive.pop()
                dropped.tracked = false
            }
            activeNotifications = nextActive
            notificationReceived(entry)
        } else {
            notification.tracked = false
        }
    }

    function dismiss(notificationId) {
        const retained = []
        for (let i = 0; i < activeNotifications.length; i++) {
            const notification = activeNotifications[i]
            if (notification.id === notificationId)
                notification.tracked = false
            else
                retained.push(notification)
        }
        activeNotifications = retained
    }

    function dismissAllActive() {
        for (let i = 0; i < activeNotifications.length; i++)
            activeNotifications[i].tracked = false
        activeNotifications = []
    }

    function removeHistory(recordId) {
        if (!root.historyLoaded) { root.historyStatus = "Notification history is still loading"; return }
        historyStore.history = (Array.isArray(historyStore.history) ? historyStore.history : [])
            .filter(item => item && item.recordId !== recordId)
    }

    function markAllRead() {
        if (!root.historyLoaded) { root.historyStatus = "Notification history is still loading"; return }
        historyStore.history = (Array.isArray(historyStore.history) ? historyStore.history : [])
            .map(item => Object.assign({}, item, { read: true }))
    }

    function clearHistory() {
        if (!root.historyLoaded) { root.historyStatus = "Notification history is still loading"; return }
        historyStore.history = []
    }

    function toggleDnd() {
        if (!root.historyLoaded) { root.historyStatus = "Notification history is still loading"; return }
        historyStore.dnd = !historyStore.dnd
        if (historyStore.dnd)
            dismissAllActive()
    }

    Process {
        id: ownerReader
        command: [
            "python3",
            decodeURIComponent(Qt.resolvedUrl("../../core/integrations/notification_status.py").toString().replace("file://", "")),
            "--shell-pid",
            String(Quickshell.processId)
        ]
        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    const result = JSON.parse(text)
                    root.serverOwnedByShell = result.ownedByCurrentShell === true
                    root.serverOwner = result.ownerPid
                        ? String(result.ownerComm || "process") + " · PID " + String(result.ownerPid)
                        : ""
                    if (result.status === "owned-by-current-shell")
                        root.serverStatus = "Registered by this Yujruu shell"
                    else if (result.status === "owned-by-other-process")
                        root.serverStatus = "Another notification service owns D-Bus; it was left untouched"
                    else if (result.status === "unowned")
                        root.serverStatus = "No process currently owns the notification D-Bus name"
                    else
                        root.serverStatus = result.reason || "Notification service ownership is unknown"
                } catch (error) {
                    root.serverStatus = "Could not read notification service ownership"
                    console.warn("Notification owner response:", error)
                }
            }
        }
        stderr: StdioCollector { id: ownerReaderErrors }
        onExited: (exitCode) => {
            if (exitCode !== 0 && root.serverStatus === "Checking notification service ownership…")
                root.serverStatus = ownerReaderErrors.text.trim() || "Notification service ownership could not be checked"
        }
    }

    Timer {
        interval: 1200
        repeat: false
        running: true
        onTriggered: root.refreshServerStatus()
    }

    NotificationServer {
        keepOnReload: true
        actionsSupported: false
        bodyMarkupSupported: false
        bodyHyperlinksSupported: false
        bodySupported: true
        persistenceSupported: false
        onNotification: notification => root.receive(notification)
    }

    FileView {
        id: historyFile
        path: Quickshell.dataDir + "/notifications.json"
        atomicWrites: true
        JsonAdapter {
            id: historyStore
            property var history: []
            property bool dnd: false
            property var appPreferences: ({})
        }
        onAdapterUpdated: { if (root.historyLoaded) writeAdapter() }
        onLoaded: {
            root.historyStatus = "Local notification history loaded"
            if (!Array.isArray(historyStore.history))
                historyStore.history = []
            else
                historyStore.history = historyStore.history.filter(item => item && typeof item === "object" && typeof item.recordId === "string")
            if (historyStore.history.length > 100)
                historyStore.history = historyStore.history.slice(0, 100)
            if (typeof historyStore.dnd !== "boolean")
                historyStore.dnd = false
            if (!historyStore.appPreferences || typeof historyStore.appPreferences !== "object"
                    || Array.isArray(historyStore.appPreferences))
                historyStore.appPreferences = ({})
            root.historyLoaded = true
            root.flushPendingHistory()
        }
        onSaved: root.historyStatus = "Local notification history saved"
        onSaveFailed: error => {
            root.historyStatus = "Could not save notification history: " + String(error)
            console.warn(root.historyStatus)
        }
        onLoadFailed: error => {
            root.historyStatus = "Could not load notification history: " + String(error)
            console.warn(root.historyStatus)
            root.historyLoaded = true
            historyStore.history = []
            root.flushPendingHistory()
        }
    }
}