# Arch package

`PKGBUILD` creates the `yujruu-os` package from the release tag matching `pkgver`.

The package installs the Python wheel, the QML application/shell trees, desktop entries, wallpapers, user systemd unit, and command wrappers. The ISO build script expects the generated package archive under `packaging/` by its versioned filename.

Before cutting a release:
- Create and verify the matching `v0.1.0` (or updated) source tag.
- Verify all dependency names against the current Arch repositories.
- Build with `makepkg --cleanbuild --syncdeps` on an Arch host.
- Inspect the package contents before adding the archive to an ISO profile.
