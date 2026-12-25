# Desktop Shell

The shell directory contains early Quickshell/QML desktop surfaces.

## Current files

- `main.qml`: minimal shell preview entry point.
- `dock.qml`: Dock panel implementation.
- `components/DynamicIsland.qml`: Dynamic Island presentation component.
- `assets/icons/`: icon assets used by shell components.

## Runtime

The intended desktop stack is Hyprland on Wayland with Quickshell and Qt 6/QML.
The shell is not yet a complete session implementation. Startup ordering,
IPC lifecycle, multi-monitor behavior, notifications, Quick Settings, and
session recovery still require integration and live testing.

## Development

Use the Quickshell and Qt versions supported by the target system. Validate
QML imports against the installed Quickshell modules; Python CI does not prove
that QML components load or behave correctly.
