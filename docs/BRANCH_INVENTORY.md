# Branch and Pull Request Inventory

Inventory date: 2026-12-27  
Repository: `mryujruu/yujruu-os`  
Comparison baseline: `main` at the inventory time.

## Branches

The following 20 branch refs were returned by the repository branch search. Each was compared against `main`; the ahead/behind counts are relative to the current main head. A matching backup ref was created and independently compared with its source; all 20 backup comparisons were identical.

| # | Source branch | Ahead | Behind | Assessment / known contribution | Backup ref |
|---:|---|---:|---:|---|---|
| 1 | `audit/foundation-hardening-2026-12-25` | 34 | 6 | Older foundation hardening; divergent from current main; inspect for unique fixes, do not merge blindly. | `backup/2026-12-27/01-audit-foundation-hardening-2026-12-25` |
| 2 | `audit/project-hardening-2026-12-25` | 12 | 6 | Older project hardening; likely overlaps later source-audit work; retain for comparison. | `backup/2026-12-27/02-audit-project-hardening-2026-12-25` |
| 3 | `main` | 0 | 0 | Protected baseline; must remain untouched. | `backup/2026-12-27/03-main` |
| 4 | `work/advanced-desktop-experience-phase-4-2026-12-26` | 340 | 0 | Phase 4 advanced desktop stack; later phases carry this work forward. | `backup/2026-12-27/04-work-advanced-desktop-experience-phase-4-2026-12-26` |
| 5 | `work/applications-performance-security-phase-7-2026-12-26` | 536 | 0 | Phase 7 applications, performance, security; later Phase 8 stack carries it forward. | `backup/2026-12-27/05-work-applications-performance-security-phase-7-2026-12-26` |
| 6 | `work/core-architecture-experience-modes-phase-6-2026-12-26` | 362 | 6 | Original Phase 6 branch; diverged against current main; compare with rebased Phase 6 and later stack. | `backup/2026-12-27/06-work-core-architecture-experience-modes-phase-6-2026-12-26` |
| 7 | `work/core-architecture-experience-modes-phase-6-rebased-2026-12-26` | 462 | 0 | Rebased Phase 6 stack; preferred Phase 6 lineage over the older divergent branch, subject to file-level review. | `backup/2026-12-27/07-work-core-architecture-experience-modes-phase-6-rebased-2026-12-26` |
| 8 | `work/desktop-experience-audit-2026-12-25` | 67 | 6 | Desktop experience audit; ancestor/overlap of launcher and phase work; inspect unique docs and fixes. | `backup/2026-12-27/08-work-desktop-experience-audit-2026-12-25` |
| 9 | `work/distribution-iso-installer-phase-8-2026-12-26` | 813 | 0 | Primary Phase 8 distribution/installer stack; PR #12; source-audit branch builds on this lineage. | `backup/2026-12-27/09-work-distribution-iso-installer-phase-8-2026-12-26` |
| 10 | `work/distribution-iso-release-phase-8-2026-12-26` | 462 | 6 | Earlier Phase 8 release branch; superseded alternative; retain for unique-work review. | `backup/2026-12-27/10-work-distribution-iso-release-phase-8-2026-12-26` |
| 11 | `work/distribution-iso-release-phase-8-rebased-2026-12-26` | 473 | 6 | Rebased alternative Phase 8 release branch; superseded by installer Phase 8 lineage; retain. | `backup/2026-12-27/11-work-distribution-iso-release-phase-8-rebased-2026-12-26` |
| 12 | `work/integration-and-roadmap-2026-12-25` | 56 | 0 | Roadmap/integration baseline; ancestor of the phase stack. | `backup/2026-12-27/12-work-integration-and-roadmap-2026-12-25` |
| 13 | `work/launcher-and-desktop-systems-2026-12-25` | 156 | 6 | Launcher and desktop systems; later Phase 3–8 stack claims to carry forward useful work; audit unique files. | `backup/2026-12-27/13-work-launcher-and-desktop-systems-2026-12-25` |
| 14 | `work/phase8-integrated-on-latest-phase7-2026-12-26` | 503 | 6 | Intermediate Phase 8-on-Phase 7 integration; compare with final Phase 8 lineage. | `backup/2026-12-27/14-work-phase8-integrated-on-latest-phase7-2026-12-26` |
| 15 | `work/phase-1-desktop-stabilization-audit-2026-12-26` | 522 | 6 | Four commits ahead of the selected source-audit head. File-level review found an older `env`-wrapped Desktop Entry Exec parser and legacy category-assignment fallback. The parser behavior and read-only legacy fallback were ported with regression tests; newer XDG/locking/validation implementations remain canonical. | `backup/2026-12-27/15-work-phase-1-desktop-stabilization-audit-2026-12-26` |
| 16 | `work/roadmap-alignment-2026-12-25` | 14 | 6 | Roadmap alignment branch; likely superseded by integration-and-roadmap and Phase 3+ work. | `backup/2026-12-27/16-work-roadmap-alignment-2026-12-25` |
| 17 | `work/settings-notifications-phase-3-2026-12-26` | 277 | 0 | Phase 3 settings/notifications; included in the later stacked phase lineage. | `backup/2026-12-27/17-work-settings-notifications-phase-3-2026-12-26` |
| 18 | `work/source-audit-recovery-manifest-hardening-2026-12-26` | 824 | 0 | Latest verified source-audit/recovery hardening lineage; PR #14; selected as integration base. | `backup/2026-12-27/18-work-source-audit-recovery-manifest-hardening-2026-12-26` |
| 19 | `work/system-reliability-recovery-phase-5-2026-12-26` | 403 | 0 | Phase 5 reliability/recovery; included in later Phase 6–8 stack. | `backup/2026-12-27/19-work-system-reliability-recovery-phase-5-2026-12-26` |
| 20 | `work/wallpaper-chromatic-phase-2-2026-12-25` | 219 | 6 | Phase 2 wallpaper/Chromatic branch; later Phase 3–8 stack carries the feature lineage; retain for diff review. | `backup/2026-12-27/20-work-wallpaper-chromatic-phase-2-2026-12-25` |

