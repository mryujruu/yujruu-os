from pathlib import Path
import shutil

file = Path.home() / "Projects/yujruu-os/apps/settings/main.qml"
source = file.read_text()

backup = file.with_name("main.qml.before-search")
shutil.copy2(file, backup)

if "property string serviceSearch:" not in source:
    marker = 'property string serviceFilter: "All"'
    if marker not in source:
        raise SystemExit("Filter property not found")

    source = source.replace(
        marker,
        marker + '\n    property string serviceSearch: ""',
        1
    )

marker = '''        Repeater {
            model: root.backgroundServices.filter(function(service) {'''

search_ui = '''        TextField {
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
                border.color: Qt.rgba(root.secondaryTextColor.r, root.secondaryTextColor.g, root.secondaryTextColor.b, 0.2)
            }
        }

''' + marker

if "Search services..." not in source:
    if marker not in source:
        raise SystemExit("Services repeater not found")
    source = source.replace(marker, search_ui, 1)

old = '''                return root.serviceFilter === "All" ||
                       service.category === root.serviceFilter'''

new = '''                var matchesCategory = root.serviceFilter === "All" ||
                                      service.category === root.serviceFilter
                var query = root.serviceSearch.trim().toLowerCase()
                var matchesSearch = service.name.toLowerCase().includes(query) ||
                                    service.description.toLowerCase().includes(query)
                return matchesCategory && matchesSearch'''

if "matchesSearch" not in source:
    if old not in source:
        raise SystemExit("Filter condition not found")
    source = source.replace(old, new, 1)

file.write_text(source)
print("Service search added successfully.")
print("Backup:", backup)
