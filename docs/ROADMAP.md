
# Yujruu OS — Project Roadmap

> An independent, intelligent, lightweight Arch-based operating system with a unified desktop experience and reversible system modes.

## Implementation status

Use `[x]` only for functionality present in source, `[~]` for a partial implementation or placeholder, and `[ ]` for work not yet implemented. Source presence does not imply runtime validation. The detailed repository comparison is maintained in [Feature Audit](FEATURE_AUDIT.md). Re-check this audit whenever implementation changes.

## 1. Project Vision

Yujruu OS is an Arch Linux-based operating system built around
a custom desktop experience and an intelligent system-management
layer.

### Core Principles

- Lightweight and performance-focused.
- Linux-native design and behavior.
- Modular architecture.
- One integrated desktop experience, controlled by Full Experience Switch.
- Hybrid Gaming Mode, which applies reversible gaming optimizations without creating a separate desktop or user environment.
- Development tooling and workspace presets remain optional feature sets, not separate operating-system profiles.
- Lightweight optimizations remain user-controlled settings, not a competing environment.
- User-controlled customization.
- Minimal background services.
- No unnecessary applications or visual clutter.
- Compatible with standard Arch Linux systems where possible.

---

# 2. System Architecture

Yujruu OS is organized into six major layers.

## Layer 1 — Desktop Experience

Responsible for the visual desktop and user interaction.

Components:

- Quickshell.
- Desktop Shell.
- Dock.
- Smart Window Layouts.
- App Launcher.
- Dynamic Island.
- Quick Settings.
- Desktop Widgets.
- Notification Center.
- Session Drawer.
- Workspace Overview.
- Window Management.

## Layer 2 — Yujruu Applications

Standalone applications for system management.

Components:

- Settings.
- Hardware Center.
- System Monitor.
- Yujruu Observatory.
- Clipboard Manager.
- Screenshot Tool.
- Wallpaper Center.
- Update Center.
- Environment Manager.
- Recovery Center.
- Service Manager.
- Yujruu Command Center.

## Layer 3 — Yujruu Core

Shared system logic and APIs.

Components:

- Python-based core services for the current implementation; evaluate Rust later only when a measured performance, safety, or concurrency need justifies it.
- Configuration Manager.
- IPC Communication.
- D-Bus Integration.
- Shared subsystem communication contracts.
- Hardware Detection.
- Permission Management.
- Profile Management.
- System Diagnostics.
- Backup Management.
- Event Management.

## Layer 4 — Core Services

Background services that provide system functionality.

Components:

- Yujruu Core Daemon.
- Environment Service.
- Appearance Service.
- Wallpaper Service.
- Hardware Service.
- Diagnostics Service.
- Backup Service.
- Notification Service.
- Update Service.

Services should be event-driven where possible and avoid unnecessary polling.

The Core Daemon coordinates shared system functionality but must not take ownership of every subsystem's internal logic. Subsystem responsibilities should remain clearly separated.

IPC implementation details remain an explicit engineering decision until the communication requirements and trade-offs have been evaluated. Avoid implementing competing IPC systems.

## Layer 5 — Linux Desktop Integration

- Hyprland.
- Wayland.
- systemd.
- PipeWire / WirePlumber.
- NetworkManager.
- BlueZ.
- D-Bus.
- Btrfs.
- Snapper.

## Layer 6 — Operating System Base

- Arch Linux.
- Linux Zen Kernel.
- Pacman.
- yay.
- Pacmangr.
- GRUB.
- SDDM.
- Calamares.

---

# 3. Desktop Shell Roadmap

## 3.1 Dock

- [x] Initial vertical Dock implementation.
- [x] Application detection.
- [x] Running application indicators.
- [x] Window focusing.
- [x] Multi-window support.
- [x] Window preview functionality.
- [x] Power menu.
- [ ] Horizontal bottom Dock layout.
- [ ] Smooth icon hover animations.
- [ ] Improve window preview animations.
- [ ] Improve multi-window interactions.
- [ ] Dock customization settings.
- [ ] Configurable icon size and spacing.

## 3.2 App Launcher