## Pull requests

Accessible repository PR search returned records #1–#14.

| PR | State | Purpose / disposition |
|---:|---|---|
| #1 | Closed, unmerged | Foundation hardening; described as superseded by the integrated phase stack. |
| #2 | Closed, unmerged | Documentation, appearance tests, Python CI; described as superseded. |
| #3 | Open draft | Roadmap alignment and service safety tests; integrated into the stacked phase lineage. |
| #4 | Closed, unmerged | Desktop audit and wallpaper recovery; described as superseded by Phase 3 integration. |
| #5 | Closed, unmerged | Launcher and desktop systems; described as superseded by Phase 3 integration. |
| #6 | Open draft | Phase 4 advanced desktop experience. |
| #7 | Open draft | Phase 5 system reliability and recovery. |
| #8 | Open draft | Phase 6 core architecture and experience modes. |
| #9 | Open draft | Phase 7 applications, performance, security. |
| #10 | Closed, unmerged | Superseded Phase 8 draft. |
| #11 | Closed, unmerged | Rebased Phase 8 alternative, superseded by #12. |
| #12 | Open draft | Primary Phase 8 distribution/installer branch. |
| #13 | Closed, merged | Integration PR updating Phase 8 with latest Phase 7; merged into Phase 8 branch, not main. |
| #14 | Open draft | Source audit and recovery/installer readiness hardening; targets Phase 8, not main. |

PR metadata is retained on GitHub. The inventory is based on accessible search results and PR descriptions; it is not an independent export of review threads, comments, or all API metadata.

## Commit and overlap observations

- The phase branches are stacked development lines, not 8 independent desktop shells.
- Phase 8 installer branch reports 813 commits ahead of main; source-audit branch reports 824 ahead. These counts include the full branch ancestry, not 824 unique feature commits relative to every other branch.
- Several older branches are 6 commits behind current main and diverged from it. They must not be merged blindly.
- The current source-audit branch is the best candidate integration base because it descends from the Phase 8 stack and includes the later recovery/source fixes.
- Exact branch-head SHAs, tags, and exhaustive per-file unique-commit lists remain to be exported with a full Git mirror/bundle workflow.


## Focused unique-work review — 2026-12-27

The Phase 1 stabilization branch was compared directly with the selected source-audit branch. Its launcher scanner/category files had older implementations, but two compatibility behaviors were not present in the selected head:

- Desktop Entry `Exec=` parsing did not correctly skip the `env` wrapper and its `-u` / `--unset` / environment assignments.
- Launcher category loading no longer read the legacy packaged assignment file when the XDG user file was absent.

Both behaviors were restored on the integration branch without reverting the newer implementation: the scanner retains the current XDG discovery, hidden-user-entry precedence, and launch allowlisting; category writes remain in the user XDG path with the current lock/validation/private-write behavior, while the legacy source is read-only fallback only. Four regression tests were added across the two test modules. See the integration branch commits beginning `485384d`, `97e6c04`, `9848fb4`, and `23e07e5`.

The older Phase 1 scanner/category implementations themselves were not copied over. Their safer/newer counterparts remain canonical.
