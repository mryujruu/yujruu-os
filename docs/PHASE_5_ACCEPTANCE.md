# Phase 5 — System Reliability and Recovery Acceptance

**Base:** Phase 4 advanced desktop experience branch.
**Status:** Source implementation includes a user-facing Recovery Center and reviewed configuration restore workflow. Runtime verification is not claimed.

## Implemented in this branch

- Read-only capability, package-update availability, Snapper status, and system diagnostic probes.
- Diagnostic secret/home-path redaction, including Wi-Fi password fields.
- Atomic, private diagnostic JSON export under the XDG state directory.
- User-home-only configuration backup archives with private permissions, file hashes, size/count limits, and symlink exclusion.
- Restore archive validation and extraction into a private staging directory, followed by a user-facing Recovery Center review. The review verifies the sidecar manifest hashes, lists new files versus replacements, and shows the destination before any live write. Apply requires an exact typed confirmation, is restricted to a directory inside the current user home, rejects symlinks and unsafe paths, creates a pre-restore archive, merges files without deleting unrelated files, and rolls back already-written files if an apply step fails.
- A standalone Recovery Center application is exposed through a desktop entry and supports backup creation, backup listing, private staging, conflict review, and explicit restore confirmation.
- Read-only Btrfs filesystem detection and Snapper snapshot listing; root-only snapshot creation with validated arguments and paired pre/post snapshot numbers. A root-only rollback request additionally verifies the Btrfs root, confirms the requested snapshot exists, and requires the exact phrase `ROLLBACK ROOT SNAPSHOT N`; it never reboots automatically.
- Root-only interactive update coordinator: refuses non-Btrfs/unconfigured Snapper systems, creates a pre-snapshot before running `pacman -Syu`, creates a paired post-snapshot, and records an atomic private transaction journal. It does not use `--noconfirm` and never auto-rolls back.
- A read-only transaction status probe reports a journal left in `running` state as potentially interrupted by power loss.
- Automated tests cover backup creation, source path restrictions, manifest listing, staging, manifest hash mismatch, new-versus-replacement conflict review, exact confirmation, safe destination restrictions, path traversal rejection, symlink exclusion, diagnostic redaction/export, snapshot argument validation, update preflight, pre/post snapshot ordering, timeout, and interruption journaling.

## Explicitly not claimed complete

- Snapshot deletion and automatic recovery are intentionally not exposed. The Recovery Center only restores user configuration files after an explicit review and confirmation.
- Privileged Btrfs/Snapper snapshot deletion is not implemented. Snapshot creation and rollback requests are root-only and must be invoked through a separately reviewed authorization boundary.
- The Update Center desktop app displays the `checkupdates` package list, checks Btrfs/Snapper readiness and `foot`/`pkexec` availability, requires the exact typed phrase `UPDATE YUJRuu OS`, then opens the fixed root-owned helper through PolicyKit in an interactive terminal. The helper accepts no arguments and runs the existing coordinator; pacman retains its own final interactive transaction prompt. The coordinator records a read-only system journal under `/var/lib/yujruu-os/updates`.
- The journal detects an unfinished transaction but does not determine package/database consistency or automatically recover it. Interrupted update/boot recovery and real restore behavior require a disposable Btrfs test system or VM.
- Hardware/boot diagnostics and automated package-database recovery remain pending.

## Automated verification

Latest integrated Phase 5 head: `c5ccfb164bb6fe297978db8d91c235b1f7188b4f`.

- Python Tests: **192 passed, 137 subtests passed**.
- Python compilation, Bash syntax, and QML parsing/quality checks passed.
- This result includes the reconciled Phase 4 baseline.
- CI does not verify privileged Btrfs/Snapper behavior, recovery after power loss, or actual package transactions.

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