- [x] Existing QML Launcher and application-discovery backend.
- [x] Planet/category organization and custom collections backend.
- [~] Search and navigation experience (requires completion and runtime verification).
- [ ] Installed application search quality and result ranking.
- [ ] System Actions and Settings-destination search.
- [ ] Full keyboard navigation and accessibility audit.
- [ ] Reliable application icon resolution for every search result.
- [ ] Launcher customization settings.
- [ ] Circular Launcher as an optional presentation mode.

The search-focused Launcher remains the default experience.
Circular Launcher is optional.

## 3.3 Dynamic Island

- [x] Standalone expandable QML component.
- [x] Basic MPRIS player discovery, metadata, and playback controls.
- [x] Animated compact/expanded presentation.
- [ ] Integrate into the real top-level Quickshell session.
- [ ] Notification and temporary system-event integration.
- [ ] Optional quick controls and status indicators.
- [ ] Auto-dismiss and user-controlled visibility.
- [ ] Shared design tokens and accessibility.

## 3.4 Quick Settings Panel

- [ ] Wi-Fi controls.
- [ ] Bluetooth controls.
- [ ] Audio volume controls.
- [ ] Audio output selection.
- [ ] Microphone controls.
- [ ] Brightness controls.
- [ ] Night Light control.
- [ ] Airplane Mode where supported.
- [ ] Power profile selection.
- [ ] Panel customization.

Quick Settings provides fast access to existing system controls.
It must not duplicate the full Settings application.

## 3.5 Desktop Widgets

### Desktop Clock

- [ ] Optional desktop clock.
- [ ] 12-hour and 24-hour formats.
- [ ] Custom positioning.
- [ ] Custom typography.
- [ ] Minimal visual styles.
- [ ] Visibility controls.

### Weather Widget

- [ ] Current weather.
- [ ] Temperature.
- [ ] Weather conditions.
- [ ] Optional forecast.
- [ ] Location configuration.
- [ ] Automatic refresh with reasonable intervals.
- [ ] Optional desktop visibility.

Widgets must remain optional and lightweight.

## 3.6 Workspace Overview

- [ ] Workspace overview interface.
- [ ] Window previews.
- [ ] Workspace switching.
- [ ] Window selection.
- [ ] Keyboard navigation.
- [ ] Smooth transitions.

### Smart Window Layouts

- [ ] Optional predefined window arrangements.
- [ ] Smart window arrangement suggestions where practical.
- [ ] Hyprland integration.
- [ ] Keyboard-driven layout selection.
- [ ] Preserve user control over window placement.
- [ ] Lightweight implementation without unnecessary background services.

Smart Window Layouts must complement Workspace Overview and Hyprland rather than introduce a competing window manager.

## 3.7 Session Drawer

- [ ] Dedicated session interface.
- [ ] Sleep.
- [ ] Restart.
- [ ] Shut Down.
- [ ] Log Out.
- [ ] Lock Screen.
- [ ] Session confirmation where necessary.

Session actions must remain separate from power profiles
such as Balanced, Performance, and Power Saver.

---

# 4. Wallpaper Center

A dedicated wallpaper management application integrated
with the Chromatic Engine.

## 4.1 Wallpaper Browser

- [x] Full-screen wallpaper picker and cinematic preview.
- [x] Horizontal carousel and animated local navigation.
- [x] Local wallpaper discovery and thumbnail cache.
- [ ] Wallpaper search and useful metadata.
- [ ] Wallpaper Collections and collection management.
- [ ] Online wallpaper source adapters with attribution and license metadata.
- [ ] Verify xLonely provider availability, API, and licensing before integration.

## 4.2 Wallpaper Collections

- [ ] Create collections.
- [ ] Rename collections.
- [ ] Add and remove wallpapers.
- [ ] Browse collections.
- [ ] Set collection wallpapers.
- [ ] Optional automatic rotation.

## 4.3 Wallpaper Engine

- [ ] Static wallpapers.
- [ ] Live wallpapers.
- [ ] Live wallpaper previews.
- [ ] Wallpaper source management.
- [ ] Wallpaper application.
- [ ] Wallpaper persistence.
- [ ] Wallpaper transition configuration.

## 4.4 Smooth Wallpaper Transitions

- [x] Initial awww integration.
- [x] Basic fade transition.
- [ ] Improve transition smoothness.
- [ ] Configurable transition duration.
- [ ] Additional transition styles.
- [ ] Consistent color updates during transitions.
- [ ] Avoid unnecessary wallpaper reloading.

