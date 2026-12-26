# Yujruu OS

Yujruu OS is an independent Arch-based Linux operating-system project built
around a custom Wayland desktop experience.

## Direction

- Hyprland + Quickshell + Qt 6/QML desktop.
- Python core services for the current prototype.
- Full Experience Switch as the unified experience direction.
- Reversible Hybrid Gaming Mode; optional development tooling.
- Btrfs-based recovery and a Calamares installer are planned, not yet release-ready.

Rust may be evaluated for a future core component when a measured technical need
justifies it. It is not a current mandatory runtime dependency.

## Current prototype

The repository contains early implementations of the launcher, settings,
wallpaper/Chromatic tools, system monitoring, service metadata, and supporting
Python utilities. Some desktop pages and system integrations are incomplete.
The project is not yet a complete installable distribution, and no stable ISO
is currently declared.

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
- [Architecture](docs/ARCHITECTURE.md)
- [Design direction](docs/DESIGN.md)
- [Project roadmap](docs/ROADMAP.md)
- [Feature audit and integration plan](docs/FEATURE_AUDIT.md)
- [Dependency inventory](docs/DEPENDENCIES.md)
- [Release readiness checklist](docs/RELEASE_CHECKLIST.md)

## Release status

Early development. CI checks cover Python compilation, Bash syntax, and unit
tests. They do not replace live Quickshell/Hyprland validation, hardware tests,
installer testing, or boot/recovery testing on a virtual or physical machine.
