> **Phase status note (2026-12-26):** This roadmap contains long-range wishlist items and historical checkboxes. For current implementation and verification state, use [PHASE_STATUS.md](PHASE_STATUS.md) and the individual phase acceptance documents. An unchecked wishlist item does not automatically mean a numbered phase is incomplete, and source/CI status does not imply runtime verification.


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
- [x] Horizontal bottom Dock layout (reusable per-screen component restored; runtime validation pending).
- [ ] Smooth icon hover animations.
- [ ] Improve window preview animations.
- [ ] Improve multi-window interactions.
- [ ] Dock customization settings.
- [ ] Configurable icon size and spacing.

## 3.2 App Launcher

- [x] New reusable Yujruu Launcher component with a complete visual redesign.
- [x] Installed application discovery through the existing scanner.
- [x] Planet/category navigation and live application counts.
- [x] Search across application names, descriptions, IDs, and keywords.
- [x] Keyboard selection and launch shortcuts.
- [x] Right-click app organizer with category reassignment.
- [x] Existing custom collection panel retained and integrated.
- [~] Runtime behavior, icon resolution, keyboard focus, and Quickshell compatibility still require on-device validation.
- [ ] Search ranking and command/settings destination search.
- [ ] Accessibility, customization settings, and automated QML component checks.

The new search-first Yujruu design is the default.

## 3.2.1 Unified Shell Integration\n\n- [x] Compose the desktop surfaces through one ShellRoot entry point.\n- [x] Share one Hyprland window-scanning service across per-screen Dock instances.\n- [~] QML loading, focus, and multi-monitor behavior still require target-session validation.\n\n## 3.3 Dynamic Island

- [x] Expandable QML component with MPRIS discovery, metadata, playback controls, and animations.
- [x] Added to the unified top-level ShellRoot and shared top bar.
- [~] Runtime integration and focus behavior still require on-device testing.
- [ ] Notification and temporary system-event integration.
- [ ] Optional quick controls, auto-dismiss, shared tokens, and accessibility.

## 3.4 Quick Settings Panel

- [x] Unified quick-settings panel and shell navigation actions.
- [x] Wi-Fi radio control through NetworkManager.
- [x] Bluetooth power control through BlueZ.
- [x] PipeWire default output volume control.
- [x] Do Not Disturb toggle through the shared notification service.
- [x] Entry points for Launcher, Wallpaper Center, Settings, Workspace Overview, Widgets, and Smart Layouts.
- [~] Device availability and error handling are surfaced; runtime testing is required.
- [ ] Audio device selection, microphone controls, brightness, Night Light, airplane mode, and power-profile control.
- [ ] Panel customization and per-screen behavior.

## 3.5 Desktop Widgets

### Desktop Clock

- [x] Optional clock/date widget in the Widgets panel.
- [~] Current 24-hour display; format, positioning, typography, and visibility preferences remain planned.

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

- [x] Initial overview grouped by monitor.
- [x] Workspace cards with window titles.
- [x] Workspace activation and window focus through Hyprland.
- [~] Multi-monitor data is represented; layout and focus behavior need runtime validation.
- [ ] Keyboard navigation, thumbnails, animations, and customization.

### Smart Window Layouts

- [x] Runtime-only Dwindle and Master presets through a strict Hyprland allowlist.
- [x] Previous layout retained for an explicit restore action.
- [~] Runtime behavior and unsupported-layout handling still require testing.
- [ ] Additional presets, keyboard navigation, and context-aware suggestions.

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

- [x] Full-screen picker, cinematic preview, carousel, local discovery, and thumbnail cache.
- [x] New Collections / Playlists / Schedule / Online Sources library panel.
- [x] Wallhaven search adapter restricted to SFW results and verified image hosts.
- [x] Imported image size/type limits and source attribution metadata.
- [~] Online import and image preview require runtime/network testing.
- [ ] Additional providers only after API, licensing, attribution, and safe-content review.

## 4.2 Wallpaper Collections

- [x] Create and delete collections.
- [x] Add and remove wallpapers through the library backend.
- [x] Persist collections in a private, atomic JSON store.
- [x] Create ordered playlists and update playlist contents.
- [x] Configure automatic rotation intervals and playlist selection.
- [x] Timer-driven scheduler worker integrated into the unified shell.
- [x] Rename collections and playlists; reorder and remove playlist items.
- [x] Favorites, missing-file scan/prune, and safe cleanup of invalid scheduled playlists.
- [x] Editable quiet hours, pause/resume, and schedule disable controls.
- [~] End-to-end scheduling and file-recovery behavior still require the deferred test pass.

