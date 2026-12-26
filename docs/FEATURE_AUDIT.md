# Yujruu OS — Feature Audit and Integration Plan

> **Historical baseline:** the feature-by-feature status labels below record an earlier repository audit and are not the current completion ledger. Several items described as partial or planned were implemented in later phases. For current source, CI, and runtime status, use [PHASE_STATUS.md](PHASE_STATUS.md) and the corresponding phase acceptance documents. Do not use the historical labels below as evidence that later implementation is missing.


**Audit basis:** repository source on `work/wallpaper-chromatic-phase-2-2026-12-25`, continued by `work/settings-notifications-phase-3-2026-12-26`. This audit includes the Wallpaper Center, wallpaper library/scheduler, Chromatic engine, custom theme presets, shared semantic-token integration, Settings, and Notifications. The Phase 2 Python suite was run in the isolated local worktree and reported **110 passed, 116 subtests passed**; QML/runtime verification remains separate. Exact test history is recorded in [Testing Checkpoint](TESTING_CHECKPOINT.md).

This document compares the dotfiles.lol-inspired proposals and previously selected Yujruu OS features with the implementation that actually exists. A roadmap checkbox is not proof of runtime completeness.

## Status vocabulary

- **Implemented:** source implementation exists; runtime validation may still be required.
- **Partial:** a useful foundation exists, but the complete user-facing feature or integration is missing.
- **Planned:** no implementation was found in the audited repository tree.
- **Verify:** source exists, but target-session or hardware testing is required before calling it complete.

## Phase 2 delivery status — Wallpaper Center and Chromatic

The Phase 2 implementation branch now contains:

- A transactional local wallpaper picker with preview, confirm, and rollback paths.
- Persistent collections, playlists, favorites, editable playlist order, missing-file maintenance, and rotation controls.
- Wallpaper transition type/duration preferences consumed by the awww adapter.
- Bounded recursive wallpaper discovery and a bounded thumbnail cache.
- Opt-in SFW Wallhaven search/import with source attribution metadata and non-overwriting destination selection.
- Chromatic follow-mode preference, with palette extraction skipped unless both Chromatic and follow mode are enabled.
- Manual semantic palette editor and confirmed restore-default appearance workflow.
- Built-in and custom theme preset lifecycle, including save, apply, rename, delete, import, and export.
- A shared semantic token service wired through the integrated QML desktop surfaces.

**Remaining Phase 2 gate:** the Python unit suite passed at the recorded local checkpoint. CLI coverage, QML syntax/import checks, Quickshell runtime behavior, preview rollback, scheduling/quiet-hours, online-source safety, accessibility/contrast review, and live theme propagation remain deferred. The Phase 3 branch adds additional Python tests for power-profile and notification-owner integrations; those new tests have not yet been executed.

## 1. Desktop shell, panels, and navigation

| Feature | Current repository evidence | Status | Decision |
|---|---|---|---|
| Quickshell/QML foundation | `shell/main.qml` is now the unified `ShellRoot` composition for the desktop surfaces. | Implemented source / Verify | Keep one shell process and validate lifecycle, focus, startup, and multi-monitor behavior on the target Quickshell build. |
| Dock | `shell/Dock.qml` restores the horizontal Dock with app grouping, window focus/previews, and power actions; per-screen instances consume `shell/services/WindowService.qml`. | Implemented source / Verify | Keep the existing implementation, share one window scanner, and validate target-session behavior; customization and polish remain. |
| Launcher | `apps/launcher/main.qml`, category data, custom collections, app scanner, and window monitor exist. | Partial | Preserve the existing launcher. Finish search-first behavior, ranking, keyboard navigation, icons, accessibility, and robust app launch. |
| Dynamic Island | `shell/components/DynamicIsland.qml` uses Quickshell MPRIS and is composed in the shared top bar in `shell/main.qml`. | Implemented source / Verify | Reuse it; add notification and temporary system-event sources, settings, and lifecycle handling. |
| Edge panels | `shell/components/EdgePanel.qml` provides a per-screen navigation panel connected to shared ShellRoot actions. | Implemented source / Verify | Keep it optional and validate focus, screen hotplug, and shared state. |
| Quick Settings panel | `shell/components/QuickSettingsPanel.qml` provides frequent controls through the shared desktop integration adapter. | Partial / Verify | Keep it focused on frequent actions; detailed configuration stays in Settings. Test backend availability and failure feedback. |
| Workspace overview | `shell/components/WorkspaceOverview.qml` groups workspace/window information and invokes Hyprland focus actions. | Partial / Verify | Reuse shared window data; validate thumbnails, keyboard navigation, focus, and multi-monitor behavior. |
| Smart window layouts | `shell/components/SmartLayoutPanel.qml` provides Dwindle/Master runtime presets with restore behavior. | Partial / Verify | Keep strict allowlisting and session-only changes; test unsupported layouts and restoration. |
| Desktop widgets | `shell/components/DesktopWidgets.qml` provides an initial optional widgets panel and clock. | Partial | Keep widgets optional and lightweight; expand settings only after lifecycle and resource behavior are tested. |
| Session drawer | Dock has a basic power menu; a complete session drawer was not found. | Partial | Centralize lock, logout, suspend, reboot, and shutdown with clear confirmation and error reporting. |

