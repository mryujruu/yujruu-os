# Yujruu OS — Pre-Device Test Checklist

This checklist is for the owner's real-device acceptance after source fixes and CI are stable. It is not permission to install the OS, repartition disks, or perform recovery/rollback operations on the daily-use system.

## Before starting

- [ ] Preserve a known-good boot path and current system backup.
- [ ] Confirm the test branch/commit and package version being evaluated.
- [ ] Confirm the test uses the intended display manager/session entry.
- [ ] Keep a recovery route available; do not replace the current boot configuration as part of a smoke test.
- [ ] Record the exact hardware, monitor layout, kernel, Hyprland, Quickshell, Qt, and package versions.
- [ ] Do not test ISO installation or destructive recovery on the primary disk.

## Session startup and shutdown

- [ ] Start the Yujruu Wayland session from SDDM.
- [ ] Confirm Hyprland starts without Lua/config errors.
- [ ] Confirm the Quickshell ShellRoot starts once and remains responsive.
- [ ] Confirm Core user service starts, owns the expected D-Bus name, and responds to Ping/capabilities.
- [ ] Confirm clean logout, session restart, and Core daemon restart behavior.
- [ ] Confirm no duplicate shell, monitor, notification, or wallpaper scheduler processes accumulate.

## Desktop and navigation

- [ ] Open/close Launcher using its configured shortcut.
- [ ] Search installed applications, navigate categories/planets, and launch representative desktop entries.
- [ ] Verify hidden/NoDisplay user overrides suppress system desktop entries.
- [ ] Verify custom collections add/remove/reorder and persist across restarts.
- [ ] Verify Dock icons, active indicators, window focus, previews, and power menu.
- [ ] Verify Dynamic Island, Edge Panel, Quick Settings, Session Drawer, Workspace Overview, Smart Layouts, and optional widgets.
- [ ] Verify keyboard navigation, focus behavior, reduced motion, and accessibility at the actual display scale.

## Appearance and wallpaper

- [ ] Verify Deep Dark and other theme presets load with readable contrast.
- [ ] Change accent/theme and confirm all shell surfaces update consistently.
- [ ] Verify theme preview/cancel and persistence.
- [ ] Preview a wallpaper, cancel, and confirm the previous wallpaper and appearance are restored.
- [ ] Confirm a wallpaper only commits after explicit confirmation.
- [ ] Verify local library, collections, playlists, favorites, and scheduling.
- [ ] Verify awww startup, transitions, missing-image behavior, quiet hours, and restart persistence.

## System controls and hardware

- [ ] Verify NetworkManager status and Wi-Fi control.
- [ ] Verify Bluetooth status and adapter availability.
- [ ] Verify PipeWire output/input enumeration and explicit default-device switching.
- [ ] Verify volume and microphone mute/level controls.
- [ ] Verify brightness only where supported; unavailable controls must be reported honestly.
- [ ] Verify power-profile capability reporting and Balanced/Performance/Power Saver switching where supported.
- [ ] Verify multi-monitor enumeration, scaling, hotplug, focus, and panel placement.
- [ ] Verify CPU, memory, GPU, storage, battery, and system-health values against trusted system tools.

## Notifications, clipboard, and screenshots

- [ ] Verify D-Bus notification ownership and coexistence with any existing notification daemon.
- [ ] Verify notification popup, center, history, clear, and Do Not Disturb behavior.
- [ ] Verify clipboard history is user-triggered, bounded, private, and does not poll in the background.
- [ ] Verify text copy/restore and unsupported content handling.
- [ ] Verify fullscreen and region screenshots, output directory permissions, and optional clipboard copy.

## Recovery and updates — non-destructive checks only

- [ ] Create a user configuration backup of a disposable test folder.
- [ ] Confirm backup listing ignores malformed manifests and reports valid archives.
- [ ] Stage a restore and inspect the conflict list without applying it to valuable data.
- [ ] Verify Update Center capability/preflight/status display without starting a package transaction.
- [ ] Do not perform actual Snapper rollback or package update interruption tests on the daily-use installation.

## Record results

For each item, record: pass/fail/not available, exact steps, logs, package/commit SHA, and whether the result is reproducible. A source/CI pass must not be upgraded to “runtime verified” without direct evidence.