## 4.3 Wallpaper Engine

- [x] Static wallpaper discovery, preview, application, and persistence.
- [ ] Live wallpapers.
- [ ] Live wallpaper previews.
- [x] Opt-in Wallhaven source management with SFW-only search and verified image hosts.
- [x] Wallpaper application and persistence through the existing backend.
- [x] Configurable wallpaper transition type and duration.

## 4.4 Smooth Wallpaper Transitions

- [x] awww integration with configurable transition type and duration.
- [x] Supported transition presets exposed in Wallpaper Library.
- [x] Chromatic updates respect the explicit follow-wallpaper preference.
- [~] Transition smoothness, visual timing, and reload behavior require target-session validation.

The existing awww-based transition implementation should be
improved rather than replaced without a technical reason.

## 4.5 Wallpaper Selection Behavior

- [x] Live preview through the existing wallpaper backend.
- [x] Enter or click to confirm.
- [x] Escape to cancel.
- [x] Backend records previous wallpaper and appearance before preview changes.
- [x] Cancel path restores wallpaper, appearance configuration, and wallpaper state when successful.
- [x] Temporary preview metadata remains separate from committed state.
- [~] QML now tracks an active preview and routes close/Escape through rollback when needed.
- [ ] Integration tests for success, cancel, missing prior wallpaper, interrupted preview, and rollback failures.
- [ ] Verify rollback-failure UI remains open and retryable on the target Quickshell build.

# 5. Chromatic Engine

Centralized appearance and color management.

## 5.1 Dynamic Colors

- [x] Shared appearance configuration and existing wallpaper palette extraction.
- [x] Wallpaper preview/apply calls the existing Chromatic extractor.
- [x] Semantic token engine for backgrounds, surfaces, text, accents, borders, focus, and status roles.
- [x] Contrast-aware foreground selection and validation.
- [x] Deep Dark, Midnight, Paper, and Chromatic preset definitions.
- [x] Appearance persistence refreshes the shared semantic token file.
- [x] Explicit Follow Wallpaper Colors preference; extraction is skipped unless enabled.
- [x] Manual semantic palette editor for canvas, sidebar, surfaces, text roles, and accent.
- [~] Per-component contrast and live token propagation require the deferred visual/runtime review.

## 5.2 Theme Presets

- [x] Built-in Deep Dark, Midnight, Paper, and Chromatic presets.
- [x] Preset selection persisted through the existing appearance configuration.
- [x] Wallpaper Chromatic accent can take priority when Chromatic is enabled.
- [x] Preview and shared token generation.
- [x] Custom theme save, apply, rename, delete, import, and export.
- [x] Restore-default appearance workflow with confirmation; custom saved themes are preserved.
- [~] Runtime file-dialog and visual verification remain.

## 5.3 Appearance Integration

- [x] Shell and top-bar theme integration.
- [x] Settings and custom theme library integration.
- [x] Launcher and custom collections integration.
- [x] Dock and Dynamic Island integration.
- [x] Edge Panel, Notification Center, Quick Settings, Workspace Overview, widgets, and Smart Layouts integration.
- [x] Wallpaper Center and Wallpaper Library integration.
- [~] Consistent blur/transparency and live runtime visual review remain.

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

- [x] Quickshell NotificationServer service with plain-text notification handling.
- [x] Persistent history store capped at 100 entries.
- [x] Notification Center with unread count, mark-all-read, individual removal, and clear history.
- [x] Do Not Disturb state persisted with notification settings.
- [~] NotificationServer ownership, coexistence with an existing notification daemon, and replacement behavior need target-version runtime testing.
- [ ] Popup presentation, categories, per-app preferences, and Dynamic Island notification integration.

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

- [~] Appearance: accent, light/dark, transparency, blur, and theme preset selector; complete token propagation remains.
- [ ] Display: monitor inventory is available through Hyprland; configuration/preview/rollback UI remains.
- [~] Connectivity page reads NetworkManager, PipeWire, BlueZ, and Hyprland state and provides Wi-Fi, volume/mute, and Bluetooth power controls; runtime testing required.
- [ ] Audio device selection, microphone controls, network connection editing, Bluetooth pairing, and display configuration remain.
- [ ] Keyboard & Mouse, Hardware, Gaming, and remaining settings pages.
- [~] System service listing/control remains available; full system settings are planned.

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

