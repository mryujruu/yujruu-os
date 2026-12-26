#!/usr/bin/env python3
"""Semantic color tokens and named appearance presets for Yujruu OS."""

from __future__ import annotations

import json
import math
import os
import tempfile
from pathlib import Path
from typing import Any

try:
    from ..paths import CONFIG_DIR, ensure_user_directories
except ImportError:
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from paths import CONFIG_DIR, ensure_user_directories

TOKEN_FILE = CONFIG_DIR / "theme-tokens.json"

PRESETS: dict[str, dict[str, str]] = {
    "deep-dark": {
        "background": "#09090B",
        "sidebar": "#101014",
        "surface": "#18181D",
        "elevated": "#202027",
        "text": "#F4F4F5",
        "secondary": "#A1A1AA",
        "muted": "#77727D",
        "accent": "#AC8FAB",
    },
    "midnight": {
        "background": "#0B1020",
        "sidebar": "#11182B",
        "surface": "#182238",
        "elevated": "#202D47",
        "text": "#F1F5FF",
        "secondary": "#A7B3CA",
        "muted": "#76849E",
        "accent": "#91A9FF",
    },
    "paper": {
        "background": "#F4F2EE",
        "sidebar": "#EAE6DF",
        "surface": "#FFFFFF",
        "elevated": "#F8F7F4",
        "text": "#242128",
        "secondary": "#5F5B66",
        "muted": "#77727D",
        "accent": "#7D5A87",
    },
}

VALID_PRESETS = {*PRESETS, "chromatic"}


def _hex(value: Any, label: str) -> str:
    if not isinstance(value, str) or len(value) != 7 or not value.startswith("#"):
        raise ValueError(f"{label} must be a six-digit hexadecimal color")
    try:
        int(value[1:], 16)
    except ValueError as error:
        raise ValueError(f"{label} must be a six-digit hexadecimal color") from error
    return value.upper()


def _rgb(value: str) -> tuple[float, float, float]:
    color = _hex(value, "Color")
    return tuple(int(color[index:index + 2], 16) / 255 for index in (1, 3, 5))


def _linear(channel: float) -> float:
    return channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4


def luminance(value: str) -> float:
    red, green, blue = (_linear(channel) for channel in _rgb(value))
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast_ratio(first: str, second: str) -> float:
    one, two = sorted((luminance(first), luminance(second)), reverse=True)
    return (one + 0.05) / (two + 0.05)


def _foreground(background: str) -> str:
    return "#FFFFFF" if contrast_ratio(background, "#FFFFFF") >= contrast_ratio(background, "#000000") else "#000000"


def build_tokens(
    preset: str = "deep-dark",
    accent: str | None = None,
    is_light: bool = False,
    chromatic: dict[str, Any] | None = None,
) -> dict[str, str]:
    if preset not in VALID_PRESETS:
        raise ValueError(f"Unknown theme preset: {preset}")

    if preset == "chromatic":
        palette = chromatic if isinstance(chromatic, dict) else {}
        base = {
            "background": palette.get("background", PRESETS["deep-dark"]["background"]),
            "sidebar": palette.get("sidebar", palette.get("surface", PRESETS["deep-dark"]["sidebar"])),
            "surface": palette.get("surface", PRESETS["deep-dark"]["surface"]),
            "elevated": palette.get("elevated", PRESETS["deep-dark"]["elevated"]),
            "text": palette.get("text", PRESETS["deep-dark"]["text"]),
            "secondary": palette.get("secondary", palette.get("muted", PRESETS["deep-dark"]["secondary"])),
            "muted": palette.get("muted", PRESETS["deep-dark"]["muted"]),
            "accent": palette.get("accent", PRESETS["deep-dark"]["accent"]),
        }
    else:
        base = dict(PRESETS["paper"] if is_light else PRESETS[preset])

    if accent is not None:
        base["accent"] = accent

    colors = {key: _hex(value, f"{key} color") for key, value in base.items()}
    primary_text = colors["text"]
    if contrast_ratio(primary_text, colors["background"]) < 4.5:
        primary_text = _foreground(colors["background"])

    secondary_text = colors["secondary"]
    if contrast_ratio(secondary_text, colors["background"]) < 3.0:
        secondary_text = primary_text

    tokens = {
        "background.canvas": colors["background"],
        "background.sidebar": colors["sidebar"],
        "surface.card": colors["surface"],
        "surface.elevated": colors["elevated"],
        "surface.overlay": colors["background"],
        "text.primary": primary_text,
        "text.secondary": secondary_text,
        "text.muted": colors["muted"],
        "accent.primary": colors["accent"],
        "accent.foreground": _foreground(colors["accent"]),
        "accent.subtle": colors["surface"],
        "border.default": colors["elevated"],
        "border.focus": colors["accent"],
        "status.success": "#3F8F68",
        "status.warning": "#B8873B",
        "status.error": "#C45A62",
    }

    if contrast_ratio(tokens["text.primary"], tokens["background.canvas"]) < 4.5:
        raise ValueError("Generated primary text token does not meet contrast requirements")
    if contrast_ratio(tokens["accent.foreground"], tokens["accent.primary"]) < 4.5:
        raise ValueError("Generated accent foreground does not meet contrast requirements")
    return tokens


def write_tokens(tokens: dict[str, str], path: Path | None = None) -> None:
    if not isinstance(tokens, dict) or set(tokens) != {
        "background.canvas", "background.sidebar", "surface.card", "surface.elevated",
        "surface.overlay", "text.primary", "text.secondary", "text.muted",
        "accent.primary", "accent.foreground", "accent.subtle", "border.default",
        "border.focus", "status.success", "status.warning", "status.error",
    }:
        raise ValueError("Theme token map is incomplete or contains unknown keys")
    for key, value in tokens.items():
        _hex(value, key)
    if contrast_ratio(tokens["text.primary"], tokens["background.canvas"]) < 4.5:
        raise ValueError("Primary text and canvas background do not meet contrast requirements")
    if contrast_ratio(tokens["accent.foreground"], tokens["accent.primary"]) < 4.5:
        raise ValueError("Accent foreground and accent background do not meet contrast requirements")

    target = path or TOKEN_FILE
    target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, temporary = tempfile.mkstemp(prefix=".theme-tokens.", suffix=".tmp", dir=target.parent, text=True)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            os.fchmod(stream.fileno(), 0o600)
            json.dump(tokens, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, target)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def refresh_from_appearance() -> dict[str, str]:
    try:
        from .. import appearance
    except ImportError:
        import appearance
    settings = appearance.load()
    chromatic = settings.get("chromatic")
    accent = settings.get("accentColor")
    preset = settings.get("themePreset", "deep-dark")
    chromatic_active = isinstance(chromatic, dict) and chromatic.get("enabled") is True
    if preset == "chromatic" and chromatic_active and chromatic.get("accent"):
        accent = chromatic.get("accent")
    elif preset == "chromatic" and not chromatic_active:
        preset = "deep-dark"
    tokens = build_tokens(
        preset=preset,
        accent=accent,
        is_light=settings.get("isLight", False),
        chromatic=chromatic if chromatic_active else None,
    )
    write_tokens(tokens)
    return tokens


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description="Yujruu semantic theme tokens")
    parser.add_argument("command", choices=("refresh", "preview"))
    parser.add_argument("--preset", choices=sorted(VALID_PRESETS), default="deep-dark")
    parser.add_argument("--accent")
    args = parser.parse_args()
    if args.command == "refresh":
        result = refresh_from_appearance()
    else:
        result = build_tokens(args.preset, accent=args.accent)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
