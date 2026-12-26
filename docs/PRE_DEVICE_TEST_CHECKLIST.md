# Yujruu OS — Pre-Device Test Checklist

**Do not install or repartition a real machine yet.** The audit branch has passing hosted source and package CI. The ISO build and disposable-VM installation gate must still pass before real-device acceptance. This checklist is for the later owner acceptance stage.

## Preconditions

- [x] Final audit PR head `0ea8555c` has passing Python tests, Python quality/QML parsing, and Arch package validation.
- [ ] A reviewed ISO artifact exists with a recorded SHA-256 and source commit.
- [ ] The same ISO has booted and installed successfully in a disposable UEFI VM.
- [ ] A known-good boot path and current system backup are available.
- [ ] The test uses a spare device or other explicitly disposable environment; never the daily-use disk.
- [ ] Record hardware, monitor layout, kernel, Hyprland, Quickshell, Qt, and package versions.

## Live session and desktop

- [ ] Boot the live ISO in the intended UEFI mode.
- [ ] Confirm SDDM, Hyprland, and Quickshell ShellRoot start without errors.
- [ ] Confirm the Core user service starts once, owns the expected D-Bus name, and responds to Ping/capabilities.
- [ ] Open/close Launcher, search installed apps, navigate categories, and launch representative desktop entries.
- [ ] Verify Dock indicators/previews, Dynamic Island, Quick Settings, Session Drawer, Workspace Overview, Smart Layouts, and widgets.
- [ ] Verify keyboard navigation, focus, reduced motion, and accessibility at the actual display scale.
- [ ] Confirm logout/restart does not leave duplicate shell, monitor, notification, or scheduler processes.

## Appearance and wallpaper

- [ ] Verify Deep Dark and other presets have readable contrast.
- [ ] Change theme/accent and confirm all shell surfaces update consistently.
- [ ] Preview a wallpaper, cancel, and confirm the prior wallpaper and appearance return.
- [ ] Confirm wallpaper commits only after explicit confirmation.
- [ ] Verify local library, collections, playlists, favorites, scheduling, quiet hours, and restart persistence.
- [ ] Verify awww startup, transitions, missing-image handling, and preview cleanup failure feedback.

## System controls and hardware

- [ ] Verify NetworkManager status and Wi-Fi controls.
- [ ] Verify Bluetooth adapter discovery and status.
- [ ] Verify PipeWire input/output enumeration and default-device switching.
- [ ] Verify volume, microphone mute/level, brightness where supported, and power profiles where supported.
- [ ] Verify multi-monitor enumeration, scaling, hotplug, focus, and panel placement.
- [ ] Compare CPU, memory, GPU, storage, battery, and system-health values with trusted system tools.

## Notifications, clipboard, and screenshots

- [ ] Verify D-Bus notification ownership and coexistence with any other notification daemon.
- [ ] Verify popup, center, history, clear, and Do Not Disturb behavior.
- [ ] Verify clipboard history is explicit, bounded, private, and not polled in the background.
- [ ] Verify text copy/restore and unsupported content handling.
- [ ] Verify fullscreen/region screenshots, output directory permissions, and optional clipboard copy.

## Non-destructive recovery checks only

- [ ] Create a backup of a disposable test folder.
- [ ] Confirm malformed manifests do not break backup enumeration.
- [ ] Stage a restore and inspect its hash-bound conflict review without applying it to valuable data.
- [ ] Verify Update Center capability/preflight/status display without starting a package transaction.
- [ ] Do not perform actual Snapper rollback or interrupted package updates on a daily-use installation.

For each item record pass/fail/not available, exact steps, logs, commit/package SHA, and whether the result is reproducible. Source/CI success must not be reported as runtime verification.
