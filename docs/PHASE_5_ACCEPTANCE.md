# Phase 5 — System Reliability and Recovery Acceptance

**Base:** Phase 4 advanced desktop experience branch.
**Status:** Implementation in progress; runtime verification is not claimed.

## Implemented in this branch

- Read-only capability, package-update availability, Snapper status, and system diagnostic probes.
- Diagnostic secret/home-path redaction, including Wi-Fi password fields.
- Atomic, private diagnostic JSON export under the XDG state directory.
- User-home-only configuration backup archives with private permissions, file hashes, size/count limits, and symlink exclusion.
- Restore archive validation and extraction into a private staging directory only. Live configuration files are never overwritten by this operation.
- Automated tests for backup creation, source path restrictions, manifest listing, staging, path traversal rejection, symlink exclusion, diagnostic redaction, and private export.

## Explicitly not claimed complete

- Applying staged restore files to live configuration is not implemented; it requires a reviewed conflict/rollback UX and authorization boundary.
- Privileged Btrfs/Snapper snapshot creation/deletion/rollback is not implemented.
- Package installation is not executed by the read-only update checker. A privileged update coordinator and pre-update snapshot transaction remain required.
- Interrupted update/boot recovery and real restore behavior require a disposable Btrfs test system or VM.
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
- On a disposable Btrfs VM, verify Snapper snapshot creation, retention, restore, and interrupted-operation recovery.
- Verify user data is not silently included in system rollback.
- Test failure handling for unavailable tools, permissions, timeouts, and low disk space.

Do not test destructive rollback against the user's primary installation.
