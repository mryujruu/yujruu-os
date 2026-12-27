# Branch and Pull Request Inventory

Inventory date: 2026-12-27  
Repository: `mryujruu/yujruu-os`

## Snapshot totals

- 20 original source branch refs discovered before preservation.
- 20 corresponding immutable backup refs under `backup/2026-12-27/`.
- 1 dedicated GitHub Actions backup branch.
- 1 unified shell integration branch.
- 42 branch refs total in the verified backup snapshot.
- 0 tag refs exposed by GitHub at backup time.
- 15 pull requests (10 open, 5 closed); PR #15 is the unified shell integration draft.
- 23 accessible pull-request Git refs (head refs and available merge refs).

The 20 source/backup pairs were reported identical by the preservation workflow that created the backup namespace. The independent mirror/bundle workflow then verified all 42 current branch refs, all 23 PR refs, and all 15 PR metadata records.

## Original source branches

| # | Source branch | Contribution / disposition | Preservation ref |
|---:|---|---|---|
| 1 | `audit/foundation-hardening-2026-12-25` | Older foundation hardening; divergent; inspect unique fixes, do not merge blindly. | `backup/2026-12-27/01-audit-foundation-hardening-2026-12-25` |
| 2 | `audit/project-hardening-2026-12-25` | Older project hardening; overlaps later source-audit work; retain for comparison. | `backup/2026-12-27/02-audit-project-hardening-2026-12-25` |
| 3 | `main` | Protected baseline; unchanged. | `backup/2026-12-27/03-main` |
| 4 | `work/advanced-desktop-experience-phase-4-2026-12-26` | Phase 4 advanced desktop stack; later phases carry this work forward. | `backup/2026-12-27/04-work-advanced-desktop-experience-phase-4-2026-12-26` |
| 5 | `work/applications-performance-security-phase-7-2026-12-26` | Phase 7 applications, performance, security; later Phase 8 stack carries it forward. | `backup/2026-12-27/05-work-applications-performance-security-phase-7-2026-12-26` |
| 6 | `work/core-architecture-experience-modes-phase-6-2026-12-26` | Original Phase 6 branch; divergent against current main; compare with rebased Phase 6. | `backup/2026-12-27/06-work-core-architecture-experience-modes-phase-6-2026-12-26` |
| 7 | `work/core-architecture-experience-modes-phase-6-rebased-2026-12-26` | Rebased Phase 6 stack; preferred lineage subject to file review. | `backup/2026-12-27/07-work-core-architecture-experience-modes-phase-6-rebased-2026-12-26` |
| 8 | `work/desktop-experience-audit-2026-12-25` | Desktop audit; ancestor/overlap of launcher and phase work. | `backup/2026-12-27/08-work-desktop-experience-audit-2026-12-25` |
| 9 | `work/distribution-iso-installer-phase-8-2026-12-26` | Primary Phase 8 distribution/installer stack; PR #12. | `backup/2026-12-27/09-work-distribution-iso-installer-phase-8-2026-12-26` |
| 10 | `work/distribution-iso-release-phase-8-2026-12-26` | Earlier Phase 8 release alternative; retain for unique-work review. | `backup/2026-12-27/10-work-distribution-iso-release-phase-8-2026-12-26` |
| 11 | `work/distribution-iso-release-phase-8-rebased-2026-12-26` | Rebased Phase 8 alternative; superseded by installer lineage unless unique work is found. | `backup/2026-12-27/11-work-distribution-iso-release-phase-8-rebased-2026-12-26` |
| 12 | `work/integration-and-roadmap-2026-12-25` | Roadmap/integration baseline; ancestor of phase stack. | `backup/2026-12-27/12-work-integration-and-roadmap-2026-12-25` |
| 13 | `work/launcher-and-desktop-systems-2026-12-25` | Launcher and desktop systems; later stack claims to carry useful work. | `backup/2026-12-27/13-work-launcher-and-desktop-systems-2026-12-25` |
| 14 | `work/phase8-integrated-on-latest-phase7-2026-12-26` | Intermediate Phase 8-on-Phase 7 integration; compare with final Phase 8. | `backup/2026-12-27/14-work-phase8-integrated-on-latest-phase7-2026-12-26` |
| 15 | `work/phase-1-desktop-stabilization-audit-2026-12-26` | Older scanner/category behavior; two compatibility behaviors ported with regression tests. | `backup/2026-12-27/15-work-phase-1-desktop-stabilization-audit-2026-12-26` |
| 16 | `work/roadmap-alignment-2026-12-25` | Roadmap alignment; likely superseded by integration-and-roadmap and Phase 3+. | `backup/2026-12-27/16-work-roadmap-alignment-2026-12-25` |
| 17 | `work/settings-notifications-phase-3-2026-12-26` | Phase 3 settings/notifications; part of later stacked lineage. | `backup/2026-12-27/17-work-settings-notifications-phase-3-2026-12-26` |
| 18 | `work/source-audit-recovery-manifest-hardening-2026-12-26` | Latest source-audit/recovery hardening lineage; selected integration base. | `backup/2026-12-27/18-work-source-audit-recovery-manifest-hardening-2026-12-26` |
| 19 | `work/system-reliability-recovery-phase-5-2026-12-26` | Phase 5 reliability/recovery; part of Phase 6–8 stack. | `backup/2026-12-27/19-work-system-reliability-recovery-phase-5-2026-12-26` |
| 20 | `work/wallpaper-chromatic-phase-2-2026-12-25` | Phase 2 wallpaper/Chromatic; later stack carries feature lineage. | `backup/2026-12-27/20-work-wallpaper-chromatic-phase-2-2026-12-25` |

