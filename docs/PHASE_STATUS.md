# Yujruu OS — Phase Completion Status

**Checkpoint:** 2026-12-26  
**Integration branch:** `work/distribution-iso-installer-phase-8-2026-12-26` (head `8761a182`)  
**Main branch:** unchanged; no phase PR has been merged.

## Completion levels

- **Source present:** implementation exists in the stacked source branch; this is not a claim that every line has passed manual review.
- **CI verified:** the current phase head passed the relevant automated checks. Historical phase results are identified by their exact commit/run.
- **Runtime verified:** the feature has been exercised in the actual target session or a disposable VM. CI parsing and unit tests do not count as runtime verification.

A phase is not fully verified until its source audit, automated checks, and runtime acceptance gates are complete.

**QML CI limitation:** the Ubuntu CI runner does not install Quickshell's QML modules. Its `qmllint` check catches QML syntax/duplicate-declaration failures, but emits unresolved Quickshell type/import warnings. Treat this as syntax-only validation, not semantic type validation or a substitute for launching the shell in Quickshell.


## Phase status

| Phase | Source status | Latest automated evidence | Runtime status | Remaining gate |
|---|---|---|---|---|
| 1 — Desktop foundation | ShellRoot, Launcher IPC, per-screen Dock, shared services, theme tokens, and atomic appearance writes are present in the stack. | Included in the full Phase 8 suite: 285 tests and 223 subtests passed at `2bdd13e5`. | Not verified. | Quickshell/Hyprland startup, reload, IPC, focus, multi-monitor, and theme propagation. |
| 2 — Wallpaper Center / Chromatic | Library, playlists, scheduler, quiet hours, preview/apply, and awww adapter are present in the stack. | Included in the full Phase 8 suite. | Not verified. | Real awww daemon, transitions, schedule rotation, quiet-hour boundaries, restart persistence, and missing-image behavior. |
| 3 — Settings / notifications | Settings backend, D-Bus notifications, DND/quiet hours, and system integrations are present in the stack. | Included in the full Phase 8 suite; historical Phase 3 checks are retained in the branch history. | Not verified. | Live D-Bus, notification server, audio/network controls, and multi-monitor behavior. |
| 4 — Advanced desktop | Dynamic Island, Quick Settings, Session Drawer, Workspace Overview, Smart Layouts, widgets/presets, reduced motion, brightness/mic controls, and PipeWire selection are present. | Integrated head `e92dc061`: 151 tests and 131 subtests; Python quality/QML passed. | Not verified. | Live device switching, workspace/layout behavior, panel lifecycle, and Night Light capability behavior. |
| 5 — Reliability / recovery | Recovery Center, manifest-verified restore review, Update Center, and PolicyKit helper are present. | Integrated head `c5ccfb16`: 192 tests and 137 subtests; Python tests and quality checks passed. | Not verified. | Disposable Btrfs VM tests for snapshots, interrupted updates, rollback, and package database recovery. |
| 6 — Core / experience modes | Core daemon, IPC/CLI, Daily/Gaming modes, Full Experience Switch, and prior reliability features are present. | Integrated head `3a388ab3`: 215 tests and 140 subtests; Python tests and quality checks passed. | Not verified. | User daemon lifecycle, D-Bus behavior, mode switching, restart, and persistence in a live session. |
| 7 — Applications / performance / security | Hardware Center, Observatory, Command Center, clipboard/screenshot, performance and security source work are present. | Integrated head `31a922ea`: 245 tests and 155 subtests; Python tests and quality checks passed; distribution profile validation passed and ISO job was skipped. | Not verified. | Hardware inventory accuracy, screenshot/clipboard behavior, permission review, and performance baselines. |
| 8 — Distribution / installer source | UEFI/GRUB Archiso profile, Calamares recipe, package layout, SDDM session, systemd-sysusers live-account setup, live shell setup, and packaging checks are present. | Latest integrated head `8761a182`: 285 tests and 223 subtests passed; Python quality (including Hyprland Lua syntax), QML syntax parsing, and distribution profile-validation passed. Yujruu/Calamares package validation is running on the latest PR workflow; ISO build is skipped by design. | Not verified. | Source/package audit now; later, at the final stage, explicit ISO build and disposable-VM boot/installer verification. |

## Current work boundary

- No ISO build or installation is being requested or started as part of the current source-audit work.
- The distribution workflow runs profile validation automatically. The ISO build now requires an explicit manual workflow dispatch with `build_iso=true`.
- Do not merge phase branches into `main`; preserve the isolated phase branches.
- Do not modify the user's local checkout or installed system.

## Known owner decision

The Yujruu package currently declares `license=('unknown')`. Public redistribution is blocked until the project owner chooses and adds an explicit license. This is not a CI failure, but it is a release blocker.

## Work remaining before user-side testing

1. Confirm the Yujruu and Calamares package-build job completes successfully; all other automated checks are green on latest integrated head `8761a182`.
2. If package validation exposes a defect, fix it and rerun the full affected checks; then record the final result.
3. The full stack from `main` through Phase 3 and Phases 4→5→6→7→8 has been reconciled sequentially with fast-forward-only branch updates; every adjacent comparison reports `behind_by=0`.
4. Then source-side automated verification is complete; the remaining work is the user's real-device/session/hardware acceptance testing.
5. Keep VM recovery/rollback and installer tests deferred to disposable environments; do not run them on the user's daily-use disk.
6. Only after source work and user-side testing are complete, revisit ISO creation and installation.
