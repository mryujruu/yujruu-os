# Phase 3 — Settings and Notifications Acceptance Plan

**Implementation branch:** `work/settings-notifications-phase-3-2026-12-26`  
**Base:** `work/wallpaper-chromatic-phase-2-2026-12-25` at `2f65f4d`  
**Current gate:** source audit and implementation first. Do not claim runtime verification from source presence or unit tests alone.

## Scope

Phase 3 follows the updated repository roadmap: Settings and Notifications. Wallpaper Center and Chromatic belong to Phase 2 and must not be duplicated here.

### Settings

- [ ] Fix and test appearance configuration loading for partial/legacy JSON, including absent or invalid optional fields.
- [ ] Complete the Display page with capability-aware monitor inventory and useful unavailable/error states. Keep this phase read-only; no risky display-mode changes without a preview/rollback design.
- [ ] Make power-profile controls capability-aware, validate supported profiles, and show action failures instead of silently refreshing.
- [ ] Preserve protected-service restrictions and surface permission-denied/cancelled service actions clearly.
- [ ] Make Connectivity controls report backend availability, per-device limitations, and actionable failures.
- [ ] Add a Notifications settings page for global DND and history controls; per-app preferences must be available in Notification Center.
- [ ] Replace placeholder About content with truthful runtime/session and capability information.
- [ ] Ensure all Settings pages use shared semantic theme tokens and remain keyboard navigable.

### Notification service and center

- [ ] Keep a bounded local notification history and persisted DND state.
- [ ] Add per-application preferences: allow/disable, popup visibility, and history retention.
- [ ] Respect DND and per-app preferences consistently.
- [ ] Track and dismiss active notifications without leaking tracked notifications when the popup queue is capped.
- [ ] Add visible desktop popup presentation with timeout and manual dismissal.
- [ ] Integrate a concise notification summary into Dynamic Island without breaking MPRIS controls.
- [ ] Keep notification content plain text and do not advertise unsupported actions or markup.
- [ ] Surface notification service/ownership limitations without stopping or replacing another notification daemon automatically.
- [ ] Preserve existing history when upgrading older notification-store files.

### Reliability and permissions

- [ ] Every system command uses argument arrays, bounded timeouts, explicit capability checks, and useful stderr feedback.
- [ ] Unsupported hardware/services are shown as unavailable, not as failed controls that appear usable.
- [ ] Privileged service actions remain allowlisted and protected services cannot be controlled from the UI.
- [ ] No service, network, audio, Bluetooth, display, or power changes are made automatically at startup.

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