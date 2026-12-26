# Building the Yujruu OS ISO

The initial profile targets **x86_64 UEFI with GRUB**. It does not claim BIOS or Secure Boot support.

## Host requirements

- A supported Arch Linux build host.
- Current `archiso` / `mkarchiso` and `pacman-contrib` (`repo-add`).
- `makepkg`, `git`, and the build dependencies declared in `packaging/PKGBUILD`.
- Enough free disk space for the package cache, profile copy, Archiso work tree, and ISO output.

## Build sequence

1. Review the package lists in `iso/profile/packages.x86_64` and `packages/target.x86_64` against the current Arch repositories.
2. Build the Yujruu package from the clean checkout using `makepkg --cleanbuild` in `packaging/`.
3. Build the pinned Calamares recipe using `makepkg --cleanbuild` in `packaging/aur/calamares/`.
4. Copy the Calamares package to `packaging/calamares.pkg.tar.zst`; the Yujruu package is emitted into `packaging/` by makepkg.
5. Run `sudo bash scripts/build-iso.sh [output-directory]`.
6. Inspect the retained profile copy and Archiso work directory. The build script intentionally does not remove them.

The GitHub Actions workflow performs these package builds and the Archiso build inside a clean Arch Linux container. Its ISO artifact is a development build, not a public release.

The build script copies the profile to a temporary directory, installs the project layout into that copy, indexes the Calamares package in a temporary local repository, adds the Yujruu package for Calamares, and invokes `mkarchiso`. It refuses to start if either package artifact is missing and refuses an output directory that already contains a Yujruu ISO.

The Calamares mount configuration explicitly creates the `@`, `@home`, `@cache`, and `@log` Btrfs subvolumes and writes their mount entries through the mount/fstab modules. After packages and the selected user are created, a target-chrooted shellprocess adds the user to `wheel`; on Btrfs roots it creates the `root` Snapper configuration, grants the `wheel` group access through ACL synchronization, and enables the Snapper timeline and cleanup timers. Ext4 installs intentionally skip Snapper setup, so the Btrfs/Snapper-dependent update and rollback features remain unavailable on that filesystem. The installed system receives a password-authenticated `%wheel` sudoers rule; the live ISO's passwordless live-user rule is not installed into the target system.

The Yujruu PKGBUILD currently uses `license=('unknown')`. The project owner must choose and add a license before public redistribution; the development ISO is not a release.

## Testing

Boot the resulting ISO in a disposable UEFI VM first. Use a disposable GPT disk for Calamares testing. Do not select a daily-use disk. See [Phase 8 Acceptance](../docs/PHASE_8_ACCEPTANCE.md) for the full test matrix.
