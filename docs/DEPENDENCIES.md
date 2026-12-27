# Dependency Inventory

This document separates dependencies verified from source imports from platform
integrations that still need packaging and runtime verification.

## Python runtime

| Dependency | Used by | Why | Status |
|---|---|---|---|
| Pillow (PIL) >= 9.1 | `core/wallpaper/chromatic.py`, `core/wallpaper/wallpaper.py` | Image decoding, palette extraction, EXIF orientation, thumbnail generation, and `Image.Resampling`. | Declared in `requirements.txt`; CI installs it. |
| dbus-next >= 0.2.3 | `core/daemon.py`, `core/ipc/client.py` | User-session D-Bus Core API and client. | Declared in `requirements.txt` and `pyproject.toml`; CI installs it. |
| Python standard library | `core/`, `apps/`, `scripts/` | Filesystem, JSON, subprocesses, hashing, dates, and application logic. | No pip installation required. |

## Desktop and operating-system integrations

The current codebase targets a Linux/Wayland desktop. These integrations are
not Python packages and must be handled by the distribution's package layer:

- Quickshell and Qt Quick modules used by QML applications.
- `qt6-5compat` for the `Qt5Compat.GraphicalEffects` import used by the Dock.
- `gtk3` for `gtk-launch`, which the application scanner uses to launch installed desktop entries.
- Hyprland compositor and its IPC/runtime interfaces. The target package is current Hyprland (0.55+), so the shipped session uses the Lua configuration API and `start-hyprland` wrapper; the legacy `hyprland.conf` syntax is not supported by the target version.
- systemd/systemctl for service inspection and the guarded optional-service
  controller.
- `power-profiles-daemon` (`powerprofilesctl`) plus `python-gobject` (the Arch package marks it optional but required by the CLI) for the Balanced/Performance/Power Saver adapter and Hybrid Gaming Mode; included in the target package set and enabled by the installer when available ([Arch Extra package](https://archlinux.org/packages/extra/x86_64/power-profiles-daemon/)).
- `pipewire-alsa` for ALSA compatibility on top of the PipeWire audio stack.
- `amd-ucode` and `intel-ucode` for CPU microcode support across AMD and Intel systems.
- `dosfstools` for FAT32 formatting of the EFI System Partition during installation.
- NetworkManager uses `wpa_supplicant` as its default Wi-Fi backend; `iwd` is an optional alternative that requires explicit NetworkManager backend configuration, so the default manifest does not add an unconfigured iwd daemon ([ArchWiki](https://wiki.archlinux.org/title/NetworkManager), [NetworkManager package dependencies](https://archlinux.org/packages/extra/x86_64/networkmanager/)).
- `awww` for wallpaper application and transitions.
- `xorg-server` and `xorg-xauth` for the explicitly configured X11 SDDM greeter.
- `lscpu` and `lsblk` (util-linux) plus `lspci` (pciutils) for optional Hardware Center inventory.
- `wl-paste` and `wl-copy` (wl-clipboard) for explicit Wayland clipboard operations.
- `grim` for screenshot capture and `slurp` for selected-region capture; both remain optional.

The exact package names, minimum versions, optional/required classification,
and package-provider mapping must be verified against the target Arch
repositories before an installer or ISO is declared ready.

## Optional integrations

Gaming and screenshot integrations must be capability-detected and remain
optional until their application adapters and failure behavior are implemented
and tested. Do not make the base desktop depend on optional gaming overlays,
capture editors, or third-party wallpaper providers.

## Packaging rules

1. Keep Python dependencies in `requirements.txt` and system dependencies in
   the future Arch package manifest.
2. Do not install Python packages into the system interpreter with ad-hoc
   `pip install` commands on an installed distribution.
3. Prefer distribution packages for the OS image; use a virtual environment
   only for isolated developer tooling where appropriate.
4. Record package versions and upstream licenses before release.
5. Re-run the dependency audit whenever a new import or external executable
   is introduced.
6. A dependency is not considered supported until its availability and
   behavior are verified on a clean target installation.