The existing awww-based transition implementation should be
improved rather than replaced without a technical reason.

## 4.5 Wallpaper Selection Behavior

- [x] Live preview through the existing wallpaper backend.
- [x] Enter or click to confirm.
- [x] Escape to cancel.
- [x] Backend records the previous wallpaper and appearance before preview changes.
- [x] Cancel path restores the previous wallpaper, appearance configuration, and wallpaper state when successful.
- [x] Temporary preview metadata is kept separate from committed wallpaper state.
- [ ] Integration tests for success, cancel, missing prior wallpaper, interrupted preview, and rollback failures.
- [ ] Keep the UI open and recoverable if rollback fails (current QML exits after a failed cancel attempt).

---

# 5. Chromatic Engine

Centralized appearance and color management.

## 5.1 Dynamic Colors

- [x] Shared appearance configuration.
- [x] Accent color configuration.
- [x] Transparency configuration.
- [x] Blur configuration.
- [x] Chromatic palette extraction from wallpaper images.
- [x] Wallpaper preview/apply calls the existing Chromatic extractor.
- [~] Persisted dynamic palette is consumed by some components, but not yet the complete desktop.
- [ ] Automatic-follow preference separate from wallpaper selection.
- [ ] Manual semantic palette editing and contrast validation.
- [ ] Consistent design-token application across all shell components and apps.

## 5.2 Theme Presets

- [ ] Built-in theme presets.
- [ ] Save custom themes.
- [ ] Apply themes.
- [ ] Rename and delete custom themes.
- [ ] Import and export themes.
- [ ] Theme preview.
- [ ] Wallpaper and accent color synchronization.
- [ ] Restore default appearance.

Theme Presets should use the existing appearance system
rather than creating a separate configuration engine.

## 5.3 Appearance Integration

- [ ] Shell theme integration.
- [ ] Settings theme integration.
- [ ] Launcher theme integration.
- [ ] Dock theme integration.
- [ ] Notification theme integration.
- [ ] Quick Settings theme integration.
- [ ] Consistent blur and transparency.

---

# 6. Appearance System

Controls the overall desktop layout and presentation.

## 6.1 Desktop Layout Presets

- [ ] Default layout.
- [ ] Minimal layout.
- [ ] Productivity layout.
- [ ] Gaming layout.
- [ ] Custom layouts.
- [ ] Save and restore layouts.
- [ ] Preview layouts before applying.
- [ ] Reset to default layout.

Layout presets control the arrangement and visibility of
desktop components. They remain independent of system feature modes.

## 6.2 Customization

- [ ] Dock positioning and size.
- [ ] Widget positioning.
- [ ] Dynamic Island visibility.
- [ ] Desktop component visibility.
- [ ] Animation preferences.
- [ ] Blur and transparency controls.
- [ ] Appearance backup and restore.

---

# 7. Notification System

A centralized notification management system.

- [ ] Notification service.
- [ ] Desktop notification presentation.
- [ ] Dynamic Island integration.
- [ ] Notification Center.
- [ ] Notification History.
- [ ] Clear individual notifications.
- [ ] Clear all notifications.
- [ ] Notification categories.
- [ ] Application notification preferences.
- [ ] Do Not Disturb mode.
- [ ] Notification persistence settings.

Notification History stores previous notifications
separately from currently active notifications.

---

# 8. System Monitor

A Linux-native system monitoring experience.

## 8.1 Core Monitoring

- [x] Initial CPU monitoring.
- [x] Initial RAM monitoring.
- [ ] CPU usage and information.
- [ ] Memory usage.
- [ ] GPU information and usage.
- [ ] Storage information.
- [ ] Network activity.
- [ ] Temperature sensors.
- [ ] System uptime.
- [ ] Process information.
- [ ] Hardware monitoring integration.

## 8.2 Desktop System Monitor

- [ ] Compact desktop monitoring widget.
- [ ] CPU usage display.
- [ ] RAM usage display.
- [ ] GPU usage where supported.
- [ ] Storage overview.
- [ ] Network activity.
- [ ] Configurable displayed metrics.
- [ ] Optional visibility.
- [ ] Configurable refresh behavior.

