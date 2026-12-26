#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
PROFILE_SOURCE="$ROOT_DIR/iso/profile"
PACKAGE_FILE="${YUJRuu_PACKAGE_FILE:-$ROOT_DIR/packaging/yujruu-os-0.1.0-1-any.pkg.tar.zst}"
CALAMARES_PACKAGE_FILE="${YUJRuu_CALAMARES_PACKAGE_FILE:-$ROOT_DIR/packaging/calamares.pkg.tar.zst}"
OUTPUT_DIR="${1:-$ROOT_DIR/build/iso}"

if [[ "${EUID:-$(id -u)}" -ne 0 ]]; then
    printf 'Build the ISO from an elevated Archiso build shell (for example, sudo).\n' >&2
    exit 1
fi
command -v repo-add >/dev/null 2>&1 || {
    printf 'repo-add is not installed. Install pacman-contrib on the build host.\n' >&2
    exit 1
}
command -v mkarchiso >/dev/null 2>&1 || {
    printf 'mkarchiso is not installed. Install the Archiso build dependencies first.\n' >&2
    exit 1
}
[[ -d "$PROFILE_SOURCE" ]] || {
    printf 'Archiso profile is missing: %s\n' "$PROFILE_SOURCE" >&2
    exit 1
}
[[ -f "$CALAMARES_PACKAGE_FILE" ]] || {
    printf 'Build the Calamares package first; expected artifact: %s\n' "$CALAMARES_PACKAGE_FILE" >&2
    exit 1
}
[[ -f "$PACKAGE_FILE" ]] || {
    printf 'Build the Yujruu package first; expected artifact: %s\n' "$PACKAGE_FILE" >&2
    exit 1
}

mkdir -p "$OUTPUT_DIR"
if find "$OUTPUT_DIR" -maxdepth 1 -type f -name 'yujruu-*.iso' -print -quit | grep -q .; then
    printf 'Output directory already contains a Yujruu ISO; choose a new output directory.\n' >&2
    exit 1
fi

PROFILE_WORK="$(mktemp -d "${TMPDIR:-/tmp}/yujruu-profile.XXXXXX")"
WORK_DIR="$(mktemp -d "${TMPDIR:-/tmp}/yujruu-archiso-work.XXXXXX")"
cp -a "$PROFILE_SOURCE/." "$PROFILE_WORK/"
DESTDIR="$PROFILE_WORK/airootfs" bash "$ROOT_DIR/scripts/install-layout.sh"
LOCAL_REPO="$PROFILE_WORK/localrepo"
mkdir -p "$LOCAL_REPO"
install -Dm644 "$CALAMARES_PACKAGE_FILE" "$LOCAL_REPO/$(basename "$CALAMARES_PACKAGE_FILE")"
repo-add "$LOCAL_REPO/yujruu-local.db.tar.gz" "$LOCAL_REPO/$(basename "$CALAMARES_PACKAGE_FILE")"
printf '\n[yujruu-local]\nSigLevel = Optional TrustAll\nServer = file://%s\n' "$LOCAL_REPO" >> "$PROFILE_WORK/pacman.conf"
install -Dm644 "$PACKAGE_FILE" "$PROFILE_WORK/airootfs/usr/share/calamares/packages/$(basename "$PACKAGE_FILE")"

printf 'Profile copy: %s\n' "$PROFILE_WORK"
printf 'Archiso work directory: %s\n' "$WORK_DIR"
printf 'ISO output directory: %s\n' "$OUTPUT_DIR"
printf 'Temporary profile and work directories are intentionally retained for inspection.\n'

mkarchiso -v -w "$WORK_DIR" -o "$OUTPUT_DIR" "$PROFILE_WORK"
