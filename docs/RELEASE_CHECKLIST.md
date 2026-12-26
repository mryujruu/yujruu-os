# Release Readiness Checklist

This checklist is intentionally strict. A checked source-level test is not a
substitute for an installed-system or hardware test.

## Source and CI

- [ ] Python compilation passes on the declared minimum Python version.
- [ ] Unit tests pass with declared runtime dependencies installed.
- [ ] Bash scripts pass syntax checks and ShellCheck where applicable.
- [ ] QML files pass syntax and import validation against the supported Qt and
      Quickshell versions.
- [ ] IPC schemas, timeouts, permission boundaries, and error paths are tested.
- [ ] No personal home-directory paths or development-machine assumptions
      remain in shipped runtime code.
- [ ] Dependency inventory and license notices are complete.
- [ ] No secrets, tokens, private keys, or local state files are committed.

## Desktop integration

- [ ] Fresh login starts the intended Hyprland session.
- [ ] Launcher, Dock, Home, Settings, notifications, and Quick Settings start
      and exit cleanly.
- [ ] IPC actions work from the actual session.
- [ ] Display, audio, network, Bluetooth, and power controls report actual
      system state and handle unavailable hardware.
- [ ] Wallpaper apply, preview, cancel, and restart recovery are tested.
- [ ] Screenshot capture, clipboard copy, save path, and annotation are tested.
- [ ] Idle, suspend, lock, logout, reboot, and shutdown flows are verified.

## Safety and recovery

- [ ] Protected services cannot be stopped through the UI or CLI.
- [ ] Privileged actions use an explicit authorization mechanism.
- [ ] Mode changes record owned settings and restore them without overwriting
      unrelated user changes.
- [ ] Update failures are reported and do not silently reboot the machine.
- [ ] Btrfs/Snapper restore points are created and a real restore is tested.
- [ ] User data is kept separate from system rollback wherever possible.
- [ ] Recovery is tested after an interrupted update and a failed boot.

## Installer and image

- [ ] Base package manifest is reproducible and reviewed.
- [ ] Calamares configuration and partition presets are reviewed.
- [ ] UEFI boot and supported filesystem layouts are tested.
- [ ] Secure Boot claims match actual signing and enrollment behavior.
- [ ] ISO boots in a clean VM without network access where feasible.
- [ ] Installation, first boot, user creation, networking, updates, and recovery
      are tested in a VM.
- [ ] Installation is tested on representative physical hardware.
- [ ] Checksums and release artifacts are generated and verified.

## Release decision

Do not publish a stable release while any critical boot, installer, update,
privilege, data-loss, or recovery test is unverified. Mark known limitations
clearly in release notes.
