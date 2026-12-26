# Building the Yujruu OS ISO

The initial profile targets **x86_64 UEFI with GRUB**. It does not claim BIOS or Secure Boot support.

## Host requirements

- A supported Arch Linux build host.
- Current `archiso` / `mkarchiso` and `pacman-contrib` (`repo-add`).
- `makepkg`, `git`, and the build dependencies declared in `packaging/PKGBUILD`.
- Enough free disk space for the package cache, profile copy, Archiso work tree, and ISO output.

## Build sequence

1. Review the package lists in `iso/profile/packages.x86_64` and `packages/target.x86_64` against the current Arch repositories.
2. Build the versioned Yujruu package from a release tag using `packaging/PKGBUILD`.
3. Build a reviewed Calamares package separately; it is injected through a temporary local pacman repository.
4. Place the Yujruu package at `packaging/yujruu-os-0.1.0-1-any.pkg.tar.zst` and the Calamares package at `packaging/calamares.pkg.tar.zst`, or set `YUJRuu_PACKAGE_FILE` and `YUJRuu_CALAMARES_PACKAGE_FILE`.
5. Run `sudo bash scripts/build-iso.sh [output-directory]`.
6. Inspect the retained profile copy and Archiso work directory. The build script intentionally does not remove them.

The build script copies the profile to a temporary directory, installs the project layout into that copy, indexes the Calamares package in a temporary local repository, adds the Yujruu package for Calamares, and invokes `mkarchiso`. It refuses to start if either package artifact is missing and refuses an output directory that already contains a Yujruu ISO.

## Testing

Boot the resulting ISO in a disposable UEFI VM first. Use a disposable GPT disk for Calamares testing. Do not select a daily-use disk. See [Phase 8 Acceptance](../docs/PHASE_8_ACCEPTANCE.md) for the full test matrix.
