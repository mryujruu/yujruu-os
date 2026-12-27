# Integration Test Results

Date: 2026-12-27  
Branch: `work/unified-shell-integration-2026-12-27`

## Backup verification

GitHub Actions run [52067438432](https://github.com/mryujruu/yujruu-os/actions/runs/52067438432) completed successfully. The artifact contains 42 branch refs, 0 tags, 23 PR refs, and 15 PR metadata records. Mirror, bundle, and remote ref manifests matched. The downloaded ZIP digest matched GitHub's artifact SHA-256; the mirror archive passed tar listing and the bundle independently passed `git bundle verify`. All 20 original source refs were independently compared with their preservation refs and were identical.

## Latest integration source checks

The source changes through commit `f5c000fbf44066066f341b489b158b6ee09df06f` were checked by:

- [Python Tests run 52068141661](https://github.com/mryujruu/yujruu-os/actions/runs/52068141661): passed — 356 passed, 1 skipped, 230 subtests passed.
- [Python quality run 52068141650](https://github.com/mryujruu/yujruu-os/actions/runs/52068141650): passed — Python compilation, Bash/PKGBUILD syntax, Hyprland Lua syntax, unit tests, and all-QML syntax parsing.
- [Distribution run 52068141709](https://github.com/mryujruu/yujruu-os/actions/runs/52068141709): profile validation passed, including distribution manifest tests, install-layout tests, and shell/package script syntax. The separate package-build job was still running at the time of this report. The ISO build job was skipped.

## Inherited base evidence

The selected source-audit base PR #14 records:
- Python unit tests: 353 passed.
- Python quality: passed.
- QML parsing: syntax-level pass.
- Distribution profile validation: passed.
- Yujruu OS package `0.1.0-1` built.
- Calamares package `3.4.2-2` built.
- ISO build intentionally skipped.

Inherited checks apply to their recorded source commit and do not replace tests on the integration branch.

## Runtime checks not executed

- Quickshell loading and semantic/runtime compatibility of `shell/main.qml`.
- Actual panel/window instantiation and duplicate-window behavior.
- Hyprland IPC and workspace/window lifecycle.
- Live D-Bus Core daemon, signal propagation, and restart.
- Real NetworkManager, PipeWire, BlueZ, power profile, and brightness controls.
- Notification server ownership/coexistence.
- Wallpaper daemon/scheduler runtime, timer recovery, and preview cancellation.
- Configuration reload behavior under atomic file replacement.
- Session shutdown/restart and multi-monitor hotplug.
- VM-based recovery/update/installer acceptance.

## Result interpretation

CI establishes source-level test and parser success only. QML syntax checks do not establish runtime compatibility. Package-build CI and VM/device acceptance remain separate gates; no ISO was built.
