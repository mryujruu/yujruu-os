# Arch package

`packaging/PKGBUILD` builds the `yujruu-os` package from the clean source checkout that contains the PKGBUILD. This is the reproducible development-CI path; the package is not yet a public release artifact.

The package installs the Python wheel, QML application/shell trees, desktop entries, wallpapers, user systemd unit, and command wrappers. The ISO workflow builds this package before invoking Archiso.

Calamares is built from the reviewed, version-pinned recipe at `packaging/aur/calamares/PKGBUILD`. That recipe pins Calamares 3.4.2 and verifies the upstream source archive with SHA-256. The ISO workflow builds it separately and indexes the resulting package in a temporary local pacman repository.

Before cutting a public release:
- The project owner must choose and add the project license; the current PKGBUILD intentionally uses `license=('unknown')` and is not release-ready.
- Create a signed, immutable source tag and update the package build to consume that exact tag.
- Verify all dependency names and versions against the target Arch repositories.
- Inspect both package contents and package metadata.
- Review the Calamares source recipe, dependencies, and upstream license independently.
- Publish package checksums and provenance with the release.
