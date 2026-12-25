# Yujruu OS

Yujruu OS is an Arch Linux-based operating-system project built around a native Wayland desktop experience.

The project is developed as a modular system rather than a collection of unrelated desktop customizations. Its current foundation uses **Hyprland, Quickshell, Qt 6/QML, Python, and systemd**, with Rust reserved for components where it provides a clear engineering benefit.

> **Development status:** active prototype. The repository contains working foundations and experimental applications, but it is not yet a complete installable distribution. A successful source-level check does not replace testing on a real Hyprland/Quickshell session.

## Project direction

- Native Linux experience; no Windows-style desktop imitation.
- Lightweight by default, with optional visual effects and features.
- One shared owner for system state and configuration.
- Reuse existing Linux services instead of replacing mature infrastructure.
- Validate inputs and make system changes reversible where practical.
- Keep UI code separate from privileged or system-facing operations.
- Preserve existing working Python components unless a measurable reason justifies a rewrite.

## Technology

| Area | Technology |
|---|---|
| Base system | Arch Linux |
| Compositor | Hyprland / Wayland |
| Desktop shell | Quickshell |
| UI | Qt 6 / QML |
| System integration | Python, systemd, native Linux tools |
| Future performance-sensitive services | Rust, selectively |

## Repository map

- `apps/` — user-facing QML applications: Home, Launcher, Settings, Wallpaper Center.
- `core/` — shared Python logic for paths, appearance, monitoring, services, launcher data, dock windows, and wallpaper operations.
- `shell/` — desktop shell prototype, dock, Dynamic Island, and shared assets.
- `docs/` — architecture, design, and roadmap documents.
- `wallpapers/` — project wallpaper assets.
- `scripts/` — documentation and maintenance scripts.

The roadmap includes planned components that are **not** complete implementations yet. In particular, the current repository does not constitute an ISO installer, recovery system, complete notification stack, or production-ready system daemon.

## Existing foundations

The repository currently includes:

- QML application surfaces for Home, Launcher, Settings, and Wallpaper Center.
- A shared XDG-aware path module.
- Appearance configuration with validation and legacy configuration migration.
- Initial system monitoring and systemd service management modules.
- Launcher application discovery and custom-list/category support.
- Dock window scanning and preview helpers.
- Wallpaper discovery, thumbnail caching, awww application, preview/commit/cancel state, and a Chromatic palette extractor.

These are source-level capabilities. Their runtime behavior and compatibility must still be verified on the target desktop.

## Configuration and data

User configuration, data, cache, and state should live under the XDG base directories in the `yujruu-os` namespace. Project assets and source code should remain separate from mutable user state.

The appearance configuration is managed by `core/appearance.py`; wallpaper state and preview metadata are managed by `core/wallpaper/wallpaper.py`. Avoid creating competing copies of these settings in UI components.

## Development and verification

Before proposing a change:

1. Read the existing implementation and its callers.
2. Preserve user data and existing behavior unless a migration is explicit.
3. Add or update focused tests for changed logic.
4. Run syntax checks, unit tests, and static checks that apply to the change.
5. Review the final diff independently for regressions and unsafe side effects.
6. Record any runtime checks that still require a real desktop session.

QML changes must be checked with the available Quickshell/Qt tooling and then exercised in a real session. Python compilation alone does not prove that a QML application works.

## Architecture and roadmap

- [Architecture](docs/ARCHITECTURE.md)
- [Design](docs/DESIGN.md)
- [Roadmap](docs/ROADMAP.md)

The architecture document describes intended subsystem boundaries. The roadmap distinguishes implemented foundations from planned work; neither should be read as a claim that every listed feature is already complete.

## External inspiration and reuse

Ideas from other projects may inform Yujruu OS, but integrations must be evaluated individually for compatibility, maintenance cost, performance, and licensing. Do not copy code or introduce a runtime dependency solely because a feature looks useful. Preserve required upstream notices and licenses for any code that is actually reused.

## Current release position

There is no production release or supported ISO yet. Treat this repository as an actively developed prototype and test changes on a disposable or backed-up environment before relying on them.
