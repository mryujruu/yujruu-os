# Phase 8 — Distribution and ISO Acceptance

**Status:** UEFI/GRUB Archiso profile, package layout, Calamares configuration, package recipes, and profile-validation workflow are authored. ISO creation and installation are deliberately deferred until the final project stage. No ISO artifact or runtime success is claimed.

## Implemented source

- Archiso x86_64 profile with a UEFI GRUB boot mode, SquashFS root image, package list, and profile-specific pacman configuration.
- GRUB live-ISO menu entry using the Archiso template variables and Linux Zen kernel/initramfs paths.
- A minimal Archiso initramfs drop-in using the upstream baseline hook sequence (`base`, `udev`, `modconf`, `archiso`, `block`, `filesystems`); PXE/NBD/NFS boot support is intentionally not advertised.
- SDDM live-session configuration and a Yujruu Hyprland Wayland session entry using the current `start-hyprland` wrapper.
- A `systemd-sysusers` definition creates the `live` account (UID 1000, matching primary group, wheel membership) during system startup. A `systemd-tmpfiles` rule creates the private home and copies the Hyprland skeleton from `/etc/skel`; `profiledef.sh` fixes the home ownership and permissions.
- A current Hyprland Lua configuration staged into `/etc/skel/.config/hypr/hyprland.lua`; it starts the installed Yujruu Shell path, awww wallpaper daemon, PolicyKit agent, and user Core service. The legacy `hyprland.conf` file is not used by current Hyprland.
- Runtime dependencies for the existing code paths, including awww, GTK desktop-entry launching, Qt5Compat GraphicalEffects, the X11 SDDM greeter, PipeWire ALSA compatibility, AMD/Intel CPU microcode, and FAT32 formatting tools for the EFI system partition. The live mkinitcpio profile includes the `microcode` hook so the installed microcode packages are incorporated into the live initramfs.
- Calamares settings, branding, manual GPT partitioning defaults, Btrfs filesystem preference, GRUB bootloader configuration, SDDM selection, and pacman target package operations. The Yujruu package is installed before the users module so the new account receives the Hyprland Lua skeleton.
- A local-install slot for the versioned Yujruu OS package artifact. The ISO build refuses to proceed if that package artifact is missing.
- A separate Calamares package input indexed into a temporary local pacman repository for Archiso. The ISO build refuses to proceed if that artifact is missing.
- Python wheel packaging metadata and an Arch PKGBUILD template.
- A layout installer that places the Python package, QML applications, shell, wallpapers, desktop entries, user systemd unit, Hyprland Lua skeleton, Yujruu Wayland session entry, target SDDM X11 greeter configuration, and fixed update helper into their expected locations.
- Recovery Center and Update Center desktop applications; the Update Center launches only a fixed no-argument root helper through PolicyKit and retains pacman's interactive transaction prompt.
- An ISO build script that uses a copied profile, unique temporary work directories, a separate output directory, and no automatic work-directory deletion.

## Explicit constraints and limitations

- The first profile targets x86_64 UEFI with GRUB. BIOS and non-x86_64 boot paths are not claimed.
- Manual partitioning is the only installer path configured. No automatic disk erase or automatic partition layout is enabled.
- The live ISO's passwordless sudo rule is limited to the live user overlay; it must not be copied into the installed target package.
- The development workflow validates the profile and staged package layout automatically. The ISO build job is gated behind a manual workflow dispatch with `build_iso=true`; do not opt in until the final project stage.
- The development CI can build the Yujruu package from a checked-out commit when the ISO gate is explicitly enabled. Public releases must switch to a signed, immutable source tag and verify package provenance.
- Calamares is built from a vendored, version-pinned recipe with a SHA-256-verified upstream source archive. The recipe is based on the AUR package and must be reviewed again before every release.
- Package availability and names are checked by the Archiso build workflow. The workflow builds the vendored Calamares recipe in a clean Arch container and injects the resulting package through a temporary local repository; it does not dynamically execute arbitrary AUR recipes.
- The Calamares sequence, package operations, SDDM autologin, live-user creation, GRUB installation, and Btrfs behavior are source configuration only until tested in a VM.
- Secure Boot is not enabled or claimed.
- The build script intentionally retains temporary profile/work directories after success or failure. Inspect mount state before manually removing any Archiso work directory.
- The Yujruu PKGBUILD still declares an unknown project license. Development CI may build an internal test image, but public redistribution is blocked until the project owner chooses and adds a license.

## Automated verification

Latest integrated Phase 8 source head: `e55acd0dba6053b401bdf4c30cc0b86a788f6106` (the subsequent status-only commit does not change build inputs).

- Python Tests: **285 passed, 223 subtests passed**.
- Python compilation/quality checks and Hyprland Lua syntax validation passed.
- QML parsing passed. Ubuntu CI does not include Quickshell's QML modules, so unresolved Quickshell type/import warnings are expected and runtime validation remains required.
- Distribution profile and staged package-layout validation passed.
- Yujruu OS package `0.1.0-1` and Calamares package `3.4.2-2` both built successfully in the Arch container.
- ISO build job was skipped intentionally; no ISO was created.
- A non-fatal fakeroot diagnostic appeared during package construction, but makepkg completed and the expected package artifacts were verified by the workflow.

## Deferred runtime/release test gate

The following steps are intentionally not part of current source-audit work. Start them only after source review, automated checks, and the user's real-device testing are complete.

1. Build the ISO on a supported Arch Linux host using the current Archiso toolchain.
2. Verify the ISO checksum and boot it in a clean UEFI VM.
3. Verify live SDDM login, Hyprland startup, Quickshell Shell, network, audio, and display scaling.
4. Run Calamares using manual partitioning only; install to a disposable GPT/Btrfs VM disk.
5. Verify GRUB installation, first boot, user creation, SDDM login, Core D-Bus service, desktop applications, and network/audio services.
6. Verify Btrfs/Snapper snapshot creation and a tested rollback/recovery path on the disposable VM.
7. Test a clean upgrade path and recovery after an interrupted package transaction.
8. Test representative physical hardware and a second VM configuration before release.
9. Verify that live-only autologin and passwordless sudo settings do not exist in the installed target.
10. Review licenses, package versions, ISO size, checksums, and release documentation.

Never run installer or rollback tests against the user's daily-use disk. Use disposable VM disks and snapshots.
