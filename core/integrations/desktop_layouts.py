#!/usr/bin/env python3
"""Versioned, atomic persistence for desktop layout presets and widget preferences."""
from __future__ import annotations
import argparse, fcntl, json, os, re, stat, tempfile
from pathlib import Path
from contextlib import contextmanager
from typing import Any

SCHEMA_VERSION = 1
WIDGET_KEYS = ("clock", "workspace", "media")
BUILTIN_LAYOUTS: dict[str, dict[str, Any]] = {
    "default": {"title": "Default", "description": "A balanced desktop with all widgets available.", "widgets": {"clock": True, "workspace": True, "media": True}},
    "minimal": {"title": "Minimal", "description": "A quiet desktop with only the clock.", "widgets": {"clock": True, "workspace": False, "media": False}},
    "productivity": {"title": "Productivity", "description": "Keep time and workspace context visible.", "widgets": {"clock": True, "workspace": True, "media": False}},
    "gaming": {"title": "Gaming", "description": "Keep the desktop clear while retaining media controls.", "widgets": {"clock": False, "workspace": False, "media": True}},
}
class LayoutError(RuntimeError):
    """Invalid or unavailable desktop layout operation."""

def config_path(environ: dict[str, str] | None = None) -> Path:
    env = os.environ if environ is None else environ
    raw = env.get("XDG_CONFIG_HOME", "").strip()
    base = Path(raw).expanduser() if raw and Path(raw).expanduser().is_absolute() else Path.home() / ".config"
    return base / "yujruu-os" / "desktop-layouts.json"

@contextmanager
def _state_lock(path: Path | None = None):
    target = path or config_path()
    target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    lock_path = target.with_name(target.name + ".lock")
    flags = os.O_CREAT | os.O_RDWR
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    fd = os.open(lock_path, flags, 0o600)
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid():
            raise LayoutError("Desktop layout lock file is not a private regular file owned by this user")
        os.fchmod(fd, 0o600)
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        try:
            fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)


def _default_state() -> dict[str, Any]:
    return {"version": SCHEMA_VERSION, "active": "default", "custom": {}, "widgets": dict(BUILTIN_LAYOUTS["default"]["widgets"]), "reducedMotion": False}

def _validate_layout(layout: Any) -> dict[str, Any]:
    if not isinstance(layout, dict) or not isinstance(layout.get("widgets"), dict):
        raise LayoutError("Layout must contain a widgets object")
    widgets = layout["widgets"]
    if set(widgets) != set(WIDGET_KEYS) or any(type(widgets[key]) is not bool for key in WIDGET_KEYS):
        raise LayoutError("Layout widget settings are invalid")
    return {"widgets": {key: widgets[key] for key in WIDGET_KEYS}}

def _layout_for(name: str, custom: dict[str, Any]) -> dict[str, Any]:
    if name in BUILTIN_LAYOUTS: return BUILTIN_LAYOUTS[name]
    if name in custom: return custom[name]
    raise LayoutError(f"Unknown desktop layout: {name}")

def load_state(path: Path | None = None) -> dict[str, Any]:
    target = path or config_path()
    try: raw = json.loads(target.read_text(encoding="utf-8"))
    except FileNotFoundError: return _default_state()
    except (OSError, UnicodeError, json.JSONDecodeError) as error: raise LayoutError(f"Could not read desktop layout settings: {error}") from error
    if not isinstance(raw, dict) or type(raw.get("version")) is not int or raw.get("version") != SCHEMA_VERSION: raise LayoutError("Unsupported or malformed desktop layout settings version")
    custom = raw.get("custom", {})
    if not isinstance(custom, dict): raise LayoutError("Custom layouts must be an object")
    normalized = {}
    for name, item in custom.items():
        if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,39}", name) or not isinstance(item, dict):
            raise LayoutError("A custom layout entry is invalid")
        normalized[name] = {"title": str(item.get("title", name))[:60], "description": str(item.get("description", "Custom layout"))[:160], **_validate_layout(item)}
    active = raw.get("active", "default")
    if not isinstance(active, str) or (active not in BUILTIN_LAYOUTS and active not in normalized):
        active = "default"
    widgets = raw.get("widgets", _layout_for(active, normalized)["widgets"])
    reduced_motion = raw.get("reducedMotion", False)
    if type(reduced_motion) is not bool:
        raise LayoutError("Reduced-motion preference must be a boolean")
    return {"version": SCHEMA_VERSION, "active": active, "custom": normalized, "widgets": _validate_layout({"widgets": widgets})["widgets"], "reducedMotion": reduced_motion}

