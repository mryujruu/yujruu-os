
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
OUTPUT_FILE = PROJECT_DIR / "docs" / "ARCHITECTURE.md"

CONTENT = r"""# Yujruu OS — System Architecture

**Project:** Yujruu OS
**Base:** Arch Linux
**Desktop:** Hyprland + Wayland
**Shell:** Quickshell
**UI:** Qt 6 / QML
**Current Core Language:** Python
**Future Language Evaluation:** Rust only when a measured technical need justifies it
**Service Manager:** systemd
**Status:** Early Development

---

# 1. Architecture Overview

Yujruu OS is a modular Linux operating system built around a custom desktop experience and a centralized system-management layer.

The architecture separates the desktop interface, applications, shared Core logic, background services, Linux integration, and the operating system base.

## Architecture Principles

- Lightweight performance.
- Modular components.
- Reusable system functionality.
- Native Linux integration.
- Safe and reversible system changes.
- Clear separation between UI and system logic.
- One integrated desktop experience with reversible feature modes.
- Optional Hybrid Gaming Mode and modular development tooling.

# 2. Architectural Layers

## Layer 1 — Desktop Experience

Responsible for global desktop interaction and presentation.

- Desktop Shell.
- Dock.
- App Launcher.
- Dynamic Island.
- Notification Center.
- Quick Settings Panel.
- Desktop Widgets.
- Workspace Overview.
- Smart Window Layouts.
- Session Drawer.

## Layer 2 — Yujruu Applications

Standalone user-facing applications.

- Home Dashboard.
- Settings.
- Wallpaper Center.
- Hardware Center.
- System Monitor.
- Clipboard Manager.
- Screenshot Tool.
- Update Center.
- Recovery Center.
- Yujruu Command Center.

## Layer 3 — Yujruu Core

Shared logic used by desktop components and applications.

- Configuration management.
- Application discovery.
- Hardware detection.
- Appearance management.
- System monitoring.
- Wallpaper management.
- Service management.
- Reversible feature modes.
- Diagnostics and recovery.
- Versioned IPC contracts and shared event dispatch.

The Core IPC transport is the user-session D-Bus. Its bus name, object path,
interface, event catalog, and compatibility rules are documented in
[ADR 0001](decisions/0001-core-ipc.md). The daemon runs as the logged-in user;
it is not a privileged system daemon.

## Layer 4 — Background Services

Planned services include:

- Yujruu Core Daemon.
- Appearance Service.
- Notification Service.
- Hardware Service.
- Environment Service.
- Diagnostics Service.
- Backup Service.
- Update Service.

Only services that provide a necessary function should run in the background.

## Layer 5 — Linux Integration

- Hyprland and Wayland.
- systemd and D-Bus.
- PipeWire and WirePlumber.
- NetworkManager and BlueZ.
- Btrfs and Snapper.

## Layer 6 — Operating System Base

- Arch Linux.
- Linux Zen Kernel.
- Pacman and yay.
- Pacmangr.
- GRUB and SDDM.
- Calamares.

# 3. Repository Structure

The current repository contains applications, shared Core modules, desktop shell components, documentation, and supporting resources.

Some directories are reserved for planned functionality and may not yet contain a complete implementation.

## Main Directories

| Directory | Responsibility |
|---|---|
| `apps/` | User-facing applications |
| `core/` | Shared system logic and integrations |
| `shell/` | Desktop shell components |
| `docs/` | Project documentation |
| `settings/` | Settings-related resources |
| `services/` | Service definitions and integrations |
| `packages/` | Packaging and installation definitions |
| `scripts/` | Development and maintenance scripts |
| `tests/` | Automated and integration tests |
| `themes/` | Theme resources |
| `wallpapers/` | Local wallpaper assets |
| `backups/` | Development backups |

Development backups are not runtime components.

# 4. Desktop Shell Architecture

The Desktop Shell is built with Quickshell and Qt 6 / QML.

## 4.1 Dock

Current files:

- `shell/dock.qml`
- `core/dock/window_scanner.py`
- `core/dock/window_capture.py`

Responsibilities:

- Application detection.
- Window detection.
- Window focusing.
- Running application indicators.
- Window previews.
- Power menu interactions.

Planned improvements:

- Horizontal bottom layout.
- Smooth icon animations.
- Dock customization.
- Improved window previews.

The Dock must reuse existing window-scanning logic instead of creating another scanner.

## 4.2 App Launcher

Current files:

- `apps/launcher/main.qml`
- `apps/launcher/planets.json`
- `core/launcher/app_scanner.py`
- `core/launcher/window_monitor.py`

Responsibilities:

- Application discovery.
- Application icon discovery and presentation beside application names.
- Search.
- Application launching.
- Keyboard navigation.
- Window-related interactions.

The default experience is search-focused, with application icons displayed beside matching application names in search results.

The primary experience must not become a default favorites grid.

Circular presentation is an optional mode, not a replacement for the primary search experience.

## 4.3 Dynamic Island

Planned global desktop component.

Responsibilities:

- Notification presentation.
- Media information.
- Optional quick controls.
- Expandable interface.
- Responsive behavior.

It should consume shared notification and media information.

## 4.4 Quick Settings

Planned desktop component.

Responsibilities:

- Network controls.
- Bluetooth controls.
- Audio output selection.
- Microphone controls.
- Brightness controls.
- Appearance controls.
- Power profile selection.
- Night Light where supported.
- Airplane Mode where supported.
- Supported quick system actions.

Only controls supported by the current hardware and system configuration should be displayed.

Detailed configuration remains inside Settings.

## 4.5 Desktop Widgets

Planned optional widgets:

- Desktop Clock.
- Weather.
- Desktop System Monitor.

Widgets should be independently configurable and removable.

They must not require unnecessary permanent background services.

## 4.6 Session Drawer

Planned session actions:

- Lock Screen.
- Log Out.
- Sleep.
- Restart.
- Shut Down.

Session actions must remain separate from power profiles.

## 4.7 Workspace Overview and Smart Window Layouts

### Workspace Overview

Workspace Overview provides a visual overview of virtual desktops
and their windows.

Planned functionality:

- Workspace visualization.
- Window previews.
- Workspace switching.
- Window selection.
- Keyboard-driven navigation.
- Hyprland integration.

### Smart Window Layouts

Smart Window Layouts provides optional predefined window arrangements.

Planned functionality:

- Optional predefined window arrangements.
- Smart arrangement suggestions where practical.
- Hyprland integration.
- Keyboard-driven layout selection.
- User control over window placement.

Smart Window Layouts must complement Workspace Overview and Hyprland.
They must not introduce a competing window manager or unnecessary
permanent background services.

# 5. Application Architecture

Applications should be modular and reuse shared Core functionality.

## 5.1 Home Dashboard

Current file:

`apps/home/main.qml`

Responsibilities:

- Compact system overview.
- Important system status.
- Hardware summary.
- Access to major applications.

Detailed hardware information belongs in Hardware Center.

## 5.2 Settings

Current file:

`apps/settings/main.qml`

Current settings areas include:

- Appearance.
- Display.
- Sound.
- Network.
- Bluetooth.
- Keyboard and Mouse.
- Power and Battery.
- Hardware.
- Gaming.
- System.
- About.

Settings should configure existing components rather than reimplement their functionality.

## 5.3 Wallpaper Center

Current files:

- `apps/wallpaper/main.qml`
- `core/wallpaper/wallpaper.py`
- `core/wallpaper/state.json`

Wallpaper assets are stored in:

`wallpapers/`

Responsibilities:

- Wallpaper browsing.
- Full-screen preview.
- Wallpaper application.
- Local and online sources.
- Live wallpapers.
- Wallpaper Collections.
- Smooth transitions.

The intended interface is a cinematic full-screen carousel rather than a conventional sidebar or grid.

Wallpaper Core applies wallpapers and tracks state.

Chromatic Engine handles wallpaper-derived colors.

Wallpaper preview must use a temporary preview-and-commit lifecycle.

- Previewing a wallpaper must not permanently save the selection.
- Enter or explicit confirmation commits the selected wallpaper.
- Escape cancels the preview.
- Cancellation restores the previous wallpaper.
- Cancellation also restores the previous extracted colors, accent color, and appearance state.
- The previous committed state must remain intact until confirmation.

## 5.4 Hardware Center

Planned standalone application.

Responsibilities:

- CPU information.
- RAM information.
- GPU information.
- Storage devices.
- Motherboard information.
- BIOS / UEFI.
- Audio devices.
- Network devices.
- USB and PCI devices.
- Cooling information where supported.
- Boot information.
- Hardware diagnostics.

## 5.5 System Monitor

Current file:

`core/system_monitor.py`

Provides shared system statistics.

Planned application functionality:

- Detailed system statistics.
- Process information.
- Network activity.
- GPU monitoring where supported.
- Temperature information.
- Performance diagnostics.

The System Monitor must be the single shared source of system monitoring data.

Home Dashboard, Desktop System Monitor widgets, Yujruu Observatory, and other consumers must reuse this source instead of creating independent monitoring engines.

Consumers should request only the information they need and use appropriate update intervals.

## 5.6 Additional Applications

Planned applications:

- Clipboard Manager.
- Screenshot Tool.
- Update Center.
- Recovery Center.
- Yujruu Command Center.

Each application must have a clearly defined responsibility.

# 6. Core Architecture

The Core is the shared system-logic layer.

It should be independent of the visual presentation of individual applications.

## 6.1 Appearance

Current files:

- `core/appearance.py`
- `core/appearance.json`

Responsibilities:

- Shared appearance configuration.
- Accent colors.
- Transparency.
- Blur settings.
- Appearance persistence.

Future functionality:

- Automatic color extraction.
- Manual palette editing.
- Theme Presets.
- Appearance validation.

## 6.2 Dock Integration

Current files:

- `core/dock/window_scanner.py`
- `core/dock/window_capture.py`

Provides window information and capture functionality for the Dock.

## 6.3 Launcher Integration

Current files:

- `core/launcher/app_scanner.py`
- `core/launcher/window_monitor.py`

Provides application discovery and window-related information.

## 6.4 Wallpaper Integration

Current files:

- `core/wallpaper/wallpaper.py`
- `core/wallpaper/state.json`

Manages wallpaper operations and current wallpaper state.

## 6.5 System Monitoring

Current file:

`core/system_monitor.py`

Provides shared system statistics and resource monitoring.

This module is the authoritative shared monitoring source for desktop components and applications.

Other components must reuse its data rather than implementing duplicate collectors.

## 6.6 Service Management

Current files:

- `core/service_control.py`
- `core/services_monitor.py`
- `core/services-database.json`

Responsibilities:

- Service information.
- Service monitoring.
- Service control.
- Service classification.

Critical system dependencies must be protected.

# 7. Future Core Modules

Future modules may include:

- Shared APIs.
- Configuration management.
- Core Daemon.
- Diagnostics.
- Hardware detection.
- Notifications.
- Reversible feature modes.
- Recovery.
- Updates.
- Inter-process communication.

These are architectural targets, not claims that these modules already exist.

Introduce them when their responsibilities and interfaces are clear.

# 8. Python and Rust Responsibilities

## Python

Python currently supports:

- System helper scripts.
- Application discovery.
- Window scanning.
- Screenshot capture.
- Initial system monitoring.
- Service management integrations.
- Wallpaper integration.

Python modules should remain modular and reusable.

## Rust

Rust is planned for components where a compiled implementation is beneficial.

Potential responsibilities:

- Core Daemon.
- Shared APIs.
- Configuration validation.
- IPC infrastructure.
- Performance-sensitive operations.
- System event processing.

Existing working Python components should not be rewritten without a measurable technical reason.

# 9. Inter-Process Communication

Applications, Core modules, and background services need documented interfaces.

Possible mechanisms:

- D-Bus.
- Unix domain sockets.
- Controlled subprocess communication.
- Structured JSON messages.
- Native Linux APIs.

The project should select a consistent IPC approach before implementing competing communication systems.

Rules:

1. Validate external input.
2. Return structured errors.
3. Avoid blocking the desktop UI.
4. Use asynchronous operations for long-running tasks.
5. Restrict privileged operations.
6. Document APIs and message formats.

# 10. Configuration Architecture

Shared settings must have one authoritative owner.

Current appearance configuration:

- `core/appearance.json`
- `core/appearance.py`

Future configuration should support:

- Accent colors.
- Transparency.
- Blur.
- Theme selection.
- Animation preferences.
- Appearance presets.
- Component preferences.

Configuration rules:

- Validate values.
- Provide defaults.
- Handle missing files safely.
- Avoid conflicting configuration copies.
- Support backup and restore.
- Preserve user settings during updates.

# 11. Chromatic Engine

The Chromatic Engine manages the visual identity of the desktop.

Responsibilities:

- Accent color management.
- Wallpaper color extraction.
- Automatic palettes.
- Manual palette editing.
- Transparency.
- Blur.
- Theme Presets.
- Theme persistence.

It provides shared appearance information to the Dock, Launcher, Settings, Wallpaper Center, and other desktop components.

# 12. Wallpaper Architecture

Wallpaper functionality is divided into three responsibilities.

## Wallpaper Center

Owns the user interface:

- Browsing.
- Previewing.
- Collections.
- Selection.
- User preferences.

## Wallpaper Core

Owns wallpaper operations:

- Applying wallpapers.
- Tracking current wallpaper.
- Managing wallpaper state.
- Handling transitions.
- Coordinating wallpaper sources.

## Chromatic Engine

Owns wallpaper-related appearance changes:

- Color extraction.
- Palette generation.
- Accent synchronization.

These responsibilities should remain separate.

# 13. Notification Architecture

The Notification System is planned to manage:

- Notification reception.
- Notification presentation.
- Notification history.
- Notification preferences.
- Do Not Disturb.
- Notification clearing.

Notification Center and Dynamic Island are presentation components that should consume the same notification data source.

Notification History must not be implemented independently inside each desktop component.

# 14. Full Experience Switch

Yujruu OS provides one coherent desktop experience. Feature modes modify owned settings without creating separate desktop environments or user profiles.

## Daily Use

The normal desktop state and default behavior.

## Hybrid Gaming Mode

A reversible optimization layer over the current session. It may integrate supported power profiles, GameMode, optional overlays, and per-game settings when available.

## Development Tooling

Optional developer tools, language toolchains, and workspace presets. These do not create a separate operating-system profile.

## Lightweight Optimizations

Individual user-controlled changes to visual effects and optional features. They are not a separate environment profile.

The Full Experience Switch manages:

- Explicit mode selection and current-state reporting.
- Capability detection before applying a setting.
- Recording previous values for every setting it changes.
- Restoring only settings owned by the mode.
- Rolling back partial transitions when an operation fails.
- Clear transition and recovery errors.
- Preserving installed applications, user data, protected services, and unrelated user changes.

# 15. Background Services Architecture

systemd remains the underlying service manager.

Yujruu OS provides an optional management layer.

Service rules:

- Avoid unnecessary startup services.
- Prefer on-demand activation where appropriate.
- Protect essential system services.
- Check dependencies before modifying services.
- Avoid aggressive polling.
- Provide clear service descriptions.
- Support restoring default configurations.

# 16. Security Architecture

Security is a core system requirement.

1. Never execute privileged operations without authorization.
2. Avoid running the desktop shell as root.
3. Validate user input.
4. Protect critical system services.
5. Preserve firewall functionality.
6. Make system changes reversible where possible.
7. Avoid unnecessary background privileges.
8. Restrict access to sensitive configuration files.
9. Use native Linux permission mechanisms.
10. Require confirmation for destructive operations.

Applications should use the minimum privileges required.

# 17. Performance Architecture

Yujruu OS is designed to remain lightweight.

Performance requirements:

- Avoid unnecessary background processes.
- Avoid excessive polling.
- Reuse shared monitoring data.
- Keep desktop animations efficient.
- Avoid blocking QML rendering.
- Load optional features only when needed.
- Keep widgets optional.
- Avoid duplicate monitoring engines.
- Avoid unnecessary resource-heavy effects.

System monitoring should use appropriate update intervals and event-driven data where practical.

All desktop consumers must reuse the shared System Monitor data source instead of running duplicate monitoring collectors.

# 18. Backup and Recovery Architecture

The Recovery System is responsible for restoring supported system states and configuration.

Planned integrations:

- Btrfs.
- Snapper.
- System Restore Points.
- Configuration backups.
- Settings Backup.
- Recovery interface.

Recovery operations must be validated and documented.

A backup is not considered a verified restore point until its recovery procedure has been tested.

# 19. Linux Platform Integration

## Desktop

- Hyprland.
- Wayland.
- Quickshell.
- Qt 6 / QML.

## System

- Arch Linux.
- Linux Zen Kernel.
- systemd.
- D-Bus.

## Audio

- PipeWire.
- WirePlumber.

## Networking

- NetworkManager.
- BlueZ.

## Filesystem and Recovery

- Btrfs.
- Snapper.

## Distribution

- GRUB.
- SDDM.
- Calamares.
- Pacman.
- yay.
- Pacmangr.

Yujruu OS should integrate with these technologies rather than replacing mature Linux infrastructure without a clear technical reason.

# 20. Distribution Architecture

Yujruu OS has two related deliverables.

## Complete Distribution

Includes:

- Arch Linux base.
- Yujruu desktop configuration.
- Yujruu applications.
- Required system packages.
- Installation configuration.
- Default desktop experience and feature-mode configuration.

## Modular Components

Where technically possible, individual Yujruu components should be installable on compatible Arch Linux systems.

Components should declare:

- Dependencies.
- Required services.
- Configuration paths.
- Installation steps.
- Removal steps.
- Compatibility requirements.

System-wide modifications should be opt-in and reversible.

# 21. Testing Architecture

Testing must happen at multiple levels.

## Component Tests

Test individual Core modules and application logic.

## Integration Tests

Test communication between:

- Desktop Shell and Core.
- Applications and Core.
- Wallpaper Center and Chromatic Engine.
- Notification System and Desktop Shell.
- System Monitor and desktop widgets.

## System Tests

Test:

- Boot.
- Hardware detection.
- Service management.
- Network integration.
- Audio integration.
- Recovery.
- Updates.
- Performance.

## Release Tests

Test clean installation, upgrades, and system recovery before distributing a release.

## State and Recovery Tests

Test:

- Wallpaper preview cancellation restores the previous wallpaper and appearance state.
- Wallpaper confirmation persists the selected wallpaper.
- Failed mode transitions restore the settings owned by that transition where possible.
- Recovery procedures actually restore the intended system state.
- Backup creation and restore verification are tested separately.

# 22. Development Principles

1. Preserve working functionality.
2. Reuse existing components.
3. Avoid duplicate system logic.
4. Separate UI from Core logic.
5. Keep optional features modular.
6. Use native Linux interfaces.
7. Protect critical system functionality.
8. Make risky changes reversible.
9. Keep desktop interactions responsive.
10. Maintain consistent visual design.
11. Document new architecture decisions.
12. Test integrations before declaring features complete.

# 23. Architecture Evolution

The architecture will evolve as the project develops.

New modules should be introduced only when their responsibilities and interfaces are understood.

Existing Python components may later be integrated with Rust services where appropriate.

The architecture must reflect the actual implementation rather than claiming planned features already exist.

# Final Architecture Goal

Yujruu OS aims to become a modular Linux ecosystem with its own desktop environment, applications, system-management layer, and distribution infrastructure.

Its identity is based on:

- Linux-native behavior.
- Intelligent system management.
- Minimal desktop design.
- Gaming and development support.
- Lightweight performance.
- Modular customization.
- Reliable system integration.

The objective is not simply to customize Arch Linux.

The objective is to build a complete operating system with its own architecture and user experience.
"""


def main():
    if not PROJECT_DIR.is_dir():
        raise SystemExit(f"Project directory not found: {PROJECT_DIR}")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    temporary_file = OUTPUT_FILE.with_suffix(".md.tmp")
    temporary_file.write_text(CONTENT, encoding="utf-8")

    written_content = temporary_file.read_text(encoding="utf-8")

    if written_content != CONTENT:
        temporary_file.unlink(missing_ok=True)
        raise SystemExit("Verification failed: written content does not match.")

    if len(written_content.splitlines()) < 300:
        temporary_file.unlink(missing_ok=True)
        raise SystemExit("Verification failed: document is unexpectedly short.")

    temporary_file.replace(OUTPUT_FILE)

    final_content = OUTPUT_FILE.read_text(encoding="utf-8")

    print("Architecture document created successfully.")
    print(f"Path: {OUTPUT_FILE}")
    print(f"Lines: {len(final_content.splitlines())}")
    print(f"Size: {OUTPUT_FILE.stat().st_size} bytes")
    print(f"Verification: {'PASS' if final_content == CONTENT else 'FAIL'}")


if __name__ == "__main__":
    main()