**Integration rule:** one coherent Quickshell desktop, not one giant QML file. Keep Launcher, Dock, Island, edge panels, Quick Settings, notifications, and widgets as separate components. Share design tokens, configuration, and documented IPC contracts. Do not start duplicate shell processes or duplicate window/system monitors.

## 2. Appearance, themes, and Chromatic

| Feature | Current repository evidence | Status | Decision |
|---|---|---|---|
| Shared appearance configuration | `core/appearance.py` and the XDG appearance configuration path exist. | Implemented foundation | Keep one authoritative configuration and preserve extension keys. Atomic/private writes and validation are included in the audit hardening branch. |
| Manual accent, light/dark, transparency, blur | Settings exposes these controls. | Partial | Preserve; add validation feedback, preview/apply/cancel where appropriate, and consistent application. |
| Wallpaper color extraction | `core/wallpaper/chromatic.py` extracts a palette; wallpaper preview/apply calls it. | Implemented foundation | Extend the existing Chromatic engine rather than adding another color engine. |
| Theme presets | `core/theme/tokens.py` defines Deep Dark, Midnight, Paper, and Chromatic token generation; `core/theme/presets.py` adds private custom preset storage and import/export. Settings exposes semantic color editing, save/apply/rename/delete/import/export, and a confirmed restore-default action. | Implemented source / Verify | Validate contrast, persistence, file-dialog behavior, and custom-theme lifecycle in the deferred test pass. |
| Palette roles | `core/theme/tokens.py` generates semantic surface, text, accent, border, and status tokens with contrast checks; `shell/services/ThemeService.qml` distributes the live token map. | Implemented source / Verify | ShellRoot passes tokens to Launcher, custom collections, Dock, Dynamic Island, Edge Panel, notifications, Quick Settings, Workspace Overview, widgets, Smart Layouts, Settings, and Wallpaper Center/library. Verify contrast and visual consistency at runtime. |
| System-wide theme application | The unified shell owns one ThemeService; all integrated QML surfaces receive the same semantic token map. The token service initializes from saved appearance on shell startup. `core/appearance.py` refreshes the private token file on appearance load/save. | Implemented source / Verify | Validate live file watching and token propagation across all surfaces. GTK and unrelated Linux applications remain outside this QML integration. |
| Wallpaper-driven theme | Wallpaper preview/apply updates Chromatic only when both Chromatic and the explicit Follow Wallpaper Colors preference are enabled; extraction is skipped otherwise. | Implemented source / Verify | Validate opt-in, opt-out, and rollback behavior in the deferred target-session test pass. |
| Independent visual identity | The hardening branch contains the corrected independent design statement. | Implemented in that branch | Preserve the independent Yujruu identity and avoid external-shell dependencies or visual references. |

**Important separation:** wallpaper selection and theme selection are separate user choices. Users may change a wallpaper without changing colors, or enable Chromatic follow mode. Preview cancellation must restore the exact prior appearance configuration.

## 3. Wallpaper Center

