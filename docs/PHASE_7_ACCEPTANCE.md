# Phase 7 — Applications, Performance, and Security Acceptance

**Base:** Phase 6 Core Architecture and Experience Modes.
**Status:** Source implementation and automated CI are complete for the listed first-release scope. Python Tests passed **245 tests and 155 subtests**; Python quality, Bash syntax, QML parsing, and the Phase 8 boundary workflow passed. Target-session verification remains separate.

## Implemented

- Hardware Center read-only inventory for CPU, memory, graphics controllers, block devices, and selected DMI/firmware fields.
- Hardware Center excludes serial numbers and MAC addresses. Memory statistics reuse `core.system_monitor.read_memory`.
- Observatory aggregates the shared `core.system_monitor.get_stats` result, hardware inventory, privacy-filtered diagnostics, saved performance baseline comparison, and a read-only XDG permission audit. It does not create a second system-metrics collector.
- Command Center provides a bounded searchable catalog of fixed Yujruu actions. It does not execute arbitrary user-entered shell commands.
- Clipboard Manager supports explicit manual text capture, list, copy, delete, and confirmed clear. There is no background clipboard polling. History is local and stored with restrictive permissions and entry/size limits.
- Screenshot Tool supports fullscreen and selected-region capture through `grim` and `slurp`, optional PNG clipboard copy through `wl-copy`, and private output file permissions.
- Developer Toolsets reports availability of optional toolchains without installing packages.
- Developer Workspace Presets create non-overwriting project folders and a small metadata manifest under the user's home directory. They do not install packages or execute setup scripts.
- Performance baseline capture/comparison uses only the existing shared System Monitor metrics (CPU, memory, storage) and is user-triggered.
- Security audit is read-only and checks ownership, symlink state, and group/world permissions of the Yujruu XDG user directories.
- Desktop entry files are provided for the five new QML applications.

## Explicit limitations

- Hardware inventory depends on optional `lscpu`, `lsblk`, and `lspci` utilities; missing tools are reported as unavailable. Temperature, battery health, fan curves, and vendor-specific sensors are not claimed.
- The permission audit is a focused XDG-directory check, not a full security certification or complete code audit.
- Clipboard history stores plaintext locally only after the user explicitly captures an item. Users should not save secrets unless they intend to retain them.
- Screenshot annotation, window-specific capture, and advanced capture workflows are not part of this initial implementation.
- Developer toolsets are detection/catalog only. Package installation and environment mutation remain separate, explicit workflows.
- Performance baselines are point-in-time comparisons, not automatic benchmark suites or optimization claims.
- Desktop file installation and QML launch paths must be verified in the final package layout.

## Automated verification

Latest integrated Phase 7 head: `096d08e9838019d82eb61adc156c2bc0b90be3df`.

- Python Tests: **245 passed, 155 subtests passed**.
- Python compilation, Bash syntax, QML parsing/quality checks, and distribution profile validation passed.
- The ISO build job was skipped intentionally.
- This result includes the reconciled Phase 6 baseline.
- Hardware, clipboard, screenshot, and installed desktop-entry behavior still require target-session verification.

## Target-session test gate

- Launch each application through its installed desktop entry and verify its QML imports and Quickshell lifecycle.
- Verify Hardware Center behavior with and without lscpu, lsblk, and lspci; ensure no serial numbers or MAC addresses are displayed.
- Verify Observatory uses the shared System Monitor source and remains responsive when optional diagnostics tools are unavailable.
- Verify Command Center search, keyboard navigation, and every fixed action destination. Confirm arbitrary shell input is never executed.
- Verify clipboard capture is manual, text-only, bounded, private on disk, and does not poll in the background. Test copy/delete/clear and malformed history.
- Verify fullscreen/region screenshot capture, cancellation, clipboard copy, destination behavior, and partial-file cleanup.
- Verify developer toolset detection and workspace creation; reject traversal, symlink roots, existing folders, and destinations outside the home directory.
- Capture and compare a baseline under idle and normal workloads; do not infer optimization success from a single sample.
- Review XDG permission audit findings on a clean user profile and verify the audit never changes permissions.
- Check idle CPU/RAM, file permissions, and graceful behavior when Wayland utilities are unavailable.

Do not test destructive operations or modify existing project folders as part of workspace-preset verification.
