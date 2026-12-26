# Yujruu OS — Source Audit

**Audit checkpoint:** 2026-12-26  
**Audited integration baseline:** `work/distribution-iso-installer-phase-8-2026-12-26` at `401d1b2e0244ea9cbd97f41bafcdf3ee8ea9e209`  
**Fix branch:** `work/source-audit-recovery-manifest-hardening-2026-12-26`  
**Fix commit:** `c6bc4276159e55c2b07fed53527f0b30a326c241`  
**Draft PR:** [#14](https://github.com/mryujruu/yujruu-os/pull/14)

## Scope and method

The repository tree was enumerated at the Phase 8 integration head (301 tree entries, not truncated). The source inventory included the Python core, QML applications and shell, tests, distribution profile, package definitions, systemd units, scripts, and CI workflows.

A total of 170 relevant text source/config/test files were retrieved for static triage. Four Archiso systemd symlink entries were identified as links rather than text source files and were not decoded as ordinary files.

The static scan checked for TODO/FIXME/NotImplementedError markers, suspicious placeholder language, shell execution shortcuts, dynamic eval/exec, subprocess use, and filesystem mutation sites. It found:
- No TODO or FIXME markers.
- No NotImplementedError.
- No `shell=True` or `os.system`.
- No dynamic Python `eval()` or `exec()`.
- 22 bare `pass` statements, which require contextual interpretation; they include exception marker classes and deliberate exception-swallowing cleanup/fallback branches and are not by themselves proof of missing implementation.

This is an inventory/static-triage checkpoint, not a claim that every line in all 170 files has received a full manual semantic review.

## Confirmed defect fixed

### Recovery Center backup listing could crash on valid non-object JSON

**File:** `core/system/config_backups.py`, `list_backups()`

The function parsed a manifest and immediately called `data.get(...)`. A syntactically valid JSON array, `null`, string, or number does not have a mapping `.get()` method. Such a manifest could therefore raise `AttributeError` and abort backup enumeration rather than being ignored as corrupt input.

The fix:
- Requires the decoded manifest to be a dictionary.
- Validates archive name, display name, timestamp, file count, and byte count before using them.
- Requires exact non-negative integers for counters (so booleans are not accepted as integers).
- Retains the existing archive basename, symlink, and managed-directory checks.

Regression coverage was added for malformed JSON, arrays, null, strings, numbers, missing fields, and negative counters.

### Cancelling the first wallpaper preview did not restore a blank/theme background

**File:** `core/wallpaper/wallpaper.py`, `cancel_preview()`

On a fresh profile with no saved `currentWallpaper`, Cancel restored the prior appearance and state but did not send any command to awww. The preview image therefore remained visible even though the preview was reported as cancelled.

The fix restores the previous appearance first, derives its semantic canvas color through the theme-token system, and runs `awww clear <RRGGBB>` when there was no prior wallpaper. A failed clear leaves the preview metadata in place and returns failure rather than falsely completing rollback.

Two regression tests cover successful clearing to the restored theme color and a failed clear preserving the active preview record.

## Verification evidence

- Targeted isolated `test_config_backups.py`: **14 tests passed** against the committed fix-branch files.
- GitHub Actions Python Tests run `51970562580`: success.
- GitHub Actions Python quality run `51970562555`: success; Python compilation, Bash/package syntax, Hyprland Lua syntax, and QML parsing completed successfully.
- Distribution workflow run `51970562532`: profile validation, staged install-layout tests, shell/package syntax, and package validation succeeded. Yujruu OS package `0.1.0-1` and Calamares package `3.4.2-2` both built successfully.
- The ISO job was skipped by explicitly dispatching with `build_iso=false`.

## Source review status

| Area | Evidence at this checkpoint | Status |
|---|---|---|
| Recovery backup enumeration | Defect reproduced by input-shape analysis; regression tests added and passed | Fixed in PR #14 |
| First wallpaper preview cancellation | Reproduced missing rollback when the prior wallpaper was unset; theme-aware awww clear and failure-preserving tests added | Fixed in PR #14 |
| Backup staging and restore safety | Reviewed path containment, symlink rejection, archive member limits, hash verification, confirmation, pre-restore backup, and rollback logic; unit tests exist | Source reviewed; runtime restore remains unverified |
| Experience modes | Reviewed state validation, atomic persistence, power-profile ownership and restoration logic | Source reviewed; live session remains unverified |
| Update transaction | Reviewed root/confirmation gate, Btrfs/Snapper preflight, interactive pacman call, journal states, and post-snapshot attempt | Source reviewed; VM transaction/recovery remains deferred |
| D-Bus Core | Reviewed service interface, method validation, event publication, and user systemd unit | Source reviewed; live bus lifecycle remains unverified |
| Launcher | Reviewed desktop-entry precedence, Hidden/NoDisplay tombstones, filtering, classification, and gtk-launch allowlisting | Source reviewed; real desktop launch remains unverified |
| Distribution layout | Reviewed PKGBUILD, wheel installation, layout script, generated wrappers, session entries, and ISO gate | Source reviewed; package validation is recorded separately and installer runtime is deferred |
| QML shell/apps | Inventory and static source scan performed; CI QML parser passed | Manual component-by-component runtime/semantic review remains open |
| Wallpaper, notifications, window services, and hardware adapters | Source inventory and selected call-chain review performed | Full semantic and target-session review remains open |

## Known verification limits

- QML CI runs a parser/linter but does not provide the full target Quickshell runtime and module set. A passing parse is not proof of component loading or correct runtime behavior.
- No physical-device tests have been performed.
- No ISO has been built.
- No VM boot, Calamares installation, Btrfs rollback, or interrupted-update recovery has been performed.
- The project license remains an owner decision; do not select one in code.

## Remaining source-audit work

1. Finish manual review of all QML components and their Python/IPC call chains.
2. Review every shell service and settings action against the corresponding backend capability and failure behavior.
3. Finish packaging dependency/provider and installed-file-layout review after the current package job completes.
4. Review the remaining wallpaper/Chromatic, notification/DND, service-control, screenshot/clipboard, hardware, and performance paths with their tests.
5. Add regression tests for any additional confirmed defects and rerun all CI workflows on the final audit branch.
6. Keep runtime and VM-only acceptance explicitly separated from source-level verification.
