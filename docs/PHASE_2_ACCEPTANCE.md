# Phase 2 — Wallpaper Center and Chromatic Acceptance Plan

**Implementation branch:** `work/wallpaper-chromatic-phase-2-2026-12-25`

**Current verification checkpoint:** the Python suite was run in the isolated Phase 2 worktree and reported **110 passed, 116 subtests passed** (Python 3.14.10, pytest 9.2.0, Pillow 13.0.0). This does not cover the deferred CLI, QML, Quickshell/Hyprland runtime, online-source, visual/accessibility, or performance checks. See [Testing Checkpoint](TESTING_CHECKPOINT.md).

## Scope and implementation checklist

### Wallpaper Center

- [x] Discover local wallpaper files recursively with depth and file-count limits.
- [x] Generate thumbnails and enforce a bounded cache with safe fallback to original images.
- [x] Preview, commit, and cancel wallpaper changes through the existing transactional backend.
- [x] Preserve the previous wallpaper state and appearance for rollback.
- [x] Create, rename, delete, and populate collections.
- [x] Create, rename, delete, edit, reorder, and remove playlist items.
- [x] Save and remove favorites.
- [x] Scan and prune missing references without deleting the user's wallpaper files.
- [x] Schedule rotation by playlist and interval; pause, resume, and disable it.
- [x] Configure local-time quiet hours, including overnight ranges.
- [x] Configure awww transition type and duration.
- [x] Search/import Wallhaven SFW results only, validate image hosts and redirects, cap downloads, avoid overwriting existing files, and preserve source attribution in a private sidecar.
- [x] Surface backend error details in the library UI.

### Chromatic and themes

- [x] Keep Deep Dark, Midnight, Paper, and Chromatic as independent built-in presets.
- [x] Make wallpaper color following an explicit preference separate from wallpaper selection.
- [x] Skip palette extraction unless Chromatic and follow mode are both enabled.
- [x] Preserve the existing palette when follow mode is disabled.
- [x] Provide custom semantic color editing for canvas, sidebar, surface, elevated surface, primary text, secondary text, muted text, and accent.
- [x] Save, apply, rename, delete, import, and export custom theme presets.
- [x] Restore default appearance settings without deleting saved custom themes.
- [x] Validate custom palette colors before they are applied.
- [x] Generate private semantic tokens from saved appearance configuration.
- [x] Initialize tokens at shell startup and watch for changes.
- [x] Pass the same token map to the shell, panels, Launcher, Dock, Dynamic Island, Settings, Wallpaper Center, and library surfaces.

## Deferred verification matrix

The following checks are deliberately not run yet. Run them only after implementation review is approved.

| Area | Required verification |
|---|---|
| Python unit suite | **Executed:** 110 passed, 116 subtests passed in the isolated Phase 2 worktree. Re-run after subsequent branch changes. Additional CLI, QML, runtime, and end-to-end coverage remains deferred. |
| Python CLI | Every wallpaper library command and custom-theme command; invalid arguments must fail with useful messages and non-zero exit status |
| QML syntax/imports | All changed QML files, including QtQuick.Dialogs, FileDialog, Grid/Repeater delegates, Process output handlers, and shared token bindings |
| Wallpaper runtime | Browse, preview, apply, cancel, failed preview, failed commit, missing previous wallpaper, and rollback retry behavior |
| Library runtime | Create/rename/delete collections and playlists; add/remove current wallpaper; reorder/remove playlist items; favorites; missing-file maintenance |
| Scheduler runtime | Enable, pause, resume, disable, deleted/empty scheduled playlist, normal quiet hours, overnight quiet hours, and local timezone changes |
| Online source | SFW-only query parameters, exact host/redirect checks, bounded downloads, duplicate filenames, invalid attribution URLs, sidecar metadata, and failed-download cleanup |
| Chromatic runtime | Follow off leaves palette unchanged; follow on updates palette; manual palette apply; preset switching; restore defaults; cancel restores prior appearance |
| Theme propagation | Live token file update reaches every QML consumer without restarting the shell; first-run token initialization uses existing appearance settings |
| Visual/accessibility | Contrast on canvas/sidebar/cards/elevated surfaces, keyboard navigation, focus visibility, small display layout, and multi-monitor behavior |
| Performance | Large wallpaper library scan, thumbnail cache cap, preview responsiveness, and no repeated palette extraction when follow mode is off |

## Completion rule

Phase 2 can be called implementation-complete only when every implementation checklist item above is present in source and the source review has no known outstanding implementation defect. It can be called fully verified only after the deferred verification matrix passes on the supported Quickshell/Hyprland target session.

No merge to `main` is authorized by this document.