## Additional branches captured in the verified mirror

- `backup/github-actions-mirror-2026-12-27`: independent mirror/bundle workflow and artifact generation.
- `work/unified-shell-integration-2026-12-27`: preservation-first shell integration branch, PR #15.

The 20 refs under `backup/2026-12-27/` are exact preservation refs for the 20 original source branches; their histories are reachable in the verified bundle.

## Pull requests

| PR | State | Purpose / disposition |
|---:|---|---|
| #1 | Closed, unmerged | Foundation hardening; superseded by integrated phase stack. |
| #2 | Closed, unmerged | Documentation, appearance tests, Python CI; superseded. |
| #3 | Open draft | Roadmap alignment and service safety tests. |
| #4 | Closed, unmerged | Desktop audit and wallpaper recovery; superseded by later phase work. |
| #5 | Closed, unmerged | Launcher and desktop systems; superseded by later phase work. |
| #6 | Open draft | Phase 4 advanced desktop experience. |
| #7 | Open draft | Phase 5 system reliability and recovery. |
| #8 | Open draft | Phase 6 core architecture and experience modes. |
| #9 | Open draft | Phase 7 applications, performance, security. |
| #10 | Closed, unmerged | Superseded Phase 8 draft. |
| #11 | Closed, unmerged | Rebased Phase 8 alternative, superseded by #12. |
| #12 | Open draft | Primary Phase 8 distribution/installer branch. |
| #13 | Closed, merged | Integration PR updating Phase 8 with latest Phase 7; merged into Phase 8, not main. |
| #14 | Open draft | Source audit and recovery/installer readiness hardening; targets Phase 8, not main. |
| #15 | Open draft | Preservation-first unified shell integration; targets the source-audit branch, not main. |

The backup artifact exports the 15 PR records and metadata. Review threads, comments, and check-run histories remain hosted GitHub records and are not part of the Git bundle.

## Integration observations

- The phase branches are stacked development lines, not eight independent shells. Do not merge each stack layer a second time.
- The source-audit branch is the coherent advanced base because it descends from the Phase 8 stack and contains later recovery/source hardening.
- The Phase 1 stabilization branch contained two useful compatibility behaviors absent from the newer implementation: parsing `env`-wrapped Desktop Entry Exec commands and read-only fallback to packaged legacy category assignments. Both were ported with four regression tests.
- The older Phase 1 implementation itself was not copied over; the newer XDG precedence, hidden-entry behavior, launch allowlisting, category validation, locking, and atomic private writes remain canonical.
- Older divergent audit/release branches still require exhaustive unique-commit and per-file review before claiming every historical change has been accounted for.
