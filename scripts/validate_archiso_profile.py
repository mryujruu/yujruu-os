#!/usr/bin/env python3
"""Validate the repository-owned Archiso profile without building or modifying a host."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT / "packaging" / "archiso"
REQUIRED_PACKAGES = {
    "base",
    "linux",
    "linux-firmware",
    "grub",
    "syslinux",
    "mkinitcpio",
    "mkinitcpio-archiso",
    "efibootmgr",
    "hyprland",
    "quickshell",
    "sddm",
    "xorg-server",
    "xorg-xauth",
    "python",
    "python-pillow",
    "python-dbus-next",
    "networkmanager",
}
REQUIRED_FILES = (
    PROFILE / "profiledef.sh",
    PROFILE / "pacman.conf",
    PROFILE / "packages.x86_64",
    PROFILE / "airootfs" / "etc" / "hostname",
    PROFILE / "airootfs" / "etc" / "locale.conf",
    PROFILE / "airootfs" / "etc" / "sddm.conf.d" / "10-yujruu.conf",
    PROFILE / "syslinux" / "archiso_sys-linux.cfg",
    PROFILE / "grub" / "grub.cfg",
)


def validate() -> list[str]:
    errors: list[str] = []
    for path in REQUIRED_FILES:
        if not path.is_file():
            errors.append(f"Missing required profile file: {path.relative_to(ROOT)}")

    package_file = PROFILE / "packages.x86_64"
    if package_file.is_file():
        packages = [
            line.strip()
            for line in package_file.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        ]
        duplicates = sorted({name for name in packages if packages.count(name) > 1})
        missing = sorted(REQUIRED_PACKAGES - set(packages))
        if duplicates:
            errors.append(f"Duplicate package entries: {', '.join(duplicates)}")
        if missing:
            errors.append(f"Required packages missing: {', '.join(missing)}")
        if any(not re.fullmatch(r"[A-Za-z0-9@._+-]+", name) for name in packages):
            errors.append("Package manifest contains an invalid package token")

    profile_def = PROFILE / "profiledef.sh"
    if profile_def.is_file():
        content = profile_def.read_text(encoding="utf-8")
        required_tokens = (
            'iso_name="yujruu"',
            'arch="x86_64"',
            "buildmodes=('iso')",
            "bootmodes=('bios.syslinux' 'uefi.grub')",
            'iso_label="YUJRUU_$(date +%y%m)"',
        )
        for token in required_tokens:
            if token not in content:
                errors.append(f"profiledef.sh is missing required declaration: {token}")
        if "airootfs_image_type=" not in content:
            errors.append("profiledef.sh must define airootfs_image_type")

    return errors


if __name__ == "__main__":
    problems = validate()
    if problems:
        for problem in problems:
            print(f"ERROR: {problem}")
        raise SystemExit(1)
    print("Archiso profile structure and required package manifest are valid.")
