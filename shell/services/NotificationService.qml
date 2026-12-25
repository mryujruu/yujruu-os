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

    function receive(notification) {
        if (!notification)
            return

        notification.tracked = true
        const now = Date.now()
        const entry = {
            recordId: String(notification.id) + "-" + String(now),
            id: notification.id,
            appName: notification.appName || notification.desktopEntry || "Application",
            appIcon: notification.appIcon || "",
            summary: notification.summary || "Notification",
            body: notification.body || "",
            urgency: notification.urgency,
            timestamp: now,
            read: false
        }

        if (!notification.transient) {
            const nextHistory = [entry].concat(historyStore.history || [])
            historyStore.history = nextHistory.slice(0, 100)
        }

        if (!historyStore.dnd)
            activeNotifications = [notification].concat(activeNotifications).slice(0, 5)
    }

    function dismiss(notificationId) {
        const next = []
        for (let i = 0; i < activeNotifications.length; i++) {
            const notification = activeNotifications[i]
            if (notification.id === notificationId)
                notification.tracked = false
            else
                next.push(notification)
        }
        activeNotifications = next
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
        }
        onAdapterUpdated: writeAdapter()
        onLoaded: {
            if (!Array.isArray(historyStore.history))
                historyStore.history = []
            if (historyStore.history.length > 100)
                historyStore.history = historyStore.history.slice(0, 100)
        }
    }
}
