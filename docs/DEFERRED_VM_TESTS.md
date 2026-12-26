# Yujruu OS — Deferred Disposable-VM Tests

These tests are deliberately excluded from the current remote source-completion milestone. Run them only after source review and owner-device smoke tests, in disposable UEFI VMs with disposable virtual disks and recoverable snapshots.

**Never point Calamares, mkfs, partitioning, GRUB installation, Snapper rollback, or recovery tests at the owner's daily-use disk.**

## ISO boot and live session

- [ ] Build an ISO only after explicit owner authorization and after resolving the release-license decision.
- [ ] Verify the ISO checksum and artifact provenance.
- [ ] Boot in a clean x86_64 UEFI VM using the supported GRUB path.
- [ ] Verify live-user creation, SDDM login, Hyprland startup, Quickshell ShellRoot, Core user service, and session shutdown.
- [ ] Verify live network/audio/display behavior and confirm live-only autologin/passwordless sudo settings remain confined to the live overlay.

## Calamares installation

- [ ] Use a new disposable GPT virtual disk.
- [ ] Exercise manual partitioning only; verify the installer does not offer or silently perform automatic disk erasure.
- [ ] Verify Btrfs filesystem selection, mount configuration, GRUB target, SDDM selection, and package installation.
- [ ] Verify account creation and home skeleton provisioning.
- [ ] Verify no live-session-only sudoers/autologin configuration is copied into the installed target.
- [ ] Boot the installed VM and verify first login, desktop startup, Core D-Bus service, and installed desktop entries.

## Btrfs and Snapper recovery

- [ ] Verify Snapper root configuration and snapshot creation on the VM's Btrfs root.
- [ ] Verify pre/post update snapshot relationships.
- [ ] Exercise the documented recovery/rollback procedure only on a disposable VM snapshot.
- [ ] Verify boot recovery after a deliberately simulated failed update.
- [ ] Verify package database consistency and recovery after interrupted package operations.
- [ ] Verify restore failure paths and ensure unrelated user files are preserved.

## Update transaction safety

- [ ] Verify PolicyKit authorization and the fixed helper's argument restrictions.
- [ ] Verify pacman's interactive prompt is preserved.
- [ ] Verify journal states for success, package failure, timeout, user interruption, and failure to start.
- [ ] Verify missing post-snapshot reporting does not misrepresent the update as fully recoverable.
- [ ] Confirm no automatic rollback or forced reboot occurs.

## Release gate

- [ ] Resolve the project license with the owner; do not infer it from source headers.
- [ ] Review dependency versions and upstream licenses.
- [ ] Verify package signatures/provenance and release checksums.
- [ ] Complete a second clean VM run and record exact host/toolchain/VM settings.
- [ ] Only then prepare release artifacts and installation documentation.