The System Monitor must provide one shared source of monitoring data.

The Home Dashboard, Desktop System Monitor widgets, Yujruu Observatory, and other monitoring consumers must reuse this source instead of creating independent monitoring engines.

The existing core/system_monitor.py functionality should be extended rather than duplicated. Monitoring should avoid unnecessary polling and use reasonable refresh intervals.

## 8.3 Yujruu Observatory

- [ ] Detailed system overview.
- [ ] Hardware statistics.
- [ ] Resource monitoring.
- [ ] Process inspection.
- [ ] Performance diagnostics.
- [ ] Historical statistics where practical.

Yujruu Observatory must reuse the shared System Monitor data source rather than implementing another monitoring engine.

This is a Linux-native observability application, not a Windows-style Task Manager clone.

---

# 9. Hardware Center

A dedicated hardware information and management application.

- [ ] CPU information.
- [ ] RAM information.
- [ ] GPU information.
- [ ] Storage devices.
- [ ] Motherboard information.
- [ ] BIOS / UEFI information.
- [ ] Audio devices.
- [ ] Network devices.
- [ ] USB devices.
- [ ] PCI devices.
- [ ] Cooling information where supported.
- [ ] System boot information.
- [ ] On-demand hardware refresh.
- [ ] Hardware diagnostics.

The Home dashboard should display only a compact hardware
summary and provide access to the full Hardware Center.

---

# 10. Settings Application

Centralized system configuration.

Pages:

- [~] Appearance (accent, light/dark, transparency, blur; theme presets remain planned).
- [ ] Display (current page is a placeholder).
- [ ] Sound (no functional PipeWire/WirePlumber page found).
- [ ] Network (no functional NetworkManager page found).
- [ ] Bluetooth (no functional BlueZ page found).
- [ ] Keyboard & Mouse.
- [~] Power & Battery (basic power-profile selector only).
- [ ] Hardware.
- [ ] Gaming.
- [~] System (service listing/control exists; full system settings remain planned).
- [ ] About.
- [ ] Dock settings.
- [ ] Launcher settings.
- [ ] Desktop Widgets settings.
- [ ] Quick Settings configuration.
- [ ] Notification preferences.
- [ ] Theme Presets management.
- [ ] Desktop Layout management.
- [ ] Background Services management.

Existing settings pages should be extended instead of creating
duplicate applications.

---

# 11. Yujruu Core Services

Shared services and system management.

## 11.1 Core Daemon

- [ ] Python-based Core Daemon with documented interfaces and explicit permission boundaries.
- [ ] Evaluate Rust only for measured performance, safety, or concurrency bottlenecks.
- [ ] IPC communication.
- [ ] D-Bus integration.
- [ ] Configuration management.
- [ ] Event management.
- [ ] Permission handling.
- [ ] Hardware detection APIs.

## 11.2 Full Experience Switch

The system keeps one coherent desktop and switches feature behavior through explicit, reversible modes.

- [ ] Define a versioned mode configuration and capability model.
- [ ] Implement a normal daily-use state as the default.
- [ ] Implement Hybrid Gaming Mode as an overlay on the existing session.
- [ ] Apply only supported, measurable gaming optimizations (power profile, GameMode, optional compositor settings).
- [ ] Record each setting changed by a mode and its previous value.
- [ ] Restore only values owned by the mode when it exits; never overwrite unrelated user changes.
- [ ] Roll back partial transitions when an operation fails.
- [ ] Expose current mode, pending actions, and errors in Settings.
- [ ] Keep development tools and workspace presets optional and independent of system-mode switching.
- [ ] Keep lightweight behavior as individual user-controlled optimizations, not a separate environment.
- [ ] Never uninstall applications, stop protected services, or alter user data as a side effect of switching modes.

## 11.3 Service Manager

- [ ] Active services overview.
- [ ] Service resource usage.
- [ ] Service purpose and dependencies.
- [ ] Optional service controls.
- [ ] Start services only when needed.
- [ ] Restore Defaults.
- [ ] Protect critical system dependencies.
- [ ] Keep firewall active.

## 11.4 Diagnostics

- [ ] System diagnostics.
- [ ] Hardware checks.
- [ ] Service diagnostics.
- [ ] Boot diagnostics.
- [ ] Error reporting.
- [ ] Diagnostic reports.

