
# Yujruu OS — Project Roadmap

> An intelligent, lightweight, modular Linux distribution for Gaming, Development, and Daily Use.

## 1. Project Vision

Yujruu OS is an Arch Linux-based operating system built around
a custom desktop experience and an intelligent system-management
layer.

### Core Principles

- Lightweight and performance-focused.
- Linux-native design and behavior.
- Modular architecture.
- Three primary environment profiles:
  - Daily
  - Development
  - Gaming
- Optional Lightweight Mode.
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

- Rust Core.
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

- [ ] Complete current Launcher implementation.
- [ ] Search-focused interface.
- [ ] Installed application search.
- [ ] System Actions search.
- [ ] Keyboard navigation.
- [ ] Application icon integration.
- [ ] Display each application's icon beside its name in Launcher search results.
- [ ] Fast application launching.
- [ ] Search result ranking.
- [ ] Circular Launcher as an optional presentation mode.
- [ ] Launcher customization settings.

The search-focused Launcher remains the default experience.
Circular Launcher is optional.

## 3.3 Dynamic Island

- [ ] Responsive centered top interface.
- [ ] Notification integration.
- [ ] Media information.
- [ ] Optional quick controls.
- [ ] Expandable interface.
- [ ] Auto-dismiss behavior.
- [ ] User-controlled visibility.
- [ ] Smooth animations.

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

- [ ] Full-screen wallpaper picker.
- [ ] Cinematic wallpaper preview.
- [ ] Horizontal carousel interface.
- [ ] Smooth navigation between wallpapers.
- [ ] Local wallpaper library.
- [ ] Online wallpaper sources.
- [ ] Wallpaper search.
- [ ] Wallpaper metadata.
- [ ] Wallpaper Collections.
- [ ] Collection management.
- [ ] xLonely source integration.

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

- [ ] Live preview.
- [ ] Enter or click to confirm.
- [ ] Escape to cancel.
- [ ] Restore previous wallpaper when canceled.
- [ ] Restore previous extracted colors when canceled.
- [ ] Restore the complete previous appearance state, including accent, palette, and appearance configuration.
- [ ] Ensure temporary previews are not persisted before confirmation.
- [ ] Test both successful confirmation and cancellation.

---

# 5. Chromatic Engine

Centralized appearance and color management.

## 5.1 Dynamic Colors

- [x] Shared appearance configuration.
- [x] Accent color configuration.
- [x] Transparency configuration.
- [x] Blur configuration.
- [ ] Automatic wallpaper color extraction.
- [ ] Automatic desktop accent generation.
- [ ] Manual palette editing.
- [ ] Consistent colors across applications.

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
desktop components. They must not duplicate Environment Profiles.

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

- [x] Appearance.
- [x] Display.
- [x] Sound.
- [x] Network.
- [x] Bluetooth.
- [x] Keyboard & Mouse.
- [x] Power & Battery.
- [x] Hardware.
- [x] Gaming.
- [x] System.
- [x] About.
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

- [ ] Rust-based core daemon.
- [ ] IPC communication.
- [ ] D-Bus integration.
- [ ] Configuration management.
- [ ] Event management.
- [ ] Permission handling.
- [ ] Hardware detection APIs.

## 11.2 Environment Engine

Three primary profiles:

- [ ] Daily Profile.
- [ ] Development Profile.
- [ ] Gaming Profile.
- [ ] Profile switching.
- [ ] Profile-specific services.
- [ ] Profile-specific application configuration.
- [ ] Restore previous profile settings.
- [ ] Treat profile transitions as reversible operations.
- [ ] Attempt to restore the previous configuration if a transition fails.
- [ ] Report transition and recovery errors clearly.
- [ ] Never silently remove installed applications or user data during profile switching.

Lightweight Mode remains a separate system optimization
option, not a fourth environment profile.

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
- [ ] Environment profile management.
- [ ] System status.
- [ ] Diagnostics access.
- [ ] Recovery access.
- [ ] Update management.
- [ ] Service management.
- [ ] Quick system actions.

---

# 13. Gaming Environment

- [ ] Gaming environment profile.
- [ ] Gaming performance configuration.
- [ ] GameMode integration.
- [ ] MangoHud integration.
- [ ] Gamescope integration where appropriate.
- [ ] Controller support.
- [ ] Gaming application management.
- [ ] Gaming performance monitoring.
- [ ] Reversible gaming optimizations.

Gaming optimizations should be safe, measurable, and reversible.

---

# 14. Development Environment

- [ ] Development environment profile.
- [ ] Developer tools selection.
- [ ] Programming language toolchains.
- [ ] Git integration.
- [ ] Container tooling where appropriate.
- [ ] Development application presets.
- [ ] Development workspace configuration.

Development tools should remain modular and optional.

---

# 15. Lightweight Mode

- [ ] Lightweight Mode.
- [ ] Reduce unnecessary visual effects.
- [ ] Reduce optional background services.
- [ ] Optimize desktop animations.
- [ ] Preserve essential system services.
- [ ] Restore normal configuration.
- [ ] User-controlled activation.

Lightweight Mode is independent of Daily, Development,
and Gaming profiles.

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
- [ ] Environment Profile rollback after failed transitions.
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
- Rust Core.
- Core Daemon.
- Configuration Manager and Event Management.
- Environment Engine with rollback behavior.
- Service Manager.
- Diagnostics.
- Recovery Engine and restore verification.
- Backup Management.

## Phase 6 — Gaming and Development

- Gaming Profile.
- Development Profile.
- Lightweight Mode.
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
