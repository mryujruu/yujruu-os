# Calamares integration status

Calamares is **not bundled or enabled** by the initial Archiso profile.

The project must first maintain and review a reproducible, signed package source
for Calamares and its Arch-specific modules. The upstream Arch repositories do
not provide a supported Calamares package in the verified package inventory,
so adding an unpinned AUR build or silently downloading PKGBUILDs during ISO
creation would make the installer supply chain non-reproducible.

Before enabling Calamares:

1. Select and pin a maintained package source and commit.
2. Review PKGBUILD sources, checksums, licenses, dependencies, and install hooks.
3. Build it in a clean chroot and publish it through a project-controlled
   signed repository.
4. Add a complete, tested module sequence and branding configuration.
5. Test UEFI/GPT, BIOS where supported, Btrfs subvolumes, bootloader setup,
   encryption choices, failure recovery, and preservation of existing data
   in disposable virtual machines.

No live partitioning or installation action is enabled by this scaffold.
