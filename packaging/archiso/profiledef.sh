#!/usr/bin/env bash

iso_name="yujruu"
iso_label="YUJRUU_$(date +%y%m)"
iso_publisher="Yujruu OS"
iso_application="Yujruu OS developer preview"
iso_version="$(date +%Y.%m.%d)"
install_dir="arch"
buildmodes=('iso')
bootmodes=('bios.syslinux' 'uefi-iso.grub')
arch="x86_64"
pacman_conf="pacman.conf"
airootfs_image_type="squashfs"
airootfs_image_tool_options=('-comp' 'xz' '-Xbcj' 'x86')

file_permissions=(
  ["/etc/shadow"]="0:0:400"
)