| Feature | Current repository evidence | Status | Decision |
|---|---|---|---|
| Full-screen cinematic browser | `apps/wallpaper/main.qml` implements a full-screen carousel UI. | Implemented foundation | Preserve the existing interaction design. |
| Local wallpaper discovery | `core/wallpaper/wallpaper.py` scans project wallpapers, Pictures/Wallpapers, Pictures, and Downloads. | Implemented foundation | Improve filtering, recursive library handling, metadata, and error visibility without breaking offline use. |
| Thumbnail cache | Backend creates cached thumbnails and a manifest. | Implemented foundation | Add cache invalidation/size limits and verify image loading performance. |
| Preview / confirm / cancel | QML calls backend preview, commit, and cancel operations. Backend stores rollback data. | Implemented foundation | Keep the transactional flow; strengthen integration tests for failures and interrupted sessions. |
| Restore wallpaper and appearance | Preview metadata stores prior wallpaper state and prior appearance configuration. | Partial / Verify | Test rollback after each failure point, missing files, process interruption, and restart. Do not mark fully verified based only on storage tests. |
| Chromatic integration | Preview/apply extracts colors. | Implemented foundation | Make follow mode configurable and ensure rollback restores all palette data. |
| Collections and playlists | `core/wallpaper/library.py` persists collections, ordered playlists, favorites, and scheduling state. The panel exposes create/rename/delete, add/remove, playlist item ordering/removal, favorites, missing-file scan/prune, and schedule controls. | Implemented source / Verify | Verify UI state refresh, empty/deleted scheduled playlist behavior, and end-to-end operation in Quickshell. Tags remain out of scope. |
| Scheduling | `core/wallpaper/scheduler.py` performs timer-driven rotation; the library supports interval, playlist selection, pause/resume, editable quiet hours, and safe disable behavior. | Implemented source / Verify | Per-monitor scheduling remains out of scope. Validate local-time and overnight quiet-hour boundaries plus scheduler behavior in the target session. |
| Online sources | `core/wallpaper/library.py` provides opt-in SFW-only Wallhaven search, exact image-host validation, bounded downloads, attribution links, and private source sidecar metadata on import. | Implemented source / Verify | Validate live network behavior and review provider terms/licensing before release; the UI exposes the source attribution link. |
| xLonely source | Listed in design/roadmap but not verified in backend. | Verify / Planned | Treat as a planned provider until its API, license, and current availability are checked. |
| Live/video wallpapers | No video playback engine found. GIF file acceptance is not proof of live wallpaper support. | Planned | Defer until static workflow is reliable; optional, capability-detected, and disabled by default. |
| Per-monitor wallpapers | No complete per-output workflow found. | Planned | Add only after testing output discovery and rollback with Hyprland. |

## 4. Settings and system integration

| Feature | Current repository evidence | Status | Decision |
|---|---|---|---|
| Settings application | `apps/settings/main.qml` exists. | Partial | Keep as the single settings app and add real pages incrementally. |
| Appearance page | Accent, light/dark, transparency, blur, and Chromatic state are present. | Partial | Integrate presets and semantic tokens. |
| Display page | UI currently says display settings are coming soon. | Placeholder | Do not count as implemented. Build real Hyprland monitor discovery and safe apply/rollback. |
| Power profiles | Settings calls `powerprofilesctl` and exposes Balanced, Performance, and Power Saver. | Partial | Capability-detect the provider, report failures, and avoid assuming the daemon exists. |
| Background services | Service listing and guarded service-control code exist. | Partial | Keep allowlists/protected services, explain dependencies, and avoid broad stop/disable presets. |
| Network / Wi-Fi | `core/integrations/desktop.py` reads NetworkManager state and exposes a guarded Wi-Fi radio toggle used by Connectivity/Quick Settings. | Partial / Verify | Basic status and Wi-Fi enable/disable exist; saved-network management, connect/disconnect flows, permissions, and device errors remain. |
| Bluetooth | `core/integrations/desktop.py` reads BlueZ power/device state and exposes a Bluetooth power toggle. | Partial / Verify | Basic status and power control exist; discovery, pairing, connection management, and hardware testing remain. |
| Audio | `core/integrations/desktop.py` reads default PipeWire sink/source volume and mute state and exposes volume/mute actions. | Partial / Verify | Default-device volume and mute exist; device routing, microphone selection, and real hardware validation remain. |
| Brightness / Night Light | No complete hardware-aware UI found. | Planned | Add only when supported by the display and available services. |
| Updates | `core/system/reliability.py` has a read-only `checkupdates` availability probe. | Partial | No package installation/update transaction, lock workflow, history, or Update Center UI is implemented. |
| Recovery | `core/system/reliability.py` reports Snapper availability and read-only root snapshot status. | Partial | Snapshot creation, restore UI/engine, rollback verification, and recovery tests are not implemented. |
| Hardware Center | No complete hardware inventory UI was found; diagnostics probes exist in `core/system/reliability.py`. | Planned / Partial foundation | Build on-demand hardware inventory and diagnostics presentation without claiming a complete Hardware Center. |

Quick Settings must not become a second Settings app. It exposes frequent toggles; detailed configuration remains in the existing Settings application.

Service controls must use a strict allowlist and protect critical system services. Firmware update tools are not ordinary toggleable background services.

## 5. Notifications and media

- **Media:** MPRIS support already exists in Dynamic Island. Keep it and improve player selection, capability-aware controls, metadata fallback, and accessibility.
- **Notifications:** `shell/services/NotificationService.qml` and `shell/components/NotificationCenter.qml` provide a NotificationServer adapter, bounded persistent history, unread state, and Do Not Disturb. Popup presentation, app preferences, action support, and coexistence with another notification daemon still require validation.
- **Diagnostics:** `core/system/reliability.py` provides read-only update/recovery probes and diagnostic output with secret and home-path redaction; export UI and broader probe coverage remain.
- **Dynamic Island:** use it for concise, temporary notification and media summaries; the full history belongs in Notification Center.
- **Audio visualizer:** optional widget only. Do not run a permanent audio-analysis loop when hidden or disabled.
- **Clipboard and screenshot tools:** retain as previously planned Yujruu applications. Screenshot workflow should support region/window/screen capture, save path, clipboard copy, and optional annotation; clipboard history needs privacy controls and clear/pin/search.

