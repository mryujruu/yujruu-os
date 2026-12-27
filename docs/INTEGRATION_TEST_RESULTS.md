# Integration Test Results

Date: 2026-12-27  
Branch: `work/unified-shell-integration-2026-12-27`

## Pre-integration evidence inherited from source-audit head

The selected base branch's PR #14 records hosted CI results on code commit `0ea8555c`:

| Check | Result | Notes |
|---|---|---|
| Python unit tests | Passed | 353 tests |
| Python quality | Passed | Python compilation, Bash/package syntax, Hyprland Lua syntax, QML parsing |
| QML validation | Syntax-level pass | Not Quickshell semantic type validation or runtime loading |
| Distribution profile validation | Passed | No ISO artifact created |
| Yujruu OS package | Built | `yujruu-os 0.1.0-1` |
| Calamares package | Built | `calamares 3.4.2-2` |
| ISO build | Skipped intentionally | No ISO build is permitted in this mission |

Additional local evidence recorded in PR #14: 353 unittest tests passed; pytest cross-check reported 353 passed and 236 subtests; distribution profile, install layout, workflow security, Python compilation, Bash/PKGBUILD syntax, Calamares YAML parsing, and `git diff --check` passed.

## Tests executed in this integration stage

- Repository branch search and 20 branch-vs-main comparisons.
- Created 20 backup refs and compared each source branch against its backup ref.
- Inspected shell entry point and selected QML/Python integration files.
- No source code was changed in this stage; only integration documentation was added.
- No new automated workflow was run for these documentation-only changes.

## Runtime checks not executed

- Quickshell loading of `shell/main.qml`.
- Actual panel/window instantiation and duplicate-window behavior.
- Hyprland IPC and workspace/window lifecycle.
- Live D-Bus Core daemon, signal propagation, and restart.
- Real NetworkManager, PipeWire, BlueZ, power profile, and brightness controls.
- Notification server ownership/coexistence.
- Wallpaper daemon/scheduler runtime, timer recovery, and preview cancellation.
- Configuration reload behavior under atomic file replacement.
- Session shutdown/restart and multi-monitor hotplug.

## Result interpretation

Inherited CI evidence applies to the recorded source commit, not automatically to this new documentation-only integration commit. QML syntax checks do not establish runtime compatibility. Device and VM checks remain pending and must not be reported as passed.
