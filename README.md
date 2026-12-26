# Yujruu OS

Yujruu OS is an independent Arch-based Linux operating-system project built
around a custom Wayland desktop experience.

## Direction

- Hyprland + Quickshell + Qt 6/QML desktop.
- Python core services for the current implementation.
- Full Experience Switch as the unified experience direction.
- Reversible Hybrid Gaming Mode; optional development tooling.
- Btrfs-based recovery and a Calamares installer are implemented in source; VM verification is still pending.

Rust may be evaluated for a future core component when a measured technical need
justifies it. It is not a current mandatory runtime dependency.

## Current implementation

The repository contains source implementations for the eight planned phases:
desktop foundation, Wallpaper Center/Chromatic, settings and notifications,
advanced desktop experience, recovery/update tooling, core experience modes,
applications/performance/security, and an Archiso/Calamares distribution path.

This does **not** mean the operating system is runtime-verified. Live
Quickshell/Hyprland behavior, hardware integrations, recovery operations, ISO
boot, and installation must still be exercised in disposable test environments.

## Development checks

Python runtime dependencies are listed in [requirements.txt](requirements.txt).
Run the current test suite from the repository root:

```sh
python -m pip install -r requirements.txt
python -m compileall -q core apps scripts
bash -n core/open-settings.sh
python -m unittest discover -s tests -v
```

See:
- [Current phase completion status](docs/PHASE_STATUS.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Design direction](docs/DESIGN.md)
- [Project roadmap](docs/ROADMAP.md)
- [Feature audit and integration plan](docs/FEATURE_AUDIT.md)
- [Dependency inventory](docs/DEPENDENCIES.md)
- [Source audit](docs/SOURCE_AUDIT.md)
- [Source audit closeout](docs/SOURCE_AUDIT_CLOSEOUT.md)
- [Integration audit](docs/INTEGRATION_AUDIT.md)
- [Pre-device test checklist](docs/PRE_DEVICE_TEST_CHECKLIST.md)
- [Deferred VM tests](docs/DEFERRED_VM_TESTS.md)
- [Phase 1 acceptance](docs/PHASE_1_ACCEPTANCE.md)
- [Phase 2 acceptance](docs/PHASE_2_ACCEPTANCE.md)
- [Phase 3 acceptance](docs/PHASE_3_ACCEPTANCE.md)
- [Phase 4 acceptance](docs/PHASE_4_ACCEPTANCE.md)
- [Phase 5 acceptance](docs/PHASE_5_ACCEPTANCE.md)
- [Phase 6 acceptance](docs/PHASE_6_ACCEPTANCE.md)
- [Phase 7 acceptance](docs/PHASE_7_ACCEPTANCE.md)
- [Phase 8 acceptance](docs/PHASE_8_ACCEPTANCE.md)

## Release status

Development only. The ISO build and all target-session/runtime acceptance
checks must pass before calling this a complete distribution. The project
license is still undecided, so public redistribution is blocked until the
project owner selects and adds an explicit license.