## 6. Performance, reliability, and security

Add measurable acceptance criteria before optimizing:

- Startup time and shell restart behavior.
- Idle and active RAM, CPU, and GPU use.
- Hidden-panel timer/animation suspension.
- Image cache bounds and thumbnail decode behavior.
- Multi-monitor and fractional-scale behavior.
- No duplicated system monitors or window scanners.
- No busy polling when event-driven updates are available.
- Clear logs, bounded subprocess timeouts, and recoverable errors.
- Least-privilege system actions, explicit authorization, protected-service allowlists, and no shell-string interpolation for commands.
- Transactional settings changes with rollback and preservation of unrelated user changes.
- Backups and verified restore procedures for system-level operations.

The reported 377 MB idle figure from another setup is contextual only, not a Yujruu target or guarantee. Establish Yujruu's own baseline on target hardware.

## 7. Previously selected Yujruu OS direction — preserve

- Independent Arch-based distribution and independent visual identity.
- Hyprland + Wayland, Quickshell + Qt 6/QML.
- Python core for the current implementation; evaluate Rust only for a measured need.
- systemd, Btrfs, Linux Zen kernel, GRUB, SDDM, Calamares as the selected platform direction.
- One integrated desktop experience: **Full Experience Switch**.
- **Hybrid Gaming Mode** is a reversible overlay, not a separate desktop/session.
- Development toolchains are optional feature bundles, not an OS profile.
- Lightweight optimizations are individual, reversible settings.
- No always-on AI assistant in the current scope.
- Music-player integrations are optional shell features, not a core OS dependency.
- Keep local desktop development/testing reversible; ISO and installer work come later.
- Preserve existing work; no merge to `main`, no destructive cleanup, and no local/system configuration changes as part of this GitHub-only work.

## 8. Additional proposals worth adding

1. **Capability Registry:** every optional control reports whether its backend, hardware, and permission are available. Hide or disable unsupported controls with an explanation.
2. **Settings Transactions:** preview, apply, verify, confirm, and rollback for display, appearance, wallpaper, and mode changes.
3. **Action Broker:** one permission-aware layer for privileged actions; QML must not directly run arbitrary privileged commands.
4. **Shared Event Model:** common typed events for media, notifications, power, network, workspace, and wallpaper state.
5. **Multi-monitor policy:** per-output scale, wallpaper, workspace, and panel placement with hotplug handling.
6. **Accessibility:** keyboard-only operation, focus visibility, reduced motion, contrast-safe themes, screen-reader labels, and scalable UI.
7. **First-run setup:** detect capabilities, explain optional components, and let users choose safe defaults without silently changing their system.
8. **Privacy controls:** notification retention, clipboard exclusions, local-only wallpaper library, and explicit consent for online sources.
9. **Diagnostics bundle:** collect relevant logs and capability state with secrets and personal paths redacted before export.
10. **Update/recovery coordination:** create a verified restore point before risky system updates when supported, and never promise rollback until restore has been tested.
11. **Component packaging:** define versioned boundaries for shell, core, settings, and apps while keeping the initial repository manageable; split repositories only when independent release cadence justifies it.
12. **Visual regression and runtime smoke tests:** validate QML imports, launch each Quickshell surface, exercise IPC, and capture reference screenshots in a supported test session.

## 9. Recommended delivery order

1. Review the stacked branch diffs and CI; keep all work off `main` until explicitly approved.
2. Stabilize the Launcher, Dock, unified shell, Wallpaper Center, Chromatic, Settings, service controller, and shared system integrations with target-session tests.
3. Complete semantic-token adoption, capability reporting, IPC contracts, and accessibility checks.
4. Finish Dynamic Island, edge panels, Quick Settings, Session Drawer, workspace overview, and widgets.
5. Complete Settings adapters for display, audio routing, network connection management, Bluetooth discovery/pairing, and power.
6. Finish wallpaper collections/scheduling, online-source attribution/licensing review, and rollback tests.
7. Add optional live wallpapers, audio visualization, and per-monitor enhancements only after performance testing.
8. Implement Hybrid Gaming Mode and optional development toolsets with state ownership and rollback.
9. Implement safe updates, tested Btrfs/Snapper recovery, diagnostics export, packaging, Calamares, ISO, and release verification.

Do not treat a roadmap entry as complete until source tests, QML/runtime validation, and the relevant target-system test have passed.
