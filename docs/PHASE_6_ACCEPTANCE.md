# Phase 6 — Core Architecture and Experience Modes Acceptance

**Base:** Phase 5 System Reliability and Recovery branch.
**Status:** Source implementation and CI are complete for this branch. Python Tests passed **215 tests and 140 subtests**; Python quality, Bash syntax, and QML parsing passed at the current Phase 6 checkpoint. Target-session runtime checks remain separate.

## Implemented in this branch

- One selected IPC transport: user-session D-Bus, with documented bus name, object path, interface, contract version, bounded event payloads, and allowlisted event names.
- A small in-process event dispatcher using those same public event contracts.
- Python Core daemon exposing Ping, capabilities, current experience mode, and mode switching.
- systemd user service unit and Python package entry points.
- Versioned, atomic, private experience-mode state.
- Daily mode is the default; Hybrid Gaming Mode is a reversible overlay.
- Full Experience Switch is a separate persisted boolean preference, exposed through the Core D-Bus API, CLI, and Settings panel. The Shell watches the state file and gates Dynamic Island, Workspace Overview, Widgets, and layout panels while preserving access to Launcher, Settings, Quick Settings, and notifications. Mode transitions preserve this preference.
- Gaming Mode changes only the supported power profile, records the previous value, and restores it only if the current value is still the value Gaming Mode applied.
- Unsupported controls are reported as warnings; protected services, application installation, user data, and system-wide settings are not modified.

## Explicit limitations

- The daemon runs on the user session bus and performs no privileged operations.
- The Settings panel and one-shot D-Bus client are implemented at source level; their live Quickshell/D-Bus lifecycle and UI behavior remain a target-session integration gate.
- GameMode and compositor-specific optimizations remain capability-gated and are not claimed active.
- Rust is not introduced: no profiling evidence currently justifies a second core language.
- Core daemon packaging and systemd user-unit installation must be verified in the actual package/install layout.

## Automated verification

Latest integrated Phase 6 head: `3a388ab32aa670d0c52af9180a148cd13addfb37`.

- Python Tests: **215 passed, 140 subtests passed**.
- Python compilation, Bash syntax, and QML parsing/quality checks passed.
- This result includes the reconciled Phase 5 baseline.
- CI does not verify the live user-session D-Bus daemon, systemd lifecycle, or actual power-profile changes.

## Target-session test gate

- Install the package into a disposable user account and install/enable the user unit.
- Verify D-Bus name ownership, Ping, capability response, mode query, mode-change response, and event signal delivery.
- Verify daemon restart, user logout/login, and service failure recovery.
- Verify default Daily mode when no state exists and safe error behavior for malformed state.
- Verify Gaming Mode applies Performance only when supported and records the previous profile.
- Verify return to Daily restores only a still-owned value; an external profile change must remain untouched.
- Simulate power-profile command failure and state-write failure; confirm rollback or a clearly reported partial state.
- Verify multiple clients do not create duplicate daemons or conflicting mode transitions.
- Verify the service runs without root and cannot modify protected services or system files.
- Check idle CPU/RAM and daemon activation behavior.

Do not test power-management transitions during active work or on a machine where a forced profile change could disrupt an important task.
