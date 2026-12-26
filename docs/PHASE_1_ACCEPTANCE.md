# Phase 1 — Desktop Foundation and Stabilization Acceptance

**Status:** Source audit and regression coverage are present on the stacked Phase 8 integration branch. This is not a claim of Quickshell/Hyprland runtime verification.

## Source implementation reviewed

- One unified `ShellRoot` composes Launcher, Wallpaper Center, Settings, Dock, Notification Center, Workspace Overview, Widgets, Quick Settings, Session Drawer, and the shared services.
- The Launcher is a reusable QML component with a stable `yujruuLauncher` IPC target, open/close/toggle actions, application search, category navigation, keyboard selection, and app launch.
- Dock windows are reusable per-screen instances. They consume one shared `WindowService` instead of starting a scanner in every Dock instance.
- Theme tokens are owned by one shared ThemeService and passed into desktop surfaces.
- QML paths are resolved relative to the installed application tree rather than a developer-specific checkout path.
- Appearance configuration validates supported values and uses a private temporary file, restrictive permissions, fsync, and atomic replacement.
- Existing launcher, Dock, appearance, and shell regression tests are retained; Phase 1-specific source assertions are added in `tests/test_phase1_foundation.py`.

## Source-level acceptance checklist

- [x] Unified ShellRoot entry point and explicit ownership of shared services.
- [x] Reusable Launcher with stable IPC actions and keyboard navigation.
- [x] Reusable per-screen Dock instances.
- [x] Shared window scanning rather than per-Dock polling processes.
- [x] Shared semantic theme-token service.
- [x] Repository-relative QML paths suitable for a packaged install tree.
- [x] Validated, private, atomic appearance configuration writes.
- [x] Regression assertions for the foundation components.

## Automated verification

Verified in the stacked Phase 8 integration branch: Python Tests run `51927279674` passed 259 tests and 174 subtests; Python quality run `51927279657` passed Python compilation, Bash syntax, unit tests, and all-QML parsing. These checks include the Phase 1 foundation tests. Static QML parsing does not prove Quickshell component loading or behavior.

## Deferred target-session verification

- Start the packaged ShellRoot under the supported Quickshell/Hyprland versions.
- Verify launcher IPC open/close/toggle, keyboard focus, search ranking, app icon resolution, and launch behavior.
- Verify Dock preview/focus behavior and one shared WindowService across multiple monitors.
- Verify shell startup, reload, restart, and clean shutdown without duplicate background processes.
- Verify theme-token updates reach Launcher, Dock, panels, Settings, and Wallpaper Center without restarting the shell.
- Verify keyboard navigation, focus visibility, reduced-motion behavior, and small-display layout.
- Verify cold-start behavior with missing optional tools and malformed/missing user configuration.

## Completion rule

Phase 1 is source-complete only while the checklist above remains satisfied and the source-level test workflows pass. It is fully verified only after the deferred target-session matrix passes on the supported Quickshell/Hyprland system.
