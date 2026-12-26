# Yujruu OS — Source Audit

**Checkpoint:** 2026-12-26
**Repository:** `mryujruu/yujruu-os`
**Audit branch:** `work/source-audit-recovery-manifest-hardening-2026-12-26`
**Draft PR:** [#14](https://github.com/mryujruu/yujruu-os/pull/14), targeting the Phase 8 integration branch, not `main`.

## Result

The source-level audit of the shipped runtime, UI/backend integration, package/install path, and ArchISO/Calamares configuration is complete for this checkpoint. The confirmed defects found during review have been fixed and regression coverage added. This is a source/automated-test closeout, **not** a claim that the distribution has been booted, installed, or exercised on real hardware.

## Scope reviewed

- All 56 Python modules under `core/`.
- The app-local Python backends under `apps/` (launcher category manager included).
- The QML applications and desktop-shell components, including their backend/IPC call paths.
- Launcher, wallpaper, Chromatic, notification, clipboard, screenshot, performance, security, service, experience-mode, recovery, snapshot, and update services.
- `PKGBUILD`, Calamares package recipe, package/install scripts, update helper, Hyprland session configuration, and user systemd service.
- ArchISO profile, Calamares settings/modules, Btrfs mount configuration, Snapper post-install configuration, and GitHub Actions workflows.
- Development-only documentation generators were checked as non-runtime utilities; one-off `core/add-*` and service-editing scripts are excluded from the installed OS.

## Confirmed defects fixed

- Recovery manifests: reject non-object JSON, invalid field types, negative counters, invalid schema versions, and unreadable encodings without crashing enumeration.
- Restore confirmation: bind the phrase to a digest of the reviewed staged and existing file contents; invalidate stale reviews when files or destination change.
- Wallpaper preview: restore the theme canvas when cancelling the first preview; do not report commit/cancel success if the rollback record cannot be cleared.
- Wallpaper scheduler: persist a pending item before applying, recover correctly after a crash, avoid advancing after failure, and pause while a preview is active.
- Wallpaper library and launcher state: serialize concurrent read-modify-write operations and reject malformed or unsafe state.
- Backup/import/export: use no-overwrite file creation for archives, manifests, theme exports, and downloaded wallpaper assets; clean up partial artifacts.
- Update transaction: serialize privileged updates with a private lock while keeping the status journal readable to the user UI.
- IPC/performance/theme: reject non-finite JSON/metrics, protect concurrent event dispatch, and enforce contrast checks on arbitrary token maps.
- Launcher: respect `XDG_DATA_HOME`/`XDG_DATA_DIRS`, serialize category assignments, and validate category data.
- Chromatic: cap decoded image dimensions, handle transparent pixels by compositing against the desktop canvas, and choose text foreground using sRGB contrast.
- Workspace presets: return detached nested data and reject unsafe folder names.
- Package/install: avoid stale `dist/*.whl` matches, exclude development source-patching scripts from the installed tree, and install a normal password-authenticated `%wheel` sudoers rule.
- CI security: no persisted checkout credentials; untrusted package validation is unprivileged; privileged ISO builds are restricted to an explicit dispatch on `main`; QML lint failures propagate.
- Installer: explicitly create the Btrfs `@`, `@home`, `@cache`, and `@log` subvolumes; after user creation, add the user to `wheel`; on Btrfs, create the root Snapper config, grant wheel-group ACL access, and enable timeline/cleanup timers. Ext4 deliberately skips Snapper setup.

## Local verification evidence

Final local and hosted verification on PR head `0ea8555c`:

- Python `unittest discover`: **353 tests passed**; pytest cross-check: **353 passed, 236 subtests passed**.
- Calamares profile tests: **4 passed**; distribution profile: **11 passed**; install layout: **1 passed**; workflow security: **3 passed**.
- Python compilation, Bash syntax, Yujruu/Calamares PKGBUILD syntax, and Calamares YAML parsing: passed.
- Python quality workflow `51981852899`: passed, including Hyprland Lua syntax and the separate QML syntax/duplicate-declaration job.
- Distribution workflow `51981852930`: profile validation and unprivileged Arch package validation passed; built `yujruu-os 0.1.0-1` and `calamares 3.4.2-2`. ISO build was skipped intentionally.
- `git diff --check`: passed.

QML CI is syntax/duplicate-declaration validation only; it does not load Quickshell's runtime modules or replace a real Quickshell launch.

## Remaining acceptance gates

1. **Disposable UEFI VM:** build and boot an ISO, complete Calamares installation, verify Btrfs subvolumes, Snapper access/timers, sudoers, SDDM, and first login.
2. **Owner device/session testing:** only after the ISO/VM gate, use `PRE_DEVICE_TEST_CHECKLIST.md` for non-destructive shell and hardware acceptance.
3. **Release decision:** `packaging/PKGBUILD` still declares `license=('unknown')`; the project owner must choose and add a license before public redistribution. Package signing/provenance also remains a release gate.

## Safety boundary

- `main` has not been modified or merged into.
- No local user checkout or installed system was changed.
- No disk, partition, bootloader, or boot configuration was modified.
- No ISO was built; no Calamares install, Snapper rollback, or update transaction was run.
