# Branch Integration Map

Target branch: `work/unified-shell-integration-2026-12-27`  
Selected source lineage: `work/source-audit-recovery-manifest-hardening-2026-12-26`

## Strategy

Use the latest source-audit branch as the baseline because it is the most advanced coherent descendant of the Phase 8 stack. Do not merge every phase branch into it: the phase branches are stacked, and blindly merging them would duplicate commits and potentially reintroduce older implementations.

The independent GitHub Actions mirror/bundle backup is complete and verified. See `docs/BACKUP_REPORT.md`. The backup includes all 42 branch refs and 23 accessible PR refs from the snapshot, and exports all 15 PR records. The 20 original source refs also have matching preservation refs. No source branch has been merged or rewritten by this operation.

## Contribution destinations

| Source contribution | Destination | Decision |
|---|---|---|
| Main baseline | Integration branch ancestry | Already inherited by the selected stack; keep `main` unchanged. |
| Foundation/audit hardening (#1, #2, audit branches) | Shared core, launcher, dock, appearance and tests | Older foundation audit is behind the selected base. Project-hardening/roadmap branches diverge with 12–14 commits, but their appearance/docs/test paths have later equivalents in the selected stack; compare file behavior before porting any residual change. |
| Roadmap/integration baseline | Docs and experience-mode architecture | Ancestor of the selected phase lineage; avoid duplicate merge. |
| Phase 2 wallpaper/Chromatic | Wallpaper Center, scheduler, Chromatic service and UI | Phase 2 branch is behind the selected source-audit head. The current wallpaper library is a newer implementation; do not restore the older file over it. |
| Phase 3 settings/notifications | Shared Settings, D-Bus notifications, DND and adapters | Included in the stacked lineage; shared service ownership inspected. |
| Phase 4 advanced desktop | Dynamic Island, Quick Settings, Session Drawer, Workspace Overview, Smart Layouts, widgets | Included in the stacked lineage; runtime loading remains unverified. |
| Phase 5 reliability/recovery | Recovery Center, staged restore, Update Center and PolicyKit helper | Included in the stacked lineage; preserve guarded authorization boundaries. |
| Phase 6 core/modes | Core daemon, IPC, Daily, Hybrid Gaming, Full Experience Switch | Selected source has the same key modules as the original Phase 6 branch with later expanded implementations. Keep the hardened source versions; do not copy the older files over them. |
| Phase 7 applications | Hardware Center, Observatory, Command Center, clipboard, screenshots and developer tools | Included in the stacked lineage; source files inspected, live adapters still need runtime acceptance. |
| Phase 8 distribution | Archiso profile, package layout, Calamares source, SDDM and live session setup | Selected source uses the newer `iso/profile` layout. Older `packaging/archiso` release alternatives are divergent historical layouts; compare semantic coverage, do not copy stale paths wholesale. No ISO build permitted. |
| Source-audit hardening (#14) | Recovery manifest validation, wallpaper transaction safety, update journal/lock, packaging/CI hardening | Selected source baseline; preserve latest fixes. |
| Older Phase 8 alternatives (#10, #11 and corresponding branches) | Audit-only comparison | Ported the still-relevant package coverage: AMD/Intel microcode, FAT32 tooling for EFI formatting, and PipeWire ALSA compatibility. BIOS/Syslinux remains intentionally excluded because the selected profile is UEFI/GRUB-only. The old iwd package was not copied because the branch did not configure NetworkManager to use that optional backend; the default wpa_supplicant backend is already a NetworkManager dependency. |
| Intermediate Phase 8 integration (#13, #14 branch) | Audit-only comparison | Phase8-on-Phase7 branch diverges with 30 commits; key launcher, snapshot, wallpaper, and window-capture files have newer counterparts in source-audit. Continue semantic review of its installer/profile/docs changes before declaring complete. |
| Desktop stabilization audit branch | Regression-test and source audit | Two unique compatibility behaviors were ported with regression coverage; the older implementations were not copied. |

## Focused branch comparison results

- `audit/foundation-hardening`, `work/desktop-experience-audit`, `work/launcher-and-desktop-systems`, and `work/wallpaper-chromatic` are behind the selected source-audit head with no unique commits ahead in the compare result.
- `audit/project-hardening` and `work/roadmap-alignment` diverge with 12 and 14 commits respectively. Their changes are concentrated in appearance/docs/generator/tests; the selected source contains a newer appearance implementation and its own test coverage. No older implementation was blindly copied.
- The original Phase 6 branch diverges from the rebased Phase 6 line, but the selected source-audit branch contains the same core daemon, IPC, experience-mode, and QML panel modules with expanded source files. Keep the newer selected versions.
- The two older Phase 8 release branches diverge from the installer branch and use an older `packaging/archiso` layout. The selected source uses `iso/profile`. File review identified useful package coverage that was missing from the newer manifests: `amd-ucode`, `intel-ucode`, `dosfstools`, and `pipewire-alsa`. These were added to the live ISO and target package manifests, Calamares install list, package recipe, package-resolution CI, and distribution tests. The live mkinitcpio hook now includes `microcode`. BIOS/Syslinux was intentionally not ported because the chosen profile is UEFI/GRUB-only.
- The intermediate Phase8-on-Phase7 branch diverges by 30 commits from the installer branch. Key code files such as snapshot handling, launcher categories, wallpaper library, and window capture have later implementations in source-audit. Its old ISO layout and docs still need line-by-line semantic coverage review.

## Conflict policy

1. Compare older/divergent branches against the selected integration head at file and commit level.
2. For a feature already implemented more completely in the selected lineage, document the supersession and retain the original backup ref.
3. If a branch contains unique functionality, port it in a focused commit with a regression test.
4. If a conflict could lose unique behavior, stop that feature and document the conflict instead of choosing a side by convenience.
5. Preserve commit traceability in commit messages and this map.
6. Never modify `main`, delete source branches, force-push, or rewrite existing history.

## Confirmed legacy contributions ported

The Phase 1 stabilization branch had two useful behaviors missing from the selected newer launcher implementation: correct extraction of the executable from `env`-wrapped Desktop Entry commands, and read-only fallback to legacy packaged category assignments when no user XDG assignment file exists. Both are ported with four regression tests. Legacy category data is never written; new writes continue to target the private XDG user configuration.

## Remaining review boundary

The ancestry/file comparisons establish which paths diverge, but they do not by themselves prove semantic equivalence of every historical change. The remaining review is concentrated on old Archiso/Calamares layout differences and residual appearance/docs/generator behavior in the divergent audit branches. Runtime Quickshell, D-Bus, device, and VM acceptance remain separate gates.
