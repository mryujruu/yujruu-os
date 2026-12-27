# Unified Yujruu OS Shell Architecture

Checkpoint: 2026-12-27  
Branch: `work/unified-shell-integration-2026-12-27`  
Base: `work/source-audit-recovery-manifest-hardening-2026-12-26`

## Runtime entry point

The inspected desktop entry point is `shell/main.qml`. It is a Quickshell `ShellRoot` and imports the Launcher, Wallpaper Center, Settings, shared shell components, and shared services. It composes the desktop from reusable modules rather than placing all UI code in one file.

The inspected entry point is 357 lines. It owns high-level navigation, shared service instances, multi-screen panel/dock variants, and the wallpaper scheduler lifecycle. Presentation remains in separate component files.

## Layer responsibilities

### Shell composition — `shell/main.qml`

- Owns top-level navigation functions for Launcher, Wallpaper Center, Settings, Workspace Overview, Widgets, Notifications, Quick Settings, Smart Layouts, and Session Drawer.
- Instantiates one shared ThemeService, NotificationService, and WindowService.
- Injects shared theme tokens and service objects into child components.
- Creates per-screen panel and dock variants from Quickshell screen models.
- Starts the wallpaper scheduler as a managed Quickshell Process and periodically ensures it is running.
- Reads the Full Experience Switch state from the XDG state file and hides optional advanced surfaces when disabled.

### Shared services

- `shell/services/ThemeService.qml`: loads and validates semantic tokens from `$XDG_CONFIG_HOME/yujruu-os/theme-tokens.json`; invokes `core/theme/tokens.py refresh`; watches the token file for changes.
- `shell/services/NotificationService.qml`: owns Quickshell notification-server state, notification history, DND state, app preferences, and notification signals. It reports notification ownership rather than assuming that the shell owns the server.
- `shell/services/WindowService.qml`: invokes `core/dock/window_scanner.py`, parses the JSON result, reports errors, and refreshes on a bounded polling interval.

### Presentation components

- `shell/components/DynamicIsland.qml`
- `shell/components/QuickSettingsPanel.qml`
- `shell/components/NotificationCenter.qml`
- `shell/components/NotificationPopups.qml`
- `shell/components/WorkspaceOverview.qml`
- `shell/components/DesktopWidgets.qml`
- `shell/components/DesktopLayoutPanel.qml`
- `shell/components/SmartLayoutPanel.qml`
- `shell/components/SessionDrawer.qml`
- `shell/components/EdgePanel.qml`
- `shell/Dock.qml`

### Application surfaces

- `apps/launcher`
- `apps/wallpaper`
- `apps/settings`
- Recovery, Update, Hardware, Observatory, and Command Center application sources in their app/core locations.

### Python core and Linux adapters

- `core/integrations/desktop.py` provides capability-aware adapters for NetworkManager, PipeWire, BlueZ, Hyprland, power profiles, and brightness. It checks executable availability, uses bounded subprocess timeouts, and returns explicit unavailable/error information.
- `core/ipc/contracts.py` defines the versioned `org.yujruu.Core1` session D-Bus contract and bounded event validation.
- `core/daemon.py` exposes Core operations over the user-session D-Bus.
- `core/system/experience_modes.py` persists Daily and Hybrid Gaming mode state atomically and restricts supported modes to reversible user-session changes.

## Verified interaction paths from source

1. **Quick Settings:** QML user action → `QuickSettingsPanel.runAction()` → `python3 core/integrations/desktop.py <action>` → adapter capability checks and system command → exit status/stderr returned to UI → snapshot refresh. Missing capabilities are shown as unavailable.
2. **Theme:** Shell components consume shared `themeService.tokens` → ThemeService runs `core/theme/tokens.py refresh` → validated token JSON is watched and reloaded.
3. **Workspace overview:** Shell injects one WindowService → WindowService invokes the Python window scanner → JSON is parsed into shared window state → Workspace Overview consumes that state.
4. **Notifications:** Shell owns one NotificationService and injects it into notification center, popups, Quick Settings, and Settings. Notification ownership and local history are explicitly tracked.
5. **Experience switch:** Core persists mode state under XDG state; Shell watches `experience-mode.json` and gates optional surfaces. The shell currently reads this state through FileView rather than a direct QML D-Bus client.

## Known integration gaps / acceptance gates

- Source inspection is not a substitute for Quickshell runtime loading.
- No live test has yet verified panel focus, multi-monitor hotplug, IPC handler registration, notification-server coexistence, or shell restart/shutdown.
- The Quick Settings adapters and Core D-Bus daemon have separate, documented responsibilities; verify no overlapping control paths are introduced.
- Experience state is file-watched by QML; verify atomic replacement triggers FileView reload in the target Quickshell version.
- Wallpaper scheduler is started by a Process and polled every five minutes; verify process exit/restart behavior and ensure there is no duplicate scheduler from another user unit.
- Some QML surfaces may use direct process adapters instead of a shared typed IPC client. Keep this explicit and avoid adding a competing second backend.
- Runtime and hardware capabilities must display unavailable/error state when their adapters or system APIs are missing.

## Architecture constraints

- Keep UI in QML and system-facing operations in Python adapters/services.
- Reuse shared state/services; do not instantiate duplicate notification, theme, or window scanners per panel.
- Keep D-Bus contracts versioned and payloads bounded.
- Keep privileged actions behind the existing authorization helper/PolicyKit boundary.
- Daily remains the default; Hybrid Gaming remains reversible; development toolsets are optional.
- Never silently alter protected services, boot configuration, partitions, or the user's system.
