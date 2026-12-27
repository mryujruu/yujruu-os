# Branch Integration Map

Target branch: `work/unified-shell-integration-2026-12-27`  
Selected source lineage: `work/source-audit-recovery-manifest-hardening-2026-12-26`

## Strategy

Use the latest source-audit branch as the baseline because it is the most advanced verified descendant of the Phase 8 stack. Do not merge every phase branch into it: the phase branches are stacked, and blindly merging them would duplicate commits and potentially reintroduce older implementations.

The integration branch was created from that source-audit branch after all 20 discovered branch refs had matching preservation refs created and verified. No source branch has been merged or rewritten by this operation.

## Contribution destinations

| Source contribution | Destination | Decision |
|---|---|---|
| Main baseline | Integration branch ancestry | Already inherited by the selected stack; keep `main` unchanged. |
| Foundation/audit hardening (#1, #2, audit branches) | Shared core, launcher, dock, appearance and tests | Compare old divergent branches against source-audit head; only cherry-pick or port demonstrably missing fixes. |
| Roadmap/integration baseline | Docs and experience-mode architecture | Already ancestral to the selected phase lineage; avoid duplicate merge. |
| Phase 2 wallpaper/Chromatic | Wallpaper Center, scheduler, Chromatic service and UI | Already present in stacked lineage; inspect actual QML-to-service paths and consolidate only if duplicate implementations remain. |
| Phase 3 settings/notifications | Shared Settings, D-Bus notifications, DND and adapters | Already present in stacked lineage; validate shared service ownership. |
| Phase 4 advanced desktop | Dynamic Island, Quick Settings, Session Drawer, Workspace Overview, Smart Layouts, widgets | Already present in stacked lineage; runtime loading remains unverified. |
| Phase 5 reliability/recovery | Recovery Center, staged restore, Update Center and PolicyKit helper | Already present in stacked lineage; preserve guarded authorization boundaries. |
| Phase 6 core/modes | Core daemon, IPC, Daily, Hybrid Gaming, Full Experience Switch | Already present in stacked lineage; validate service lifecycle and reverse state updates. |
| Phase 7 applications | Hardware Center, Observatory, Command Center, clipboard, screenshots and developer tools | Already present in stacked lineage; validate desktop entry points and real service dependencies. |
| Phase 8 distribution | Archiso profile, package layout, Calamares source, SDDM and live session setup | Already present in stacked lineage; no ISO build permitted in this mission. |
| Source-audit hardening (#14) | Recovery manifest validation, wallpaper transaction safety, update journal/lock, packaging/CI hardening | Selected source baseline; preserve latest fixes. |
| Older Phase 8 alternatives (#10, #11 and corresponding branches) | Audit-only comparison | Do not merge; identify any unique work absent from the selected Phase 8/PR #12 lineage. |
| Intermediate Phase 8 integration (#13, #14 branch) | Audit-only comparison | #13 is already merged into Phase 8; source-audit branch is newer. |
| Desktop stabilization audit branch | Regression-test and source audit | Compare unique changes against current head before porting. |

## Conflict policy

1. Compare each older/divergent branch against the selected integration head at file and commit level.
2. For a feature already implemented more completely in the selected lineage, document the supersession and retain the original backup ref.
3. If a branch contains unique functionality, port it in a focused commit with a regression test.
4. If a conflict could lose unique behavior, stop that feature and document the conflict instead of choosing a side by convenience.
5. Preserve commit traceability in commit messages and this map.
6. Never modify `main`, delete source branches, force-push, or rewrite existing history.

## Current state

This map is an initial source-lineage map based on branch ancestry comparisons and PR descriptions. Exhaustive unique-commit/file-diff review is still required before declaring every contribution accounted for.


## Confirmed legacy contributions ported

The Phase 1 stabilization branch had a small number of commits not in the current source-audit ancestry. Focused source comparison identified two behaviors worth preserving: correct extraction of the actual executable from `env`-wrapped Desktop Entry commands, and reading old packaged launcher assignments if no user XDG assignment file exists. Both are now ported into the integration branch with regression coverage. The legacy category source is never written; new writes continue to target the private XDG user configuration.