## 11.5 Recovery Engine

- [ ] Btrfs snapshot integration.
- [ ] Snapper integration.
- [ ] System Restore Points.
- [ ] Restore point management.
- [ ] Recovery interface.
- [ ] Configuration backup.
- [ ] Settings Backup and Restore.
- [ ] Verify that restore points can actually be restored.
- [ ] Test configuration restoration and recovery failure handling.
- [ ] Preserve user data and clearly report recovery limitations.

---

# 12. Additional Applications

## Clipboard Manager

- [ ] Clipboard history.
- [ ] Search clipboard entries.
- [ ] Pin important entries.
- [ ] Clear clipboard history.
- [ ] Privacy controls.

## Screenshot Tool

- [ ] Screenshot capture.
- [ ] Region selection.
- [ ] Window capture.
- [ ] Screen capture.
- [ ] Save and copy options.
- [ ] Basic annotation.

## Yujruu Command Center

- [ ] Central system control interface.
- [ ] Full Experience Switch mode management.
- [ ] System status.
- [ ] Diagnostics access.
- [ ] Recovery access.
- [ ] Update management.
- [ ] Service management.
- [ ] Quick system actions.

---

# 13. Hybrid Gaming Mode

- [ ] Gaming Mode activation and status UI.
- [ ] Detect GameMode availability and current status.
- [ ] Optional power-profile integration with capability detection.
- [ ] Optional per-game profiles for supported launchers.
- [ ] MangoHud integration as an optional overlay.
- [ ] Gamescope integration where supported and requested.
- [ ] Controller and gaming-device status.
- [ ] Performance telemetry using the existing system monitor.
- [ ] Save previous values before applying any optimization.
- [ ] Restore owned settings when Gaming Mode exits or the session ends.
- [ ] Handle missing tools gracefully without breaking normal desktop use.

Gaming Mode is a reversible optimization layer over the current desktop session, not a separate OS profile. It must not force-stop services or change unrelated user settings.

---

# 14. Development Tooling

- [ ] Optional developer-tools selection.
- [ ] Programming-language toolchain discovery.
- [ ] Git integration.
- [ ] Optional container tooling.
- [ ] Development application presets.
- [ ] Development workspace configuration.

Development tooling is an optional application/toolset collection, not a separate system profile. Installing or removing toolchains must be explicit and must preserve project data.

---

# 15. Lightweight Optimizations

- [ ] Per-setting controls for animations, blur, and optional effects.
- [ ] Show the impact and current value before applying changes.
- [ ] Preserve essential and protected services.
- [ ] Avoid broad service-disabling presets.
- [ ] Restore only settings changed by the optimization.
- [ ] Keep every optimization optional and reversible.

---

# 16. Update Center

- [ ] Pacman integration.
- [ ] yay integration.
- [ ] Pacmangr integration.
- [ ] Update availability.
- [ ] Update details.
- [ ] Update history.
- [ ] Safe update workflow.
- [ ] Update notifications.
- [ ] Recovery integration.

---

# 17. ISO and Installer

## ISO

- [ ] Arch Linux base integration.
- [ ] GRUB bootloader.
- [ ] SDDM login manager.
- [ ] Hyprland desktop.
- [ ] Default configurations.
- [ ] Yujruu branding.
- [ ] Required system packages.
- [ ] Archiso build configuration.

## Installer

- [ ] Calamares integration.
- [ ] Installation configuration.
- [ ] User account creation.
- [ ] Disk partitioning.
- [ ] Btrfs filesystem support.
- [ ] Bootloader installation.
- [ ] Post-installation configuration.
- [ ] Initial system setup.

---

# 18. Distribution and Compatibility

- [ ] Standalone installable Yujruu components.
- [ ] Modular package structure.
- [ ] Arch Linux compatibility.
- [ ] Dependency management.
- [ ] Hardware compatibility checks.
- [ ] Safe opt-in system modifications.
- [ ] Documentation for component installation.
- [ ] Component update management.

The Yujruu desktop and management components should be
usable independently of the complete Yujruu OS ISO
where technically possible.

---

# 19. Testing and Quality Assurance

## Desktop Testing

