# Yujruu OS — Deferred Disposable-VM Tests

These are mandatory before calling the distribution installable/release-ready. Use disposable x86_64 UEFI VMs and disposable virtual disks only.

**Never point Calamares, mkfs, partitioning, GRUB installation, Snapper rollback, or recovery tests at the owner's daily-use disk.**

## ISO boot and live environment

- [ ] Build the ISO from a reviewed commit after the hosted package-validation gate passes.
- [ ] Record the ISO SHA-256, source commit, package versions, and build logs.
- [ ] Boot in a clean x86_64 UEFI VM through the supported GRUB path.
- [ ] Verify live-user creation, SDDM login, Hyprland/Quickshell startup, Core D-Bus service, network/audio/display basics, and shutdown.
- [ ] Verify passwordless sudo/autologin settings are confined to the live overlay.

## Calamares installation

- [ ] Use a new disposable GPT virtual disk.
- [ ] Exercise manual partitioning; confirm no silent automatic disk erase.
- [ ] Install with Btrfs root and verify `@`, `@home`, `@cache`, and `@log` subvolumes and matching fstab entries.
- [ ] Verify EFI mount, GRUB installation, SDDM selection, package installation, account creation, and home skeleton.
- [ ] Verify the selected user belongs to `wheel` and has password-authenticated sudo.
- [ ] Verify no live-only passwordless sudo or autologin configuration leaks into the installed target.
- [ ] Boot the installed VM and verify first login, desktop startup, Core D-Bus service, and desktop entries.

## Snapper and Btrfs

- [ ] Verify `/etc/snapper/configs/root` exists on Btrfs installs.
- [ ] Verify `.snapshots` is a Btrfs subvolume and Snapper can create/list snapshots as the installed wheel user.
- [ ] Verify `ALLOW_GROUPS=wheel` and `SYNC_ACL=yes` permit user access without granting unrelated users access.
- [ ] Verify `snapper-timeline.timer` and `snapper-cleanup.timer` are enabled and operate.
- [ ] Verify update pre/post snapshots and retention limits.
- [ ] Verify ext4 installs intentionally skip Snapper and report Btrfs/Snapper-dependent update/recovery capabilities as unavailable.
- [ ] Exercise rollback, boot recovery, package database consistency, and interrupted updates only on disposable VM snapshots.

## Update/recovery safety

- [ ] Verify PolicyKit authorization and fixed helper argument restrictions.
- [ ] Verify pacman's interactive prompt remains available.
- [ ] Verify update journal states for success, package failure, timeout, user interruption, and failure to start.
- [ ] Verify failure to create a post-snapshot is reported honestly.
- [ ] Verify no automatic rollback or forced reboot occurs.
- [ ] Verify restore failures preserve unrelated user files and keep recovery metadata until rollback succeeds.

## Release gate

- [ ] Resolve the project license with the owner; do not infer it from headers.
- [ ] Review dependency versions and upstream licenses.
- [ ] Replace development-only unsigned/TrustAll local package repository behavior with a documented signed release package flow.
- [ ] Verify package signatures/provenance and release checksums.
- [ ] Complete a second clean VM run and record host/toolchain/VM settings.
