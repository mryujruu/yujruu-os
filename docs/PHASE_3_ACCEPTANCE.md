# Phase 3 — Settings and Notifications Acceptance Plan

**Implementation branch:** `work/settings-notifications-phase-3-2026-12-26`  
**Base:** `work/wallpaper-chromatic-phase-2-2026-12-25` at `2f65f4d`  
**Current gate:** source implementation and automated CI are complete for this branch. Python CI passed with 125 tests and 119 subtests; the repository QML parse workflow passed without duplicate declarations or syntax errors. Non-fatal QML lint warnings remain, and target Quickshell/Hyprland runtime verification is still required. Do not claim live desktop verification from static checks alone.

## Scope

Phase 3 follows the updated repository roadmap: Settings and Notifications. Wallpaper Center and Chromatic belong to Phase 2 and must not be duplicated here.

### Settings

- [x] Fix appearance configuration loading for partial/legacy JSON, including absent or invalid optional fields.
- [~] Runtime tests for full, partial, missing, malformed, and legacy appearance JSON remain deferred.
- [x] Complete the read-only Display page with capability-aware Hyprland monitor inventory and unavailable/error states. Display-mode changes remain out of scope until a preview/rollback design exists.
- [x] Make power-profile controls capability-aware, validate supported profiles, verify applied state, and show action failures.
- [x] Preserve the existing protected-service allowlist and surface service-control errors, including pkexec denial/cancellation output.
- [x] Make Connectivity controls report backend availability, per-device audio failures, Bluetooth/network limitations, and actionable command errors.
- [x] Add a Notifications settings page for global DND and history controls; per-app preferences are available in Notification Center.
- [x] Replace placeholder About content with runtime/session environment and detected integration capabilities.
- [x] Ensure the Settings surfaces consume shared semantic theme tokens.
- [~] Keyboard navigation, focus, and accessibility polish remain a runtime/Phase 4 verification gate.

### Notification service and center

- [x] Keep a bounded local notification history and persisted DND state, with legacy-store normalization and load/save error feedback.
- [x] Add per-application preferences: allow/disable, popup visibility, and history retention.
- [x] Respect DND and per-app preferences consistently; disabling DND suppresses popups while preserving history according to app preference.
- [x] Track and dismiss active notifications, including untracking entries dropped by the bounded popup queue.
- [x] Add visible desktop popup presentation with expiry-hint handling and manual dismissal.
- [x] Integrate a concise notification summary into Dynamic Island while retaining the existing MPRIS media controls.
- [x] Render notification content as plain text and do not advertise unsupported actions or markup.
- [x] Inspect session D-Bus notification ownership and report conflicts without stopping or replacing another notification daemon.
- [x] Preserve existing history when upgrading older notification-store files and normalize missing preferences/DND fields.

### Reliability and permissions

- [x] New Phase 3 integration commands use argument arrays, bounded timeouts, capability checks, and useful stderr feedback; the existing Settings command paths were reviewed for explicit result feedback.
- [x] Unsupported hardware/services are shown as unavailable with reasons rather than as active controls.
- [x] Privileged service actions remain allowlisted; protected services cannot be controlled from the UI.
- [x] No service, network, audio, Bluetooth, display, or power changes are made automatically at startup; startup probes are read-only.

## Deferred verification matrix

| Area | Required verification |
|---|---|
| Python integrations | Power-profile availability, get/set validation, missing executable, daemon failure, timeout, and command failure |
| Settings QML | Syntax/import validation; appearance load with full, partial, missing, malformed, and legacy fields |
| Display page | Zero, one, and multiple monitors; missing Hyprland; malformed monitor data; refresh and hotplug behavior |
| Power profiles | Missing utility/daemon, all supported profiles, failed apply, rapid repeated selection |
| Service Manager | Protected service rejection, optional service action, pkexec denial/cancel, systemctl failure, stale service list |
| Connectivity | Missing NetworkManager/PipeWire/BlueZ/Hyprland, device unavailable, action failure, refresh after success/failure |
| Notification history | Persistence across restart, cap at 100, transient notification, clear/remove/mark-read, old-store migration |
| Notification preferences | Per-app allow, popup, and history toggles; persistence; unknown/new app defaults |
| DND | DND suppresses popups but preserves history when allowed; toggling DND dismisses active popups |
| Popup presentation | Multiple notifications, queue cap, timeout, manual dismissal, plain-text rendering, screen placement |
| Dynamic Island | Notification summary appears and expires; media controls and MPRIS metadata continue working |
| DBus ownership | Quickshell NotificationServer starts when available; existing notification daemon conflict is reported and never forcibly replaced |
| Visual/accessibility | Keyboard navigation, focus visibility, contrast, reduced-motion behavior, long text, small screens, multi-monitor |
| Performance | Bounded history and popup queue; no permanent polling loop; no hidden popup timers after dismissal |

## Completion rules

Phase 3 is **implementation-complete** only when every implementation item is present in source and the source review has no known outstanding defect.

Phase 3 is **fully verified** only after the deferred verification matrix passes on the supported Quickshell/Hyprland target session, including notification DBus ownership and multi-monitor behavior.

Do not merge this branch to `main` without explicit approval.