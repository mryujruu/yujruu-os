import Quickshell
import Quickshell.Io
import Quickshell.Services.Notifications
import QtQuick

QtObject {
    id: root

    property var activeNotifications: []
    readonly property var history: historyStore.history
    readonly property bool dnd: historyStore.dnd
    readonly property int unreadCount: historyStore.history.filter(item => !item.read).length
    readonly property var knownApps: {
        const apps = ({})
        const preferences = historyStore.appPreferences || ({})
        Object.keys(preferences).forEach(key => {
            const preference = preferences[key] || ({})
            apps[key] = { key: key, name: preference.name || key.replace(/^app:/, "") }
        })
        const entries = historyStore.history || []
        entries.forEach(item => {
            const key = item.appKey || root.preferenceKey(item.appName)
            if (!apps[key])
                apps[key] = { key: key, name: item.appName || key.replace(/^app:/, "") }
        })
        return Object.keys(apps).sort().map(key => apps[key])
    }

    property int recordSequence: 0
    signal notificationReceived(var entry)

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
        if (typeof key !== "string" || !key.startsWith("app:")
                || !["enabled", "showPopups", "saveHistory"].includes(setting)
                || typeof value !== "boolean")
            return false

        const preferences = Object.assign({}, historyStore.appPreferences || ({}))
        const current = Object.assign({}, appPreference(key), preferences[key] || ({}))
        current[setting] = value
        preferences[key] = current

        const keys = Object.keys(preferences)
        while (keys.length > 50) {
            const oldest = keys.shift()
            if (oldest !== key)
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

        if (!notification.transient && preference.saveHistory) {
            const nextHistory = [entry].concat(historyStore.history || [])
            historyStore.history = nextHistory.slice(0, 100)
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
        historyStore.history = historyStore.history.filter(item => item.recordId !== recordId)
    }

    function markAllRead() {
        historyStore.history = historyStore.history.map(item => Object.assign({}, item, { read: true }))
    }

    function clearHistory() {
        historyStore.history = []
    }

    function toggleDnd() {
        historyStore.dnd = !historyStore.dnd
        if (historyStore.dnd)
            dismissAllActive()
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
        onAdapterUpdated: writeAdapter()
        onLoaded: {
            if (!Array.isArray(historyStore.history))
                historyStore.history = []
            if (historyStore.history.length > 100)
                historyStore.history = historyStore.history.slice(0, 100)
            if (!historyStore.appPreferences || typeof historyStore.appPreferences !== "object"
                    || Array.isArray(historyStore.appPreferences))
                historyStore.appPreferences = ({})
        }
    }
}