- [x] Read-only probes for kernel, failed systemd units, network, audio, and Bluetooth.
- [x] Diagnostic output redacts common secret fields and home-directory paths.
- [~] Hardware, boot, and export/report workflows remain; diagnostic commands need target-system validation.

## 11.5 Recovery Engine

- [~] Read-only Snapper root snapshot status probe with unavailable/not-configured states.
- [ ] Btrfs snapshot creation, restore-point management, rollback UI, and permission broker.
- [ ] Configuration backup and Settings Backup/Restore.
- [ ] Verify actual restore operations, rollback failure handling, and user-data preservation.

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

- [~] Read-only update availability check through checkupdates, including explicit no-update/error states.
- [ ] Package detail review, update history, and notifications.
- [ ] Privileged update workflow with explicit confirmation and a pre-update recovery point.
- [ ] yay and Pacmangr integration only after the pacman workflow is safe and tested.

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

- [~] Python unit coverage added for wallpaper library/scheduler, desktop adapters, reliability probes, and theme tokens.
- [ ] Quickshell/QML runtime smoke test for the new Launcher, unified ShellRoot, Dock, Dynamic Island, edge panel, and overlays.
- [ ] Launcher keyboard focus, category reassignment, and icon resolution.
- [ ] Workspace overview and per-monitor window focus.
- [ ] Notification daemon ownership, persistence, and DND.
- [ ] Wallpaper preview/cancel/rollback and scheduled rotation end-to-end tests.
- [ ] Quick Settings actions against real NetworkManager, PipeWire, and BlueZ sessions.
- [ ] Chromatic token propagation across every app and component.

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

## Phase 1 — Desktop Stabilization

- Stabilize Quickshell integration and shell lifecycle.
- Complete Dock and App Launcher foundations.
- Establish the unified Desktop Shell architecture.
- Standardize appearance configuration and core panel ownership.
- Finish source-level integration review before the deferred runtime test pass.

## Phase 2 — Wallpaper Center and Chromatic

- Complete the local wallpaper browser and transactional preview/apply/rollback.
- Complete collections, playlists, favorites, maintenance, and scheduling.
- Complete transition configuration and safe online source handling.
- Complete Chromatic follow mode and built-in/custom theme presets.
- Integrate semantic tokens across the unified QML desktop.
- Leave the full Python/QML/Quickshell runtime test pass as the final gate.

Implementation checklist and deferred verification matrix: [Phase 2 Acceptance](PHASE_2_ACCEPTANCE.md).

## Phase 3 — Settings and Notifications

- [x] Repair Settings appearance loading for partial and legacy configuration objects.
- [x] Add capability-aware power-profile discovery, validation, apply verification, and error feedback.
- [x] Replace the Display placeholder with a read-only Hyprland monitor inventory and unavailable states.
- [x] Add session and integration capability details to About.
- [x] Add a Notifications Settings page for DND, local history controls, and notification service status.
- [x] Add per-application allow, popup, and history preferences to Notification Center.
- [x] Add bounded desktop notification popups with expiry and manual dismissal.
- [x] Forward concise notification summaries into Dynamic Island while preserving MPRIS controls.
- [x] Detect notification D-Bus ownership and report conflicts without stopping or replacing another service.
- [x] Surface integration command errors and notification-history persistence failures.
- [~] Quickshell/Hyprland runtime, D-Bus coexistence, multi-monitor, keyboard/accessibility, and visual validation remain required.

Implementation checklist and deferred verification matrix: [Phase 3 Acceptance](PHASE_3_ACCEPTANCE.md).

## Phase 4 — Advanced Desktop Experience

- [x] Complete the supported Dynamic Island and Quick Settings source features, including capability-aware microphone and brightness controls.
- [x] Add the Session Drawer with allowlisted, current-session-scoped actions and confirmations.
- [x] Complete Workspace Overview and allowlisted/reversible Smart Layout controls with keyboard shortcuts.
- [x] Add optional Desktop Widgets with persisted visibility and shared clock/MPRIS sources.
- [x] Add versioned built-in and custom Desktop Layout Presets with atomic persistence.
- [x] Add persistent reduced-motion preference and focused-display placement for single-instance panels.
- [~] Live Quickshell/Hyprland runtime, multi-monitor hotplug, accessibility, and performance verification remain pending.

