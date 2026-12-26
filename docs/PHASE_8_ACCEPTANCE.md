# Phase 8 — Distribution and ISO Acceptance

**Implementation branch:** `work/distribution-iso-release-phase-8-2026-12-26`
**Status:** Initial Archiso profile and automated profile validation are being established. This is not a release-ready ISO.

## Implemented in this phase

- Initial x86_64 Archiso profile with BIOS/UEFI boot targets.
- Explicit package manifest for the Hyprland + Quickshell desktop and required runtime integrations.
- Minimal live-image identity, locale, and SDDM configuration.
- A project-owned package/profile validator and CI build path.
- Calamares supply-chain decision documented; it is not bundled from an unpinned AUR source and no installer can modify disks.

## Release blockers / intentionally not claimed

- The profile does not yet install or launch the complete Yujruu desktop shell from a packaged application tree.
- Calamares is not integrated or enabled. A signed, reproducible package source and complete tested installer configuration are prerequisites.
- The repository has no LICENSE file. Do not redistribute the software or publish a release image until the project owner selects and adds an explicit license.
- No Yujruu OS binary package is built yet; packaging the application tree is blocked on the licensing decision and a reviewed install layout.
- No signed release repository, package signing policy, update channel, or release signing pipeline exists yet.
- GRUB/SDDM configuration is a starting point, not proof of successful boot or login on target hardware.
- Secure Boot signing, encryption, Btrfs subvolume layout, rollback UX, hardware compatibility, and upgrade migration are not certified.
- No release version, checksum, signature, or stable ISO is published by this branch.

## Automated checks

At commit `a130a159b3c99c0caed17943368b5880f7cbd2b8`:
- Python Tests run `51922822439`: 237 passed, 149 subtests passed.
- Python quality run `51922822430`: Python compilation, Bash syntax, unit tests, and QML parsing passed.
- Archiso profile validation and profile shell syntax passed in run `51922822474`.
- The ISO build step in run `51922822474` was still running when this checkpoint was recorded.

The SDDM greeter configuration and Xorg package list were hardened after that checkpoint. CI must be rerun on the final head before the profile is considered source-verified.

The ongoing checks validate profile structure and attempt an Archiso build; they do not replace a boot test in QEMU or on physical hardware.

## Target-system test gate

- Build the ISO from a clean Arch Linux container/VM and record exact artifact hash.
- Boot in QEMU with UEFI and BIOS; verify boot menu and live environment.
- Verify no root auto-login or passwordless privilege escalation is introduced.
- Verify NetworkManager, PipeWire, Bluetooth, SDDM, Hyprland, Quickshell, and portals with missing-hardware graceful states.
- Test on representative AMD and Intel graphics and different display configurations.
- Verify live user creation and session startup before enabling a graphical live login.
- Validate package provenance, dependency closure, licenses, and reproducible build inputs.
- Only after a separately reviewed Calamares package and configuration exist, test installs in disposable VMs across supported disk layouts.
- Test upgrade, recovery, and rollback behavior without touching a primary installation.

## Safety boundary

This profile is a development artifact. Do not install it on a primary machine, run unreviewed partitioning, or treat a successful ISO build as a successful installation test.
