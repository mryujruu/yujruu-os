# Phase 4 — Advanced Desktop Experience Acceptance Plan

**Implementation branch:** `work/advanced-desktop-experience-phase-4-2026-12-26`  
**Base:** Phase 3 source/CI-complete checkpoint; target-session verification for Phases 1–3 remains separate and open.  
**Gate:** source audit and implementation first. Do not claim runtime verification from static checks alone.

## Goals

Complete the existing Linux-native desktop surfaces without introducing duplicate services, parallel monitoring engines, unnecessary resident processes, or dependencies on Caelestia.

Phase 4 scope follows the current branch roadmap:

- Dynamic Island completion.
- Quick Settings completion.
- Session Drawer.
- Workspace Overview and Smart Window Layouts.
- Optional Desktop Widgets.
- Desktop Layout Presets.
- Keyboard accessibility, focus visibility, reduced motion, and multi-monitor polish.

## Implementation checklist

### Dynamic Island
- [ ] Preserve existing MPRIS discovery, metadata, and playback controls.
- [x] Present notification summaries without breaking media controls.
- [x] Add a Dynamic Island shortcut to the existing shared Quick Settings panel.
- [x] Define notification auto-dismiss and a single bounded auto-collapse timer; timer stops when the Island collapses.
- [ ] Consume shared semantic theme tokens.
- [ ] Support keyboard focus and screen-aware placement.

### Quick Settings
- [ ] Audit existing NetworkManager, BlueZ, PipeWire, and DND actions before extending them.
- [ ] Add audio-device selection and microphone controls only through supported PipeWire APIs.
- [ ] Add brightness/Night Light only when a supported backend is detected; otherwise show an actionable unavailable state.
- [x] Add power-profile control by reusing the Phase 3 adapter, not a second implementation.
- [x] Keep every action explicit, capability-aware, and error-reporting for existing Wi-Fi, Bluetooth, audio, DND, and power-profile actions.
- [ ] Verify refresh after both success and failure.

### Session Drawer
- [x] Add a dedicated session surface with lock, logout, suspend, reboot, and shutdown actions only when the corresponding system command is available.
- [x] Require confirmation for logout, suspend, reboot, and shutdown; lock is an immediate explicit action.
- [x] Use argument arrays, bounded timeouts, and clear errors in the session action adapter.
- [x] QML calls a fixed Python allowlist; no shell command strings or direct privileged command execution.
- [x] Session actions are isolated from power-profile and layout adapters.

### Workspace Overview and Smart Layouts
- [ ] Reuse the shared WindowService and Hyprland IPC integration.
- [ ] Preserve per-monitor workspace ownership and focus behavior.
- [ ] Add keyboard navigation and explicit focus indicators.
- [ ] Validate unsupported layouts and unavailable Hyprland states.
- [ ] Keep layout changes allowlisted and reversible.

### Desktop Widgets
- [ ] Keep widgets optional and user-controlled.
- [ ] Reuse shared clock, notification, and system-monitor sources.
- [ ] Avoid independent high-frequency polling.
- [ ] Persist visibility and placement safely.
- [ ] Provide empty/unavailable states without blocking the shell.

### Desktop Layout Presets
- [ ] Define a versioned layout schema.
- [ ] Provide Default, Minimal, Productivity, and Gaming layouts.
- [ ] Preview before applying.
- [ ] Save and restore custom layouts.
- [ ] Roll back partial application failures.
- [ ] Preserve unrelated user settings and component state.

### Quick Settings implementation notes\n\n- Power-profile choices reuse `core/integrations/desktop.py` and its Phase 3 capability snapshot/set/verify path.\n- Controls disable when the backend is unavailable or the selected profile is already active; the unavailable reason is displayed.\n- Existing network, Bluetooth, audio, and DND controls remain on their existing adapters.\n\n### Dynamic Island implementation notes\n\n- The Island now emits a Quick Settings request from its expanded media controls.\n- Expanded state auto-collapses after 12 seconds; the timer is stopped when the Island collapses.\n- Notification summaries retain their existing bounded 4.8-second display timer.\n\n### Session Drawer implementation notes\n\n- Backend: `core/integrations/session_actions.py`; only fixed `loginctl`/`systemctl` actions are accepted.\n- UI: `shell/components/SessionDrawer.qml`, connected to the Shell top bar.\n- Automated tests: `tests/test_session_actions.py`; execution result is pending CI.\n- Runtime execution is intentionally not performed during source-only implementation.\n\n### Shared quality requirements
- [ ] Shared semantic theme tokens across all new/updated surfaces.
- [ ] Keyboard navigation, visible focus, sensible tab order, and accessible labels.
- [ ] Reduced-motion preference respected by all transitions.
- [ ] Multi-monitor placement and per-screen behavior.
- [ ] No unnecessary polling or leaked timers/processes.
- [ ] No automatic destructive or privileged system changes.

## Automated CI checkpoint\n\nAt commit `c936fe71839295740627cbe8b95c25fb351555b1`:\n\n- **Python Tests** run `51916682529`: passed; **134 passed, 128 subtests passed**.\n- **Python quality checks** run `51916682562`: passed. Python compilation, Bash syntax, unit tests, and the all-QML parse job completed successfully.\n- These are automated/static checks only. The Session Drawer has not been exercised against a live logind session, and the updated Shell has not been runtime-tested under Quickshell/Hyprland.\n\n## Deferred verification matrix

| Area | Required verification |
|---|---|
| QML/static | Syntax, imports, duplicate IDs/properties, bindings, signal handlers |
| Dynamic Island | MPRIS continues while notifications appear/disappear; auto-collapse; timer cleanup |
| Quick Settings | Capability absent/present, action success/failure, refresh, rapid repeated actions |
| Session Drawer | Every action availability state, cancellation, command failure, confirmation, lock path |
| Workspace Overview | Zero/one/multiple monitors, workspace changes, window close/focus, stale IPC |
| Smart Layouts | Allowed layouts, unsupported layout, apply/restore, failure recovery |
| Widgets | Enable/disable, persistence, missing data source, refresh cost |
| Layout Presets | Preview/cancel/apply, custom save/load, malformed config, partial rollback |
| Accessibility | Keyboard-only navigation, focus order, contrast, reduced motion, screen-reader labels where supported |
| Performance | CPU/RAM baseline, idle behavior, timer/process cleanup, multi-monitor scaling |
| Runtime | Supported Quickshell + Hyprland session, reload/restart, real compositor IPC |

## Completion rules

- **Implementation-complete:** all source checklist items are implemented, source review has no known defect, and automated CI passes.
- **Fully verified:** the deferred verification matrix passes on the supported Quickshell/Hyprland target.
- Phase 4 must not merge to `main` without explicit approval.
- Do not mark Phases 1–3 runtime gates complete as a side effect of Phase 4 work.
