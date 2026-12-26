# Phase 5 — System Reliability and Recovery Acceptance

**Base:** Phase 4 advanced desktop experience branch.
**Status:** Implementation in progress; runtime verification is not claimed.

## Implemented in this branch

- Read-only capability, package-update availability, Snapper status, and system diagnostic probes.
- Diagnostic secret/home-path redaction, including Wi-Fi password fields.
- Atomic, private diagnostic JSON export under the XDG state directory.
- User-home-only configuration backup archives with private permissions, file hashes, size/count limits, and symlink exclusion.
- Restore archive validation and extraction into a private staging directory, followed by an explicit-confirmation apply operation. Apply is restricted to a directory inside the current user home, rejects symlinks and unsafe paths, creates a pre-restore archive, merges files without deleting unrelated files, and rolls back already-written files if an apply step fails.
- Read-only Btrfs filesystem detection and Snapper snapshot listing; root-only snapshot creation with validated arguments and paired pre/post snapshot numbers. A root-only rollback request additionally verifies the Btrfs root, confirms the requested snapshot exists, and requires the exact phrase `ROLLBACK ROOT SNAPSHOT N`; it never reboots automatically.
- Root-only interactive update coordinator: refuses non-Btrfs/unconfigured Snapper systems, creates a pre-snapshot before running `pacman -Syu`, creates a paired post-snapshot, and records an atomic private transaction journal. It does not use `--noconfirm` and never auto-rolls back.
- A read-only transaction status probe reports a journal left in `running` state as potentially interrupted by power loss.
- Automated tests cover backup creation, source path restrictions, manifest listing, staging, path traversal rejection, symlink exclusion, diagnostic redaction/export, snapshot argument validation, update preflight, pre/post snapshot ordering, timeout, and interruption journaling.

## Explicitly not claimed complete

- Applying staged restore files is implemented as an explicit user-level operation. It does not delete unrelated files and preserves a pre-restore archive; a full desktop conflict-review UI remains pending.
- Privileged Btrfs/Snapper snapshot deletion is not implemented. Snapshot creation and rollback requests are root-only and must be invoked through a separately reviewed authorization boundary.
- The update coordinator runs an interactive root-owned `pacman -Syu` only after explicit confirmation and a successful pre-snapshot. A desktop authorization/UI integration, package review screen, and tested recovery/rollback procedure remain required.
- The journal detects an unfinished transaction but does not determine package/database consistency or automatically recover it. Interrupted update/boot recovery and real restore behavior require a disposable Btrfs test system or VM.
- Hardware/boot diagnostics and a user-facing Recovery Center remain pending.

## Automated verification

Run the repository Python test workflow and quality workflow on this branch. Record exact workflow IDs, commit SHA, and counts here only after observing successful runs.

## Target-system test gate

- Run diagnostics on the supported Hyprland/Arch session and review redaction before sharing.
- Export a report and verify directory/file permissions.
- Back up a disposable test configuration directory; inspect the archive and manifest.
- Stage a restore and verify the original source remains unchanged.
- Reject malformed, oversized, traversal, symlink, and out-of-scope archives.
- Verify checkupdates outcomes with no updates, available updates, missing command, and database/network errors.
- On a disposable Btrfs VM, verify Snapper snapshot creation, retention, rollback request, reboot behavior, and interrupted-operation recovery.
- Verify user data is not silently included in system rollback.
- Test failure handling for unavailable tools, permissions, timeouts, and low disk space.

Do not test destructive rollback against the user's primary installation.