def save_state(state: dict[str, Any], path: Path | None = None) -> None:
    target = path or config_path()
    target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, temporary = tempfile.mkstemp(prefix=".desktop-layouts-", suffix=".tmp", dir=target.parent)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(json.dumps(state, ensure_ascii=False, indent=2) + "\n")
            stream.flush(); os.fsync(stream.fileno())
        os.replace(temporary, target)
    except OSError:
        try: os.unlink(temporary)
        except OSError: pass
        raise

def snapshot(path: Path | None = None) -> dict[str, Any]:
    state = load_state(path)
    layouts = [{"name": name, **item, "custom": False} for name, item in BUILTIN_LAYOUTS.items()]
    layouts.extend({"name": name, **item, "custom": True} for name, item in state["custom"].items())
    return {"version": SCHEMA_VERSION, "active": state["active"], "widgets": state["widgets"], "reducedMotion": state["reducedMotion"], "layouts": layouts}

def apply_layout(name: str, path: Path | None = None) -> dict[str, Any]:
    with _state_lock(path):
        state = load_state(path)
        layout = _layout_for(name, state["custom"])
        previous = state["active"]
        state["active"] = name
        state["widgets"] = _validate_layout(layout)["widgets"]
        save_state(state, path)
        return {"previous": previous, "active": name, "widgets": state["widgets"]}

def save_custom(name: str, title: str, path: Path | None = None) -> dict[str, Any]:
    if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,39}", name): raise ValueError("Use a lowercase custom layout ID (letters, numbers, and hyphens)")
    if name in BUILTIN_LAYOUTS: raise ValueError("A built-in layout cannot be overwritten")
    if not isinstance(title, str) or not title.strip() or len(title.strip()) > 60: raise ValueError("Custom layout title must contain 1–60 characters")
    with _state_lock(path):
        state = load_state(path)
        state["custom"][name] = {"title": title.strip(), "description": "User-saved desktop layout", "widgets": dict(state["widgets"])}
        save_state(state, path)
    return {"saved": name, "title": title.strip()}

def delete_custom(name: str, path: Path | None = None) -> dict[str, Any]:
    with _state_lock(path):
        state = load_state(path)
        if name not in state["custom"]: raise ValueError("Only saved custom layouts can be deleted")
        del state["custom"][name]
        if state["active"] == name:
            state["active"] = "default"
            state["widgets"] = dict(BUILTIN_LAYOUTS["default"]["widgets"])
        save_state(state, path)
        return {"deleted": name, "active": state["active"], "widgets": state["widgets"]}

def set_widget(name: str, enabled: bool, path: Path | None = None) -> dict[str, Any]:
    if not isinstance(name, str) or name not in WIDGET_KEYS or type(enabled) is not bool: raise ValueError("Choose a supported widget and boolean visibility state")
    with _state_lock(path):
        state = load_state(path)
        state["widgets"][name] = enabled
        save_state(state, path)
        return {"active": state["active"], "widgets": state["widgets"]}

def set_reduced_motion(enabled: bool, path: Path | None = None) -> dict[str, bool]:
    if type(enabled) is not bool:
        raise ValueError("Reduced-motion state must be a boolean")
    with _state_lock(path):
        state = load_state(path)
        state["reducedMotion"] = enabled
        save_state(state, path)
    return {"reducedMotion": enabled}

def main() -> int:
    parser = argparse.ArgumentParser(description="Yujruu desktop layout preferences"); commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("snapshot"); apply = commands.add_parser("apply"); apply.add_argument("name")
    save = commands.add_parser("save"); save.add_argument("name"); save.add_argument("title")
    delete = commands.add_parser("delete"); delete.add_argument("name")
    widget = commands.add_parser("widget"); widget.add_argument("name", choices=WIDGET_KEYS); widget.add_argument("state", choices=("on", "off"))
    motion = commands.add_parser("motion"); motion.add_argument("state", choices=("on", "off"))
    args = parser.parse_args()
    try:
        if args.command == "snapshot": result = snapshot()
        elif args.command == "apply": result = apply_layout(args.name)
        elif args.command == "save": result = save_custom(args.name, args.title)
        elif args.command == "delete": result = delete_custom(args.name)
        elif args.command == "widget": result = set_widget(args.name, args.state == "on")
        else: result = set_reduced_motion(args.state == "on")
        print(json.dumps(result, ensure_ascii=False, indent=2)); return 0
    except (LayoutError, ValueError, OSError) as error:
        import sys
        print(str(error), file=sys.stderr); return 1
if __name__ == "__main__": raise SystemExit(main())