Implementation checklist and deferred verification matrix: [Phase 4 Acceptance](PHASE_4_ACCEPTANCE.md).

## Phase 5 — System Reliability and Recovery

- [x] Read-only diagnostics for kernel, failed units, network, audio, and Bluetooth.
- [x] Redact common secret fields and home-directory paths.
- [x] Export sanitized diagnostics atomically with private permissions.
- [x] Create user-home configuration archives with hashes, limits, and symlink exclusion.
- [~] Validate restore archives and stage extracted files without overwriting live configuration; reviewed apply/rollback workflow remains.
- [x] Add read-only Btrfs detection and guarded root-only Snapper snapshot listing/creation with paired pre/post IDs.
- [x] Add explicit-confirmation, root-only interactive update coordination with pre-snapshot, post-snapshot, and atomic transaction journal.
- [x] Add explicit-confirmation configuration restore with pre-restore backup, safe home-scoped paths, symlink rejection, and per-file rollback on failure.
- [x] Add root-only Snapper rollback requests gated by Btrfs verification, snapshot inventory, and an exact typed confirmation; no automatic reboot.
- [~] Desktop authorization integration and actual snapshot rollback/interrupted-transaction recovery remain pending disposable-VM validation.

See [Phase 5 Acceptance](PHASE_5_ACCEPTANCE.md) for the exact implementation and runtime gates.

## Phase 6 — Core Architecture and Experience Modes

- [x] Select and document one IPC transport: user-session D-Bus; no competing long-lived IPC transport.
- [x] Define versioned bus/interface/event contracts with bounded, allowlisted payloads.
- [x] Add a shared in-process event dispatcher using the public event contracts.
- [x] Implement a minimal user-session Core Daemon for capabilities and experience-mode requests.
- [x] Add a systemd user service unit and Python package entry points.
- [x] Implement versioned, private, atomic mode state with Daily as the default.
- [x] Implement reversible Hybrid Gaming Mode power-profile ownership and external-change protection.
- [x] Implement the separate Full Experience Switch in persistent state, D-Bus, CLI, and Settings.
- [x] Integrate a one-shot D-Bus client and Experience Modes Settings panel at source level.
- [~] D-Bus lifecycle, Settings UI behavior, and target-session integration testing remain.
- [~] GameMode/compositor optimizations remain capability-gated; no unsupported tuning is applied.
- [x] Keep Rust deferred until profiling proves a concrete need.

See [Phase 6 Acceptance](PHASE_6_ACCEPTANCE.md) and [IPC ADR 0001](decisions/0001-core-ipc.md).

## Phase 7 — Applications, Performance, and Security

- [x] Add read-only Hardware Center inventory with capability-aware CPU, graphics, storage, and firmware probes.
- [x] Add Observatory using the shared System Monitor source, diagnostics, baseline comparison, and read-only XDG permission audit.
- [x] Add searchable Command Center with a fixed allowlist of supported actions; arbitrary shell input is never executed.
- [x] Add explicit, local-only Clipboard Manager with no background polling.
- [x] Add Wayland Screenshot Tool for fullscreen/region capture and optional clipboard copy.
- [x] Add user-triggered performance baseline capture and comparison using shared metrics.
- [x] Add optional developer toolset detection and non-overwriting workspace presets.
- [~] Deeper security review, performance benchmarking, installed application integration, and target-session/hardware verification remain.

## Phase 8 — Distribution and ISO

- [x] Add initial x86_64 UEFI/GRUB Archiso profile and reviewed package manifests.
- [x] Add live SDDM/Hyprland session, package layout installer, Python CLI wrappers, and Arch PKGBUILD template.
- [x] Add Calamares manual GPT partitioning, Btrfs preference, target package operations, GRUB, SDDM, and systemd service configuration.
- [x] Add an ISO build script that requires the matching Yujruu package artifact and retains build work directories for inspection.
- [~] Build the ISO, boot it in a clean UEFI VM, complete a disposable-disk installation, verify first boot/upgrade/rollback, and test representative hardware before release.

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
