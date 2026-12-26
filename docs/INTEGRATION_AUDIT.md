# Yujruu OS — Integration Audit

**Checkpoint:** 2026-12-26  
**Baseline:** Phase 8 integrated branch head `401d1b2e0244ea9cbd97f41bafcdf3ee8ea9e209`  
**Audit fix branch:** `work/source-audit-recovery-manifest-hardening-2026-12-26`

This document records source-level call-chain inspection. “Source traced” does not mean the chain has been exercised in a running Quickshell/Hyprland session.

## Critical integration chains

| Feature | Source chain inspected | Automated evidence | Runtime status |
|---|---|---|---|
| Core daemon | user systemd unit → `core.daemon` → dbus-next session bus → Core D-Bus methods → experience-mode service | Core IPC and experience-mode tests are part of the Python suite; latest full suite passed on the fix branch | Not tested in a live user session |
| Experience switch | Settings panel → Core CLI/D-Bus client → versioned state → capability-aware power-profile adapter | Experience-mode tests and Python quality workflow passed | Not tested against live power-profiles-daemon |
| Launcher | Launcher QML → app scanner → XDG desktop entries → gtk-launch; custom-list QML → custom-list backend | Launcher scanner/category/custom-list tests are in the full suite | Not tested with the actual installed app set |
| Wallpaper | Wallpaper Center QML → wallpaper backend and library → Chromatic/appearance state → awww adapter; scheduler → library due-check → apply; Cancel restores the previous image or clears to the restored theme canvas if no prior image existed | Wallpaper storage/library/scheduler/chromatic tests are in the full suite | awww, transitions, preview rollback, and schedule lifecycle not tested in the target session |
| Notifications | Quickshell NotificationService → D-Bus notification ownership inspection → Notification Center/Popups and DND state | Notification-owner and integration tests are in the full suite | D-Bus ownership and coexistence with other notification daemons not tested live |
| Quick Settings | QuickSettings QML → desktop integration adapter → NetworkManager, PipeWire/WirePlumber, BlueZ, brightness and power-profile commands | Desktop integration tests are in the full suite | Real device availability, switching, and error feedback not tested |
| Session actions | Session Drawer → allowlisted session-actions adapter → loginctl/systemctl | Session action tests are in the full suite | Lock/logout/suspend/reboot/shutdown not tested in the target session |
| Recovery | Recovery Center → recovery CLI → manifest validation → staging → conflict review → confirmed merge with pre-restore backup and rollback | Recovery/config-backup tests passed; manifest enumeration regression fixed in PR #14 | Real user-data restore remains unverified; privileged rollback is VM-deferred |
| Update Center | Update Center → fixed no-argument PolicyKit helper → root update coordinator → Btrfs/Snapper preflight → interactive pacman transaction → journal/post-snapshot | Update coordinator, snapshot, and update-center tests are in the full suite | Must be tested only in a disposable Btrfs VM, not on the owner's daily-use system |
| Screenshot | Screenshot QML → screenshot helper → grim/slurp → private output file → optional wl-copy | Screenshot tests are in the full suite | Real compositor capture and clipboard behavior not tested |
| Clipboard | Clipboard QML → clipboard helper → wl-paste/wl-copy → bounded private local history | Clipboard tests are in the full suite | Real Wayland clipboard behavior and privacy expectations not tested |
| Packaging/session | PKGBUILD → Python wheel → install-layout script → QML/core assets, systemd unit, Hyprland skeleton, SDDM session and fixed helper | Install-layout and distribution-profile tests passed; package validation run is recorded in PHASE_STATUS | Installed package/session startup not tested |
| ISO/installer | Archiso profile → staged package artifacts → Calamares config/modules → target package operations | Profile validation passed; ISO build job skipped | ISO boot and installation remain explicitly deferred |

## Cross-cutting contracts to preserve

- Core logic must remain outside presentation QML; QML should call fixed, documented adapters.
- Privileged update/recovery operations must not be exposed as arbitrary shell execution.
- Capability detection must distinguish unavailable controls from healthy/zero values.
- State writes must remain validated, private where user data is involved, and atomic where appropriate.
- Restore and rollback must never be exercised against the primary installation during remote work.
- The launcher must use discovered desktop entries and an allowlisted launch path rather than accepting arbitrary commands.
- The unified shell must reuse shared Theme, Window, and Notification services rather than spawning duplicate monitors.

## Remaining integration verification

1. Complete manual QML-to-backend review for every panel and application action.
2. Verify every UI action has loading, success, unavailable, and failure feedback.
3. Verify startup ordering and service lifecycle across ShellRoot, Core, notifications, and wallpaper scheduling.
4. Verify multi-monitor and hotplug behavior.
5. Verify actual package-installed paths and entrypoints in a disposable environment.
6. Leave privileged update recovery, Btrfs rollback, ISO boot, and Calamares installation to the deferred VM plan.
