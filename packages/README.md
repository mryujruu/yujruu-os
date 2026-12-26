# Yujruu OS package manifests

- `iso/profile/packages.x86_64` is the Archiso live-image package list. It includes the Archiso-required `mkinitcpio` and `mkinitcpio-archiso` packages.
- `packages/target.x86_64` is the Calamares target-install package list.
- `packages/optional.txt` lists optional utilities that must remain capability-detected.
- `packages/aur.txt` is an audit-only list. AUR packages are not built or installed by the initial ISO script.

Review package availability against the current Arch repositories before each ISO build. Do not add an AUR package to the Archiso pacman package list.
