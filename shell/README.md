# Desktop Shell

The shell is the unified Quickshell entry point for the Yujruu desktop.

## Components

- `main.qml`: owns the shell lifecycle and composes the desktop surfaces.
- `Dock.qml`: reusable horizontal Dock panel, instantiated per connected screen.
- `services/WindowService.qml`: one shared Hyprland window scanner for all Dock instances.
- `components/DynamicIsland.qml`: media status and controls through MPRIS.
- `components/EdgePanel.qml`: per-screen navigation and quick access.
- `components/QuickSettingsPanel.qml`: shared frequent system controls.
- `components/WorkspaceOverview.qml`: workspace and window overview.
- `components/DesktopWidgets.qml`: optional desktop widgets.
- `components/SmartLayoutPanel.qml`: session-only Hyprland layout presets.
- `services/NotificationService.qml`: notification history and Do Not Disturb state.

## Runtime

The intended stack is Hyprland on Wayland with Quickshell and Qt 6/QML.
The shell source is integrated, but it is not considered runtime-verified until
it has been launched on the target Quickshell/Qt version and its windows,
focus behavior, notifications, and multi-monitor layout have been exercised.

## Development checks

Python CI does not validate QML. The repository quality workflow therefore
runs a Qt QML parser/linter in addition to Python compilation, Bash syntax,
and unit tests. Missing Quickshell runtime modules on a generic CI runner may
still require a target-session smoke test.