- [ ] Dock functionality.
- [ ] Launcher functionality, including application icons in search results.
- [ ] Window management.
- [ ] Workspace Overview and Smart Window Layouts.
- [ ] Notification integration.
- [ ] Wallpaper transitions.
- [ ] Wallpaper preview confirmation and cancellation.
- [ ] Verify wallpaper cancellation restores the previous appearance state.
- [ ] Quick Settings.
- [ ] Desktop Widgets.
- [ ] Appearance consistency.

## System Testing

- [ ] Hardware compatibility.
- [ ] Boot reliability.
- [ ] Service dependencies.
- [ ] Update reliability.
- [ ] Recovery testing.
- [ ] Verify actual restore operations, not only backup creation.
- [ ] Mode-transition rollback after failed operations.
- [ ] Wallpaper preview state restoration.
- [ ] Shared System Monitor data source consistency.
- [ ] Core Daemon permission and failure handling.
- [ ] Btrfs snapshot testing.
- [ ] Performance testing.
- [ ] Memory usage testing.

## Release Testing

- [ ] Clean ISO installation.
- [ ] Existing Arch installation compatibility.
- [ ] Installer testing.
- [ ] Bootloader testing.
- [ ] Update testing.
- [ ] ISO integrity verification.
- [ ] Release documentation.

---

# 20. Development Phases

## Phase 1 — Core Desktop

- Stabilize Quickshell integration.
- Complete Dock.
- Complete App Launcher.
- Establish Desktop Shell architecture.
- Standardize appearance configuration.

## Phase 2 — Desktop Experience

- Dynamic Island.
- Quick Settings.
- Notification System.
- Session Drawer.
- Workspace Overview.
- Smart Window Layouts.
- Desktop Widgets.

## Phase 3 — Visual Ecosystem

- Wallpaper Center.
- Wallpaper Collections.
- Smooth Wallpaper Transitions.
- Chromatic Engine.
- Theme Presets.
- Desktop Layout Presets.

## Phase 4 — System Applications

- Settings improvements.
- Hardware Center.
- System Monitor shared data source.
- Desktop System Monitor.
- Yujruu Observatory.
- Yujruu Command Center.
- Clipboard Manager.
- Screenshot Tool.
- Update Center.

## Phase 5 — Intelligent Core

- Define IPC requirements and evaluate implementation options.
- Select and document one consistent IPC approach.
- Python Core Services and documented interfaces.
- Core Daemon.
- Rust evaluation only if justified by profiling.
- Configuration Manager and Event Management.
- Environment Engine with rollback behavior.
- Service Manager.
- Diagnostics.
- Recovery Engine and restore verification.
- Backup Management.

## Phase 6 — Hybrid Gaming and Development Tooling

- Hybrid Gaming Mode with reversible settings ownership.
- Optional developer toolsets and workspace presets.
- Per-setting lightweight optimizations.
- Performance integration.
- Developer tooling.

## Phase 7 — Distribution

- Archiso configuration.
- Calamares integration.
- GRUB and SDDM configuration.
- Installation testing.
- Hardware compatibility testing.

## Phase 8 — Release

- System stabilization.
- Performance optimization.
- Security review.
- Documentation.
- ISO testing.
- Yujruu OS 1.0.

---

# 21. Development Rules

1. Preserve working functionality when redesigning existing components.
2. Avoid duplicate applications and services.
3. Reuse shared Core functionality.
4. Keep optional features modular.
5. Avoid unnecessary background processes.
6. Prefer event-driven communication.
7. Keep system-critical services protected.
8. Make risky system changes opt-in and reversible.
9. Maintain a consistent visual identity.
10. Prioritize performance and reliability over unnecessary effects.
11. Test components independently before integration.
12. Keep the desktop Linux-native and avoid Windows-like design patterns.
13. Verify rollback and recovery behavior for reversible system changes.
14. Reuse one shared monitoring data source across all monitoring consumers.
15. Keep subsystem responsibilities separate from Core Daemon coordination.

---

# Project Goal

Yujruu OS aims to become a complete, modular Linux ecosystem
with its own desktop experience, system-management layer,
applications, and distribution infrastructure.

The goal is not simply to customize Arch Linux.

The goal is to build an operating system with its own identity,
architecture, and user experience.
