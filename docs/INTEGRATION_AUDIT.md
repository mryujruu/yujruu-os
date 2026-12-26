# Yujruu OS — Integration Audit

**Checkpoint:** 2026-12-26
**Branch:** `work/source-audit-recovery-manifest-hardening-2026-12-26`
**Draft PR:** [#14](https://github.com/mryujruu/yujruu-os/pull/14), based on Phase 8 and not `main`.

This is a source-level integration review backed by unit/regression tests. It does not imply a running Quickshell/Hyprland session or a successful ISO installation.

## Integration contracts reviewed

| Area | Source-level contract and hardening | Runtime status |
|---|---|---|
| Core daemon | User systemd unit → D-Bus service → validated IPC contracts → event bus and experience-mode state. Event dispatch is serialized across threads and JSON payloads reject NaN/Infinity. | Live user bus/service lifecycle not exercised. |
| Launcher | QML → desktop-entry scanner → XDG application directories → allowlisted launcher; category assignments and custom collections serialize writes. | Real installed app discovery/launch not exercised. |
| Command Center | Search results reject stale responses; overlapping actions are prevented and empty-success/failure feedback is handled. | Live command execution and focus behavior not exercised. |
| Wallpaper | QML → wallpaper backend/library → Chromatic/appearance; preview/cancel/commit has explicit rollback metadata; scheduler persists a pending item before apply and recovers after restart. | awww, animation, hotplug, and timer lifecycle not exercised. |
| Chromatic | Image dimensions are bounded; transparent pixels are composited against the desktop canvas; foreground selection uses sRGB contrast. | Real wallpaper corpus and GPU/visual review pending. |
| Notifications | D-Bus notification owner, history, popup timing, DND state, and service lifecycle are connected in source. | Ownership/coexistence with another notification daemon not tested live. |
| Quick Settings | UI actions route through capability-aware NetworkManager, PipeWire/WirePlumber, BlueZ, brightness, and power-profile adapters. | Real hardware availability and device switching not tested. |
| Session actions | Session Drawer uses allowlisted `loginctl`/`systemctl` actions and explicit confirmation for disruptive operations. | Lock/logout/suspend/reboot/shutdown not tested. |
| Clipboard/screenshots | Helpers use bounded private history and explicit `wl-copy`/`wl-paste` and compositor capture paths. | Real Wayland clipboard and capture not tested. |
| Recovery | Manifest validation → stage → hash-bound conflict review → explicit confirmation → pre-restore backup/rollback. | Real user-data restore remains VM-deferred. |
| Update | Fixed no-argument privileged helper → root coordinator → Btrfs/Snapper preflight → interactive pacman transaction → journal/snapshot state. Concurrent updates are locked. | Must be exercised only in a disposable Btrfs VM. |
| Package/install | Wheel → install-layout → shell/core assets, SDDM session, user service, helper, sudoers; developer-only source-edit scripts are excluded. | Package build passed in hosted CI; installation and session startup still await a disposable VM. |
| ISO/Calamares | ArchISO profile → package artifacts → Calamares partition/mount/fstab/packages/users → target Snapper setup → bootloader/services. | ISO boot and target install have not been run. |

## Installer-specific contracts

- Calamares mount config explicitly defines the Btrfs `@`, `@home`, `@cache`, and `@log` subvolumes and their mount options.
- The Snapper shellprocess runs in the target chroot after packages and user creation.
- The selected user is added to `wheel`; Btrfs installs get a root Snapper config, `ALLOW_GROUPS=wheel`, `SYNC_ACL=yes`, timeline/cleanup settings, and enabled timers.
- Ext4 installs skip Snapper setup; Btrfs/Snapper-dependent update and rollback functionality is therefore unavailable on ext4.
- The target receives password-authenticated `%wheel` sudo. The live ISO's passwordless live-user rule is not copied into the installed target.

## Cross-cutting invariants

- Keep privileged operations behind fixed, documented helpers; never expose arbitrary shell execution from QML.
- Keep user-facing controls capability-aware and distinguish unavailable from healthy/zero values.
- Keep state validated and atomic; serialize multi-process read-modify-write paths.
- Preserve rollback metadata until cleanup succeeds; do not report false success.
- Do not run installer, update, or rollback tests against the owner's daily-use disk.

## Remaining runtime verification

1. Disposable UEFI VM boot and Calamares installation.
2. Verify Snapper root config, wheel ACL access, timers, sudo password prompt, and that live-only settings do not leak into the target.
3. Live Quickshell/Hyprland service startup, panel lifecycle, keyboard/focus/accessibility, multiple monitors, and actual hardware adapters.
4. Recovery and interrupted-update tests only in disposable Btrfs VMs.


## Hosted source/package verification

On PR head `0ea8555c`, Python Tests (`51981852932`), Python quality (`51981852899`), and Distribution/ISO (`51981852930`) all completed successfully. The Yujruu OS `0.1.0-1` and Calamares `3.4.2-2` packages built; ISO creation was intentionally skipped.
