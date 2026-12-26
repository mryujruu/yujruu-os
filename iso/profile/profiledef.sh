#!/usr/bin/env bash
# Archiso profile for the first UEFI/GPT Yujruu OS installer image.
# Keep this profile aligned with the official archiso README.profile.rst.
iso_name="yujruu"
iso_label="YUJRuu_$(date --date="@${SOURCE_DATE_EPOCH:-$(date +%s)}" +%Y%m)"
iso_publisher="Yujruu OS"
iso_application="Yujruu OS Live and Installer"
iso_version="$(date --date="@${SOURCE_DATE_EPOCH:-$(date +%s)}" +%Y.%m.%d)"
install_dir="yujruu"
buildmodes=('iso')
bootmodes=('uefi.grub')
arch="x86_64"
pacman_conf="pacman.conf"
airootfs_image_type="squashfs"
airootfs_image_tool_options=('-comp' 'xz' '-Xbcj' 'x86' '-b' '1M' '-Xdict-size' '1M')
declare -A file_permissions=(

  ["/etc/shadow"]="0:0:400"
  ["/etc/sudoers"]="0:0:440"
  ["/etc/sudoers.d/10-yujruu-live"]="0:0:440"
  ["/root"]="0:0:750"
  ["/home/live"]="1000:1000:750"
  ["/usr/local/libexec/yujruu-create-live-user"]="0:0:755"
)
