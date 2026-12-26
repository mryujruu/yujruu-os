# Yujruu OS — Source Audit Closeout

**Checkpoint:** 2026-12-26
**Repository:** `mryujruu/yujruu-os`
**Branch:** `work/source-audit-recovery-manifest-hardening-2026-12-26`
**Base:** Phase 8 integration branch `work/distribution-iso-installer-phase-8-2026-12-26`
**Main:** unchanged; no merge performed.

## Result

The source-side audit and hardening pass is complete for the reviewed Phase 1–8 runtime, UI/backend, package/install, and ArchISO/Calamares paths. The full local regression suite and static checks pass. The final hosted CI run on the latest pushed commit remains required before declaring the branch CI-verified.

This is **not** runtime acceptance. Quickshell/Hyprland, real hardware, ISO boot, Calamares installation, and privileged Btrfs recovery have not been exercised in a running target environment.

## Source fixes and hardening completed

- Recovery backup manifests reject non-object JSON, invalid field types, negative counters, invalid schema versions, and unreadable encodings.
- Restore confirmation is bound to a digest of the reviewed staged and existing file contents; stale reviews are rejected when the destination or files change.
- Wallpaper preview cancellation restores the previous theme canvas when no previous wallpaper exists; cleanup failures are surfaced rather than reported as success.
- Wallpaper scheduling is serialized, persists a pending item before apply, recovers after a crash, does not advance on failure, and pauses during active previews.
- Backup/export/import writes use no-overwrite creation and remove partial artifacts.
- Update transactions use an exclusive lock; the lock file is private while the journal directory remains readable to the unprivileged status UI.
- JSON/IPC/performance/theme state rejects invalid types and non-finite values; event dispatch and launcher/category/library read-modify-write operations are serialized.
- Launcher discovery respects XDG application directories. Chromatic image decoding is bounded and alpha-aware; text foreground uses sRGB contrast. Workspace presets return detached data and reject unsafe folders.
- Package build no longer installs an arbitrary stale `dist/*.whl`; install layout excludes one-off source-patching utilities; the target receives a password-authenticated `%wheel` sudoers rule.
- CI no longer persists checkout credentials, runs package validation without privileged container mode, restricts privileged ISO builds to explicit `main` dispatch, and propagates QML lint failures.
- Calamares explicitly creates the Btrfs `@`, `@home`, `@cache`, and `@log` subvolumes. After packages and user creation, the target-chrooted setup adds the user to `wheel`; Btrfs installs get a root Snapper config, wheel-group ACL access, timeline/cleanup settings, and enabled timers. Ext4 installs skip Snapper.

## Local verification evidence

Latest local run:

- Python `unittest discover`: **353 tests passed; 236 pytest subtests passed**.
- Installer profile subset: **5 tests passed, 10 subtests passed**.
- Python compilation: passed.
- Calamares `.conf` and branding YAML: parsed successfully with PyYAML.
- Bash syntax and Yujruu/Calamares PKGBUILD syntax: passed. Hyprland Lua syntax and QML parsing remain hosted-CI checks.
- QML parsing and Hyprland Lua syntax remain hosted-CI checks on the final pushed commit.
- `git diff --check`: passed.

The hosted CI run that exposed an update-lock test isolation issue has been corrected locally. Python tests, quality/QML parsing, and unprivileged Arch package validation must be rerun on the final pushed commit.

## Remaining acceptance gates

1. Hosted CI on the final PR head must pass.
2. Build and boot an ISO in a disposable UEFI VM; complete Calamares installation and verify Btrfs/Snapper, wheel access, sudoers, SDDM, and first login.
3. Complete owner device/session testing using `PRE_DEVICE_TEST_CHECKLIST.md` after the VM gate.
4. Resolve the project license (`license=('unknown')` remains in `packaging/PKGBUILD`) and establish signed package provenance before public redistribution.

## Safety boundary preserved

- No local user checkout or installed system was changed.
- No disk, partition, bootloader, or boot configuration was modified.
- No ISO was built; no installer, update, rollback, or recovery transaction was run.
- No branch was merged into `main`.
