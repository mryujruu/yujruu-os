# Phase 4 — Advanced Desktop Experience Acceptance

**Implementation branch:** `work/advanced-desktop-experience-phase-4-2026-12-26`  
**Base:** Phase 3 implementation/CI checkpoint. Runtime verification for Phases 1–3 remains a separate gate.  
**Status:** Source implementation is complete for the supported feature set. Target-session runtime verification remains open.

## Scope and implementation

### Dynamic Island
- [x] Preserve MPRIS discovery, metadata, playback controls, and position updates.
- [x] Show notification summaries without replacing the media controls.
- [x] Provide a shortcut from expanded media controls to the shared Quick Settings panel.
- [x] Bound notification display (4.8 seconds) and expanded-state lifetime (12 seconds); stop the collapse timer when collapsed.
- [x] Consume shared semantic theme tokens for surface, border, text, and accent colors.
- [x] Render through the existing per-screen top-bar variants.
- [~] Keyboard-only expansion/focus behavior requires a live Quickshell/Wayland accessibility pass.

### Quick Settings
- [x] Keep NetworkManager, BlueZ, PipeWire, DND, and power-profile actions on their existing shared adapters.
- [x] Report action errors and refresh the capability snapshot after both successful and failed actions.
- [x] Add microphone level and mute controls through the existing PipeWire `wpctl` adapter.
- [x] Add brightness control through `brightnessctl` only when the executable is available; otherwise display an unavailable reason.
- [x] Show an explicit Night Light unavailable state when no supported color-temperature adapter is configured; do not start an unconfigured background process.
- [x] Show the active default PipeWire endpoints and retain explicit capability/error states.
- [x] Discover PipeWire sinks and sources through `wpctl status -n`, mark the active default, and allow explicit output/input selection only from the current discovered device list.
- [x] Verify the selected default after `wpctl set-default`; reject unknown IDs and report missing PipeWire capability.
- [x] Reuse the Phase 3 power-profile adapter and verify the requested profile.

### Session Drawer
- [x] Provide lock, logout, suspend, reboot, and shutdown through a fixed action allowlist.
- [x] Scope lock/logout to the validated current session ID.
- [x] Require confirmation for logout, suspend, reboot, and shutdown.
- [x] Use argument arrays, bounded timeouts, and actionable errors; no shell command strings or privilege escalation.
- [x] Add keyboard shortcuts for the five explicit actions.

### Workspace Overview and Smart Layouts
- [x] Reuse the shared WindowService for window-count/status context and the existing Hyprland integration for live workspace ownership and focus.
- [x] Group workspace cards by their owning monitor and focus windows through Hyprland IPC.
- [x] Add keyboard workspace navigation and explicit active-monitor/workspace styling.
- [x] Report empty/unavailable Hyprland state rather than assuming monitors exist.
- [x] Keep Dwindle/Master layout changes allowlisted and session-only.
- [x] Preserve the previous layout for an explicit restore/toggle-back action; surface read/write errors.
- [x] Add keyboard shortcuts for layout selection and restore.

### Desktop Widgets
- [x] Keep the widget panel optional and user-opened.
- [x] Reuse the Shell's shared clock/date state and MPRIS player source; do not create a second clock timer or polling loop.
- [x] Persist Clock, Workspace, and Media visibility through the versioned desktop-layout settings.
- [x] Provide empty states when no workspace or media player is available.
- [x] Keep widgets non-blocking and dismissible with Escape.
- [~] A standalone system-monitor/notification widget is not part of this widget set; existing shared monitor and notification surfaces remain their owners.

### Desktop Layout Presets
- [x] Add a versioned schema (`version: 1`) under the user's XDG config directory.
- [x] Provide Default, Minimal, Productivity, and Gaming presets.
- [x] Preview widget visibility before applying a preset.
- [x] Save, apply, and delete custom layouts.
- [x] Persist widget visibility and reduced-motion preference.
- [x] Use atomic writes and restrictive file permissions; reject malformed schemas and invalid names without overwriting user data.
- [x] Applying a preset changes only the supported shell widget preferences; no multi-step system mutation is performed, so there is no partial system-application rollback path.
- [x] Preserve unrelated configuration files and settings.

### Shared quality requirements
- [x] Use shared semantic theme tokens across the Phase 4 surfaces.
- [x] Add keyboard shortcuts, Escape dismissal, and visible selected/active states for the supported panel actions.
- [x] Persist a reduced-motion preference and disable Dynamic Island width/height/radius animations when enabled. Other Phase 4 panels do not add decorative transitions.
- [x] Place single-instance panels on the currently focused display when it is present, with a first-screen fallback; top-bar Dynamic Islands are instantiated per screen.
- [x] Avoid extra resident services and unnecessary polling; widget clock polling was removed in favor of the shared Shell clock.
- [x] Do not perform automatic destructive or privileged actions.

## Automated verification

At code commit `11130e28397546b058ad183e0dd93ecf376a0c46`:

- **Python Tests** run `51917740817`: passed — **148 passed, 131 subtests passed**.
- **Python quality checks** run `51917740807`: passed — Python compilation, Bash syntax, and the all-QML parse job succeeded.
- QML lint emitted existing unqualified-access/import warnings in unrelated legacy files, but no syntax errors or failed parse job.
- These are automated checks. They do not replace runtime validation under the actual Quickshell/Hyprland session.

## Deferred target-session verification

These checks cannot be proven by repository CI alone and must be exercised on the supported Quickshell/Hyprland session:

| Area | Required runtime check |
|---|---|
| Dynamic Island | MPRIS playback while notifications arrive, auto-collapse, focus behavior, timer cleanup |
| Quick Settings | Real Wi-Fi/BlueZ/PipeWire/power-profile/brightness capability states, output/input device selection, mic mute, failure recovery |
| Session Drawer | Current-session lock/logout and confirmation/cancellation behavior; do not test disruptive actions without an intentional maintenance window |
| Workspace Overview | Zero/one/multiple monitors, workspace activation, window close/focus, monitor hotplug |
| Smart Layouts | Dwindle/Master apply, restore, unsupported compositor state |
| Widgets and presets | Visibility persistence across restart, custom save/load/delete, malformed config recovery |
| Accessibility | Keyboard-only use, focus order/visibility, contrast, screen-reader behavior where supported |
| Performance | Idle CPU/RAM, process/timer cleanup, monitor scaling |
| Runtime | Quickshell reload/restart, real compositor IPC, live D-Bus/session behavior |

## Completion rules

- **Source implementation complete:** all supported source requirements above are implemented, source audit is clear, and current CI passes.
- **Fully runtime verified:** deferred target-session checks pass on the supported Quickshell/Hyprland machine.
- Phase 4 remains on its isolated draft PR and must not merge to `main` without explicit approval.
- Do not mark Phases 1–3 runtime gates complete as a side effect of Phase 4 work.
