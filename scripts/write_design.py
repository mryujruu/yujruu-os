
from pathlib import Path
import os

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_FILE = PROJECT_ROOT / "docs" / "DESIGN.md"

CONTENT = r"""# Yujruu OS — Design Specification

## 1. Design Vision

Yujruu OS is an Arch-based Linux distribution designed around a
custom, lightweight desktop experience.

Its design combines three priorities:

- Gaming
- Development
- Daily Use

The interface should feel like a coherent Linux desktop environment,
not a collection of unrelated applications or a copy of another OS.

The design direction is independently developed for Yujruu OS.
It draws on general Linux desktop usability principles while maintaining
its own visual language, interaction model, and implementation.

## 2. Core Design Principles

### 2.1 Linux-Native

- Preserve Linux desktop conventions.
- Use native Qt 6 and QML components where appropriate.
- Integrate naturally with Hyprland and Wayland.
- Avoid imitating Windows desktop layouts.

### 2.2 Minimalism

- Show information when it is useful.
- Avoid unnecessary visual elements.
- Keep frequently used controls easy to reach.
- Prefer compact interfaces over oversized panels.

### 2.3 Lightweight Performance

- Avoid unnecessary background processes.
- Avoid continuous polling when event-driven updates are possible.
- Load expensive components only when needed.
- Keep animations smooth without wasting system resources.

### 2.4 Consistency

- Use shared design tokens.
- Maintain consistent spacing, typography, and corner radii.
- Keep interaction patterns predictable.
- Reuse components instead of implementing visually different
  versions of the same control.

### 2.5 User Control

- Allow users to customize appearance and behavior.
- Make optional features configurable.
- Provide clear feedback for system-level actions.
- Never silently apply disruptive system changes.

## 3. Visual Identity

### 3.1 Overall Appearance

The desktop should have a modern, calm, and refined appearance.

Preferred characteristics:

- Dark and light appearance support.
- Subtle transparency.
- Controlled background blur.
- Soft shadows where necessary.
- Rounded corners with consistent proportions.
- Smooth transitions.
- Restrained accent colors.

Avoid:

- Excessive gradients.
- Excessive glow effects.
- Heavy borders around every element.
- Large decorative headers.
- Unnecessary desktop clutter.
- Windows-style control panels.

### 3.2 Color System

The Chromatic Engine owns the shared color system.

It supports:

- Dynamic color extraction from wallpapers.
- Manual accent color selection.
- Light and dark appearance.
- Theme presets.
- Consistent colors across shell components and applications.

Color roles should include:

- Background
- Surface
- Elevated Surface
- Primary Text
- Secondary Text
- Muted Text
- Accent
- Accent Foreground
- Border
- Success
- Warning
- Error

Components should consume semantic color roles instead of defining
unrelated hardcoded colors.

### 3.3 Typography

Typography should prioritize readability and compact presentation.

Guidelines:

- Use a consistent font family.
- Use a clear hierarchy between headings and body text.
- Avoid unnecessarily large text.
- Use tabular numbers for system statistics when appropriate.
- Keep icon and text alignment consistent.

### 3.4 Spacing

Use a consistent spacing scale throughout the interface.

Recommended base scale:

- 4 px: Very small gaps.
- 8 px: Compact spacing.
- 12 px: Standard internal spacing.
- 16 px: Component spacing.
- 24 px: Section spacing.
- 32 px: Major layout spacing.

These values are guidelines, not mandatory dimensions for every
component.

## 4. Desktop Shell

The Desktop Shell is the main visual layer of Yujruu OS.

It is built around Quickshell, Qt 6, and QML.

Its components should remain modular and independently maintainable.

### 4.1 Dock

The Dock is a compact application access and window management surface.

Design direction:

- Horizontal layout positioned at the bottom.
- Floating appearance.
- Centered alignment.
- Translucent background.
- Subtle blur.
- Compact application icons.
- Clear active application indicator.
- Smooth hover feedback.
- Running application indicators.

The Dock should not become a large taskbar.

Window previews and application interactions should remain accessible
without permanently displaying unnecessary information.

Power actions should remain separate from power profiles.

### 4.2 Dynamic Island

The Dynamic Island is a small contextual desktop surface.

It can display:

- Notifications.
- Media information.
- Relevant temporary system events.
- Optional quick controls.

Behavior:

- Remain compact when inactive.
- Expand when relevant information is available.
- Support automatic dismissal.
- Allow the user to hide or configure it.
- Avoid blocking important screen content.

### 4.3 Quick Settings

Quick Settings provides immediate access to commonly used controls.

Its interface should prioritize frequently used actions and avoid
duplicating the complete Settings application.

Controls may include:

- Network.
- Bluetooth.
- Audio output selection.
- Microphone controls.
- Brightness.
- Appearance.
- Power profile.
- Night Light where supported.
- Airplane Mode where supported.

Only controls supported by the current hardware and system should be displayed.

Detailed configuration remains inside the Settings application.

### 4.4 Session Drawer

The Session Drawer provides access to session-level actions.

Keep session actions visually distinct from performance profiles.

Session actions:

- Lock Screen.
- Sleep.
- Restart.
- Shut Down.
- Log Out.

Power profiles:

- Balanced.
- Performance.
- Power Saver.

Actions that can interrupt the current session should have appropriate
confirmation or clear feedback.

### 4.5 Workspace Overview and Smart Window Layouts

Workspace Overview provides a visual representation of virtual desktops and their windows.

It may include:

- Workspace visualization.
- Window previews.
- Workspace switching.
- Window selection.
- Clear indication of the active workspace.

Smart Window Layouts provide optional arrangements for organizing windows.

Design requirements:

- Integrate with Hyprland.
- Keep layouts predictable.
- Allow keyboard interaction.
- Avoid unnecessary animations.
- Never replace the user's normal window-management behavior.

These features should remain lightweight and independently configurable.

## 5. App Launcher

The App Launcher should be search-first.

Primary design:

- Centered interface.
- Prominent search input.
- Keyboard-oriented navigation.
- Compact search results.
- Application icons displayed beside application names.
- Clear result descriptions.
- Consistent icon sizing and alignment.
- Clear visual distinction between selected and unselected results.

Application icons are an essential part of the search results and must not be removed.

The default experience should not be a grid of favorite applications.

Search should support:

- Installed applications.
- System actions.
- Available launcher commands.
- Relevant settings destinations.

A circular launcher can exist as an optional presentation mode.
It must not replace the default search-focused experience.

## 6. Wallpaper Center

Wallpaper Center is a dedicated full-screen wallpaper browsing
experience.

### 6.1 Main Presentation

- Full-screen wallpaper preview.
- Carousel-style wallpaper navigation.
- Nearby wallpaper previews.
- Floating horizontal thumbnail strip near the bottom.
- Smooth movement between wallpapers.
- Minimal interface elements.

Do not use a conventional sidebar and grid as the primary design.

### 6.2 Interaction

- Arrow keys navigate between wallpapers.
- Mouse wheel can navigate the carousel.
- Clicking a wallpaper selects its preview.
- Enter confirms and commits the selection.
- Escape cancels the temporary preview.
- Cancellation restores the previously committed wallpaper.
- Cancellation restores the previous extracted colors, accent color, and appearance state.

Previewing must not permanently save a wallpaper selection.

The previous committed state must remain intact until the user confirms the new selection.

### 6.3 Wallpaper Sources

Support:

- Local wallpapers.
- Online wallpaper collections.
- xLonely as an online wallpaper source.
- Optional live wallpapers.
- Wallpaper collections and categories.

Online sources must not prevent local wallpaper browsing from working.

Local wallpaper browsing must remain available when network access is unavailable.

### 6.4 Transitions

Wallpaper changes should use smooth transitions where supported.

Transitions must not cause excessive CPU or GPU usage.

## 7. Settings Application

Settings should be organized into clear categories.

Current categories include:

- Appearance
- Display
- Sound
- Network
- Bluetooth
- Keyboard & Mouse
- Power & Battery
- Hardware
- Gaming
- System
- About

### 7.1 Settings Layout

- Clear category navigation.
- Compact content sections.
- Searchable settings.
- Consistent controls.
- Descriptive labels.
- Useful status information.

Avoid turning every category into a dashboard full of unrelated cards.

### 7.2 Appearance Settings

Appearance settings control shared visual preferences.

They should integrate with the Chromatic Engine.

Users should be able to configure:

- Accent color.
- Light or dark appearance.
- Transparency.
- Blur.
- Theme presets.
- Wallpaper-related color behavior.
- Desktop layout presets.

### 7.3 Background Services

The Background Services page should explain what is running.

For each relevant service, show:

- Service name.
- Current state.
- Resource usage when available.
- Why it exists.
- Whether it is optional.
- Available user controls.

Critical dependencies must be protected.

The firewall must remain active by default.

Optional services should not be enabled unnecessarily.

Restore Defaults should provide a predictable way to recover
the recommended service configuration.

## 8. Home Dashboard

The Home Dashboard is a compact overview of the system.

It should prioritize useful information rather than becoming a
complete system administration interface.

Possible overview information:

- CPU usage.
- Memory usage.
- GPU information when available.
- Storage summary.
- Current environment profile.
- Basic system health.
- Important system notifications.

The dashboard should consume shared System Monitor data rather than implementing its own monitoring engine.

Detailed hardware inspection belongs in Hardware Center.

Yujruu Command Center provides access to important system tools and management actions without turning the Home Dashboard into a crowded control panel.

The dashboard should provide access to deeper tools without
duplicating their complete functionality.

## 9. Hardware Center

Hardware Center is a dedicated system information and diagnostics area.

It may organize information into:

- CPU.
- Memory.
- GPU.
- Storage.
- Motherboard and BIOS.
- Audio.
- Network.
- USB and PCI devices.
- Cooling and sensors.
- Boot and system information.

Hardware inspection should be performed on demand where possible.

Unavailable hardware information should be clearly identified instead
of being presented as an error.

## 10. Full Experience Switch

Yujruu OS keeps one coherent desktop experience. Feature modes modify only
the settings they own and must not create separate desktop environments,
sessions, or competing system profiles.

### Daily Use

The normal desktop state and default behavior. It remains available at all
times and is the baseline to which reversible feature changes return.

### Hybrid Gaming Mode

A reversible optimization layer over the current session. It may use supported
power profiles, GameMode, optional overlays, and per-game settings when those
integrations are available. It must record previous values, restore only
settings it owns, and roll back partial transitions when an operation fails.

### Development Tooling

Optional developer tools, language toolchains, and workspace presets. These
are explicit feature bundles and do not create a separate operating-system
profile or desktop session. Installing or removing toolchains must preserve
project data and require clear user confirmation.

### Lightweight Optimizations

Individual user-controlled adjustments to animations, blur, and optional
effects. They are not a separate environment profile and must be reversible.

Mode transitions must be predictable, report failures clearly, and never
silently uninstall applications, delete user files, stop protected services,
or overwrite unrelated user changes.

## 11. Widgets

Widgets should be optional and independently configurable.

Examples:

- Desktop Clock.
- Weather.
- Desktop System Monitor.

The Desktop System Monitor widget must reuse the shared System Monitor data source.

Yujruu Observatory and other monitoring interfaces must also consume the same shared monitoring data instead of creating duplicate monitoring engines.

Guidelines:

- Keep widgets visually lightweight.
- Avoid unnecessary permanent screen space.
- Allow users to hide them.
- Avoid excessive update frequencies.
- Maintain visual consistency with the desktop.

Widgets should not make the desktop feel crowded.

## 12. Notifications

The notification system should provide clear and useful feedback.

Design requirements:

- Consistent notification appearance.
- Appropriate placement.
- Configurable duration.
- Clear application identity.
- Notification history.
- Ability to dismiss notifications.

Notifications should not unnecessarily interrupt full-screen
applications or gaming sessions.

## 13. Animation and Motion

Motion should communicate state changes and improve navigation.

Preferred behavior:

- Smooth transitions.
- Consistent animation timing.
- Subtle hover feedback.
- Natural opening and closing transitions.
- No unnecessary continuous animations.

Animation must remain responsive on modest hardware.

Where appropriate, respect reduced-motion preferences.

## 14. Interaction Guidelines

### Mouse

- Interactive areas should have clear hover feedback.
- Click targets should be comfortable to use.
- Menus should open predictably.
- Avoid accidental activation.

### Keyboard

- Important interfaces should support keyboard navigation.
- Search should be easy to access.
- Escape should close or cancel temporary interfaces.
- Enter should confirm appropriate selections.
- Focus should remain visually identifiable.

### Touch and Input Flexibility

Components should avoid assuming that every interaction is performed
with a mouse.

## 15. Accessibility

The interface should remain usable for different users and display
configurations.

Requirements:

- Readable contrast.
- Clear focus indicators.
- Understandable labels.
- Keyboard navigation.
- Scalable layouts.
- Avoid communicating important states through color alone.
- Respect reduced-motion preferences where possible.

## 16. Responsive Layout

The desktop should adapt to different resolutions and monitor sizes.

Guidelines:

- Avoid fixed dimensions where they are not necessary.
- Keep important content visible.
- Prevent panels from exceeding screen boundaries.
- Adapt spacing when available space is limited.
- Support multiple monitors.
- Avoid assuming a single display resolution.

## 17. Performance Guidelines

Performance is a design requirement, not an afterthought.

- Avoid unnecessary background polling.
- Prefer event-driven updates.
- Avoid repeatedly loading the same resources.
- Keep QML component trees manageable.
- Avoid expensive effects when they are not visible.
- Release resources when temporary interfaces close.
- Keep system monitoring separate from visual presentation.
- Do not block the interface with long-running operations.

## 18. Component Architecture

Shared visual components should be reusable.

Potential shared components include:

- Buttons.
- Icon Buttons.
- Cards.
- Menus.
- Popovers.
- Sliders.
- Toggles.
- Search Fields.
- Tooltips.
- Notification Surfaces.
- Section Headers.
- Status Indicators.

Each component should have:

- A clear responsibility.
- Consistent visual behavior.
- Predictable properties.
- Minimal dependencies.
- Appropriate keyboard behavior.

## 19. Design Ownership

The design responsibilities are divided between project subsystems.

| Subsystem | Design Responsibility |
|---|---|
| Desktop Shell | Desktop surfaces and shell interaction |
| Dock | Application and window access |
| App Launcher | Search and application launching |
| Wallpaper Center | Wallpaper browsing and selection |
| Chromatic Engine | Shared colors and theme behavior |
| Settings | System configuration interface |
| Hardware Center | Hardware information and diagnostics |
| Notification System | Notifications and history |
| System Monitor | Resource information |
| Full Experience Switch | Unified, reversible feature-mode behavior |

A subsystem should not independently redefine shared visual rules.

## 20. Design Decision Rules

When evaluating a new interface or feature:

1. Does it solve a real user problem?
2. Does it fit the existing architecture?
3. Does it duplicate an existing feature?
4. Can it remain lightweight?
5. Is it consistent with the visual identity?
6. Can users configure or disable it when appropriate?
7. Does it work with keyboard navigation?
8. Does it behave correctly on different screen sizes?

If a feature adds complexity without meaningful value, it should not
be included by default.

## 21. Design Status

This document defines the intended design direction.

It does not claim that every described component is already
implemented.

Implementation status is tracked separately in ROADMAP.md.

Architecture and subsystem responsibilities are documented in
ARCHITECTURE.md.
"""


def main():
    if not PROJECT_ROOT.is_dir():
        raise FileNotFoundError(
            f"Project directory not found: {PROJECT_ROOT}"
        )

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    temporary_file = OUTPUT_FILE.with_suffix(".md.tmp")

    try:
        temporary_file.write_text(CONTENT, encoding="utf-8")
        os.replace(temporary_file, OUTPUT_FILE)

        written_content = OUTPUT_FILE.read_text(encoding="utf-8")

        if written_content != CONTENT:
            raise RuntimeError("Design document verification failed.")

        line_count = len(written_content.splitlines())
        size = OUTPUT_FILE.stat().st_size

        print("Design document created successfully.")
        print(f"Path: {OUTPUT_FILE}")
        print(f"Lines: {line_count}")
        print(f"Size: {size} bytes")
        print("Verification: PASS")

    finally:
        if temporary_file.exists():
            temporary_file.unlink()


if __name__ == "__main__":
    main()
