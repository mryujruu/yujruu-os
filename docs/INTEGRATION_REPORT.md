# Unified Shell Integration Report

Date: 2026-12-27  
Integration branch: `work/unified-shell-integration-2026-12-27`  
Base branch: `work/source-audit-recovery-manifest-hardening-2026-12-26`  
Pull request: [#15](https://github.com/mryujruu/yujruu-os/pull/15)

## Preservation gate

The independent GitHub Actions backup completed successfully before integration work continued. The downloadable artifact contains a Git mirror, complete-history bundle, PR metadata, and ref manifests. GitHub Actions verified mirror/bundle parity; the downloaded ZIP digest and bundle were independently verified. See `docs/BACKUP_REPORT.md`.

## Integration strategy

The selected source-audit branch is the latest coherent descendant of the Phase 8 stack. Phases 1–8 are stacked, so replaying or merging every phase branch again would duplicate history and risk reintroducing older implementations. The integration branch preserves the canonical stacked implementation and ports only unique behavior found missing in the selected base.

No original branch was merged or rewritten. No merge to `main` occurred.

## Source inspection

- Inspected `shell/main.qml`: the composition root imports Launcher, Wallpaper Center, Settings, shared components, and shared services.
- Inspected shared ThemeService, NotificationService, WindowService, QuickSettingsPanel, desktop adapters, Core D-Bus contract/daemon, and experience-mode persistence.
- Confirmed Quick Settings uses a concrete Python adapter path with capability-aware error/unavailable reporting.
- Confirmed theme, notification, and window services are shared from the shell composition root.
- Confirmed Daily and Hybrid Gaming state is persisted by Core; Full Experience Switch is read by the shell from XDG state.
- Confirmed source-level modular composition; no attempt was made to turn `shell/main.qml` into a monolith.

## Unique behavior ported

A focused comparison against the divergent Phase 1 stabilization branch identified two compatibility regressions:
1. Desktop Entry `Exec=` parsing did not correctly skip the `env` wrapper and its unset flags/environment assignments.
2. Launcher categories did not read the packaged legacy assignments when the user's XDG assignment file did not yet exist.

Both behaviors were restored without reverting the hardened implementation. Four regression tests cover the compatibility paths. New category writes remain in the private XDG user config; the legacy file is read-only fallback.

A focused Phase 8 alternative-branch review also recovered relevant package coverage omitted from the newer profile: AMD/Intel CPU microcode, `dosfstools` for EFI FAT32 formatting, and `pipewire-alsa`. These are now included in the ISO and target manifests, Calamares package operations, the Yujruu package recipe, package-resolution CI, and distribution tests. The live mkinitcpio profile enables the microcode hook. BIOS/Syslinux and an unconfigured optional iwd backend were deliberately not copied into the UEFI/GRUB-only profile.

## CI on integration source commit

The integration source head `6b795c3a` has successful hosted checks:
- Python test suite: success.
- Python quality: success, including Python compilation, Bash/PKGBUILD syntax, Hyprland Lua syntax, unit tests.
- QML validation: all QML files parsed successfully (syntax-only validation).

These are source/CI checks, not a runtime guarantee.

## Remaining work

- Exhaustive unique-commit and per-file review of all divergent audit/release/legacy branches.
- Quickshell runtime loading and real Hyprland session acceptance.
- D-Bus live lifecycle, notification ownership coexistence, hardware controls, monitor hotplug, session shutdown/restart.
- End-to-end wallpaper scheduler behavior and restart tests.
- Disposable VM acceptance for recovery/update/installer paths is outside this source integration stage; ISO build remains prohibited.

## Current status

The integration branch has a coherent phase-stack base, a verified independent backup artifact, two focused compatibility ports with regression tests, and passing source-level CI. It is **not yet runtime-verified**, and historical unique-work review is not complete.
