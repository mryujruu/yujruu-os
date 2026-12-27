# Yujruu OS package manifests

- `iso/profile/packages.x86_64` is the Archiso live-image package list. It includes the Archiso-required `mkinitcpio` and `mkinitcpio-archiso` packages.
- `packages/target.x86_64` is the Calamares target-install package list. It includes AMD/Intel microcode, `dosfstools` for EFI FAT32 formatting, and `pipewire-alsa` compatibility alongside the core desktop stack.
- `packages/optional.txt` lists optional utilities that must remain capability-detected.
- `packages/aur.txt` lists separately reviewed AUR inputs. The initial ISO build does not build AUR packages; it accepts the Calamares package as a separately built artifact and injects it into a temporary local pacman repository.

Review package availability against the current Arch repositories before each ISO build. Do not add an AUR package to the Archiso pacman package list unless the build script provides it through the local repository.
