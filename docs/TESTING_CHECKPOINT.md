# Yujruu OS — Testing Checkpoint

**Checkpoint recorded:** 2026-12-26  
**Current implementation branch:** `work/settings-notifications-phase-3-2026-12-26`

## Phase 2 Python test run

The Phase 2 Python suite was executed in the isolated local worktree:

- Worktree: `~/Projects/yujruu-os-phase2-test`
- Branch at test time: `work/wallpaper-chromatic-phase-2-2026-12-25`
- Source commit at test time: `2f65f4def73d7203cb60dca6460d397fc315a288`
- Python: `3.14.10`
- Virtual environment: `.venv`
- pytest: `9.2.0`
- Pillow: `13.0.0`
- Command: `.venv/bin/python -m pytest -v`
- Result: **110 passed, 116 subtests passed in 0.16s**

Two test-only corrections were required and are carried into the Phase 3 branch:

1. The custom-theme rename test now creates a second preset and verifies that renaming `One` to the existing case-insensitive name `Two` is rejected. Renaming an entry to its own name is not treated as creating a duplicate.
2. The Chromatic opt-out tests retain the `extract_palette` mock object and assert against that object after the patch context.

This result verifies the Python suite at that Phase 2 checkpoint. It does **not** verify QML syntax, Quickshell runtime behavior, live system integrations, or the Phase 3 additions.

## Checks still not completed

### Phase 1

- No separate full Phase 1 source audit has been completed.
- No separate Phase 1 test run has been recorded.
- Phase 1 remains an outstanding audit/test gate.

### Phase 2

The following checks were not included in the Python suite result above:

- Wallpaper library CLI command matrix and invalid-argument behavior.
- QML syntax/import checks on the supported Quickshell build.
- Quickshell/Hyprland runtime startup and multi-monitor behavior.
- Wallpaper preview, commit, cancel, rollback retry, and interrupted-preview behavior.
- Scheduler end-to-end rotation, pause/resume, disable, and quiet-hour behavior.
- Live Wallhaven network/redirect/download and cleanup behavior.
- Chromatic runtime and exact appearance rollback.
- Live semantic-token propagation to all QML consumers.
- Visual contrast, keyboard/accessibility, and small-display review.
- Performance and memory behavior with large wallpaper libraries.

### Phase 3

The Phase 3 branch adds new Python tests for power-profile integration and notification D-Bus owner detection. Those tests have **not yet been executed** in the local test environment. The branch's GitHub Actions workflow has been added, but no workflow run or status check has been returned for the recorded commits.

Targeted Phase 3 Python checks were also run in a temporary isolated harness using the branch's notification-owner implementation and the new power-profile functions:

- Notification D-Bus owner tests: **7 passed**.
- Power-profile adapter tests: **4 passed**.
- Service inventory failure-reporting tests: **4 passed**.

Total targeted Phase 3 checks in the temporary harness: **15 passed**.

These targeted harness runs do not replace a full checkout test run; the full Phase 3 branch suite has not yet been executed. The GitHub Actions workflow file exists, but no workflow run or status check has been returned for the recorded commits.

## Phase 3 branch CI checkpoint

At commit `7a53a07ec65b797d5397684ab5cc8bed80c23402`:

- **Python Tests** workflow run `51915591336`: passed.
- **Python quality checks** workflow run `51915591339`: Python compile, Bash syntax, unit tests, and QML parse job all passed.
- The full Python suite reported **125 passed, 119 subtests passed in 0.32s** on Python 3.14.11.
- The QML parser found no duplicate declarations or syntax errors. It did emit non-fatal unqualified-access warnings in Settings and a `FloatingWindow` unresolved-type warning because Quickshell itself is not installed in the generic Ubuntu lint runner.
- An earlier CI attempt exposed a stale mock assertion and a duplicate generated `tokensChanged` signal in ThemeService. Both were corrected before the passing run.

The new Settings and Notification QML changes have passed the repository's static QML parse workflow, but they have **not** been loaded by Quickshell in the target Hyprland session. Live D-Bus ownership, popup behavior, multi-monitor placement, and real system-control behavior remain unverified.

## Safety of the worktrees

- Original project: `~/Projects/yujruu-os` was not modified by the Phase 2 test run.
- Isolated Phase 2 worktree: `~/Projects/yujruu-os-phase2-test` contains the test environment and the two local test corrections from that run.
- Phase 3 work is isolated on `work/settings-notifications-phase-3-2026-12-26`.
- No branch has been merged into `main`.
- No boot, EFI, partition, systemd, or live desktop configuration changes were made as part of this work.

## Next verification order

1. Run the full Python suite on the Phase 3 branch, including the new integration tests.
2. Run CLI validation for the new power-profile and notification-owner commands.
3. Run QML syntax/import checks.
4. Perform Quickshell/Hyprland runtime checks for Settings, notifications, popup expiry, DND, app preferences, and D-Bus ownership.
5. Resume the deferred Phase 2 runtime matrix.
6. Complete the separate Phase 1 audit and test pass before declaring the desktop foundation verified.
