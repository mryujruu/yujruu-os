# Core

The Core directory contains shared Python logic used by the early Yujruu OS
prototype. It is not yet a unified daemon or stable public API.

## Current modules

| Module | Current responsibility |
|---|---|
| `paths.py` | Resolve repository paths and XDG user directories. |
| `appearance.py` | Validate and persist appearance configuration. |
| `system_monitor.py` | Read basic system resource information. |
| `services_monitor.py` | Collect service status/resource information. |
| `service_control.py` | Start/stop only explicitly listed Optional, unprotected systemd units. |
| `launcher/` | Discover applications, manage custom lists, and inspect windows. |
| `dock/` | Capture and scan window preview information. |
| `wallpaper/` | Discover/apply wallpapers, create thumbnails, and manage preview/rollback state. |
| `wallpaper/chromatic.py` | Extract a color palette from an image. |

## Safety boundaries

- Service control is restricted to entries in `services-database.json` that are
  categorized as Optional and explicitly marked unprotected.
- Commands are executed with argument arrays, bounded timeouts, and without a
  shell.
- User configuration/state is stored under XDG directories.
- Persistent JSON writes should be validated, private, and atomic.

## Not implemented yet

- A unified Core Daemon and stable IPC contract.
- D-Bus service APIs and permission mediation.
- A transactional Full Experience Switch.
- A complete diagnostics and hardware-detection API.
- Update and recovery orchestration.

The older `add-*`, `connect-*`, `classify-*`, `filter-*`, and
`fix-*` scripts are maintenance/migration helpers, not supported runtime
interfaces. Review their contents before running them; do not execute them as
part of normal startup or installation.
