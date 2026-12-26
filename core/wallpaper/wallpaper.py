
#!/usr/bin/env python3

import argparse
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile

from pathlib import Path
from datetime import datetime, timezone

from PIL import Image, ImageOps


# --------------------------------------------------
# Core Imports
# --------------------------------------------------

try:
    from ..paths import (
        WALLPAPERS_DIR,
        DATA_DIR,
        CACHE_DIR as YUJRUU_CACHE_DIR,
        ensure_user_directories,
    )
    from .. import appearance

except ImportError:
    CORE_DIR = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(CORE_DIR))

    from paths import (
        WALLPAPERS_DIR,
        DATA_DIR,
        CACHE_DIR as YUJRUU_CACHE_DIR,
        ensure_user_directories,
    )
    import appearance


# --------------------------------------------------
# Chromatic Engine Import
# --------------------------------------------------

CHROMATIC_FILE = Path(__file__).with_name("chromatic.py")

spec = importlib.util.spec_from_file_location(
    "yujruu_chromatic",
    CHROMATIC_FILE,
)

if spec is None or spec.loader is None:
    raise ImportError(
        f"Cannot load Chromatic Engine: {CHROMATIC_FILE}"
    )

chromatic_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(chromatic_module)

extract_palette = chromatic_module.extract_palette


# --------------------------------------------------
# Paths
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[2]

WALLPAPER_DATA_DIR = DATA_DIR / "wallpaper"

STATE_FILE = WALLPAPER_DATA_DIR / "state.json"
PREVIEW_FILE = WALLPAPER_DATA_DIR / "preview.json"

LEGACY_STATE_FILE = ROOT / "core" / "wallpaper" / "state.json"

CACHE_DIR = YUJRUU_CACHE_DIR / "wallpapers"
MANIFEST_FILE = CACHE_DIR / "manifest.json"

SUPPORTED = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
    ".bmp",
    ".gif",
}

THUMB_SIZE = (640, 420)
MAX_THUMBNAIL_CACHE_BYTES = 256 * 1024 * 1024
MAX_DISCOVERY_DEPTH = 3
MAX_DISCOVERY_FILES = 6000


DEFAULT_STATE = {
    "currentWallpaper": None,
    "source": "local",
    "mode": "static",
}


# --------------------------------------------------
# JSON Operations
# --------------------------------------------------

def load_json(path, default):
    try:
        return json.loads(
            path.read_text(encoding="utf-8")
        )

    except (OSError, UnicodeError, json.JSONDecodeError):
        return default.copy()


def save_json(path, data):
    path.parent.mkdir(
        parents=True,
        exist_ok=True,
        mode=0o700,
    )

    file_descriptor, temporary_path = tempfile.mkstemp(
        prefix=f".{path.name}.",
        suffix=".tmp",
        dir=path.parent,
        text=True,
    )

    try:
        with os.fdopen(file_descriptor, "w", encoding="utf-8") as stream:
            os.fchmod(stream.fileno(), 0o600)
            json.dump(data, stream, indent=4, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())

        os.replace(temporary_path, path)

        directory_fd = os.open(
            path.parent,
            os.O_RDONLY | getattr(os, "O_DIRECTORY", 0),
        )
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)

    finally:
        if os.path.exists(temporary_path):
            os.unlink(temporary_path)


# --------------------------------------------------
# State
# --------------------------------------------------

def load_state():
    ensure_user_directories()

    if STATE_FILE.exists():
        return load_json(
            STATE_FILE,
            DEFAULT_STATE,
        )

    if LEGACY_STATE_FILE.exists():
        state = load_json(
            LEGACY_STATE_FILE,
            DEFAULT_STATE,
        )

        save_json(
            STATE_FILE,
            state,
        )

        return state

    return DEFAULT_STATE.copy()


def save_state(state):
    save_json(
        STATE_FILE,
        state,
    )


def load_preview():
    if not PREVIEW_FILE.exists():
        return None

    preview = load_json(
        PREVIEW_FILE,
        {},
    )

    if not isinstance(preview, dict):
        return None

    if preview.get("active") is not True:
        return None

    required = (
        "previewWallpaper",
        "previousState",
        "previousAppearance",
    )
    if any(key not in preview for key in required):
        return None

    if (
        not isinstance(preview["previewWallpaper"], str)
        or not isinstance(preview["previousState"], dict)
        or not isinstance(preview["previousAppearance"], dict)
    ):
        return None

    previous_wallpaper = preview["previousState"].get("currentWallpaper")
    if previous_wallpaper is not None and not isinstance(previous_wallpaper, str):
        return None

    return preview


def clear_preview() -> bool:
    try:
        PREVIEW_FILE.unlink(missing_ok=True)
        return True
    except OSError as error:
        print(f"Preview cleanup failed: {error}", file=sys.stderr)
        return False


# --------------------------------------------------
# Wallpaper Discovery
# --------------------------------------------------

def wallpaper_directories():
    return [
        WALLPAPERS_DIR,
        Path.home() / "Pictures" / "Wallpapers",
        Path.home() / "Pictures",
        Path.home() / "Downloads",
    ]


def find_wallpapers():
    found = {}

    for folder in wallpaper_directories():
        if not folder.is_dir():
            continue
        try:
            for current_root, directories, filenames in os.walk(folder, topdown=True, followlinks=False):
                current = Path(current_root)
                depth = len(current.relative_to(folder).parts)
                if depth >= MAX_DISCOVERY_DEPTH:
                    directories[:] = []
                else:
                    directories[:] = [
                        name for name in directories
                        if not (current / name).is_symlink()
                    ]
                for filename in filenames:
                    file = current / filename
                    if not file.is_symlink() and file.is_file() and file.suffix.lower() in SUPPORTED:
                        resolved = file.resolve()
                        found[str(resolved)] = resolved
                        if len(found) >= MAX_DISCOVERY_FILES:
                            break
                if len(found) >= MAX_DISCOVERY_FILES:
                    break
        except OSError:
            continue
        if len(found) >= MAX_DISCOVERY_FILES:
            break

    return sorted(found.values(), key=lambda item: item.name.casefold())


# --------------------------------------------------
# Chromatic Engine
# --------------------------------------------------

def update_chromatic_palette(image_path):
    try:
        current_appearance = appearance.load()
        current_chromatic = current_appearance.get("chromatic")
        if (
            not isinstance(current_chromatic, dict)
            or current_chromatic.get("enabled") is not True
            or current_chromatic.get("autoExtract") is not True
        ):
            # Do not decode/extract colors unless the user explicitly enabled follow mode.
            return None

        image = Path(image_path).expanduser().resolve()
        palette = extract_palette(image)

        if not isinstance(palette, dict):
            raise ValueError(
                "Chromatic Engine returned invalid palette data."
            )

        required_colors = (
            "accent",
            "secondary",
            "background",
            "surface",
            "text",
            "muted",
            "colors",
        )

        for key in required_colors:
            if key not in palette:
                raise ValueError(
                    f"Missing palette value: {key}"
                )

        chromatic_settings = {
            **current_chromatic,
            "enabled": True,
            "accent": palette["accent"],
            "secondary": palette["secondary"],
            "background": palette["background"],
            "surface": palette["surface"],
            "text": palette["text"],
            "muted": palette["muted"],
            "colors": palette["colors"],
            "sourceWallpaper": str(image),
            "generatedAt": palette.get(
                "generatedAt",
                datetime.now(timezone.utc).isoformat(),
            ),
        }

        appearance.save({
            "accentColor": palette["accent"],
            "chromatic": chromatic_settings,
        })

        print(
            "Chromatic palette updated: "
            f"{palette['accent']}"
        )

        return palette

    except Exception as error:
        print(
            f"Chromatic Engine warning: {error}",
            file=sys.stderr,
        )

        return None


# Backwards-compatible function name.
def update_accent_color(image_path):
    palette = update_chromatic_palette(
        image_path
    )

    if palette:
        return palette.get("accent")

    return None


# --------------------------------------------------
# Thumbnail Cache
# --------------------------------------------------

def cache_key(image_path):
    stat = image_path.stat()

    raw = (
        f"{image_path}:"
        f"{stat.st_mtime_ns}:"
        f"{stat.st_size}"
    )

    return hashlib.sha256(
        raw.encode()
    ).hexdigest()


def create_thumbnail(image_path):
    try:
        CACHE_DIR.mkdir(
            parents=True,
            exist_ok=True,
        )
        key = cache_key(image_path)
        output = CACHE_DIR / f"{key}.jpg"
        if output.exists():
            return output

        with Image.open(image_path) as source:
            source.seek(0)

            image = ImageOps.exif_transpose(
                source
            )

            image = image.convert("RGB")

            image = ImageOps.fit(
                image,
                THUMB_SIZE,
                method=Image.Resampling.LANCZOS,
            )

            image.save(
                output,
                "JPEG",
                quality=85,
                optimize=True,
            )

        return output

    except Exception as error:
        print(
            f"Thumbnail error: {image_path}: {error}",
            file=sys.stderr,
        )

        return None


def _prune_thumbnail_cache(manifest):
    cache_root = CACHE_DIR.resolve()
    referenced = {}
    total = 0
    for item in manifest:
        try:
            candidate = Path(item.get("thumbnail", "")).resolve()
            if candidate.is_relative_to(cache_root) and candidate.is_file():
                info = candidate.stat()
                referenced[candidate] = (item, info)
                total += info.st_size
        except (OSError, ValueError):
            item["thumbnail"] = item.get("path", "")
            continue

    for cached in sorted(referenced, key=lambda path: referenced[path][1].st_mtime):
        if total <= MAX_THUMBNAIL_CACHE_BYTES:
            break
        try:
            size = cached.stat().st_size
            cached.unlink()
            total -= size
            referenced[cached][0]["thumbnail"] = referenced[cached][0]["path"]
        except OSError:
            continue

    for orphan in cache_root.glob("*.jpg") if cache_root.exists() else ():
        try:
            if orphan.resolve() not in referenced:
                orphan.unlink()
        except OSError:
            continue
    return manifest


def generate_cache():
    wallpapers = find_wallpapers()

    manifest = []

    for index, image in enumerate(wallpapers, 1):
        thumbnail = create_thumbnail(image)
        manifest.append({
            "index": index,
            "path": str(image),
            "thumbnail": str(thumbnail) if thumbnail else str(image),
            "name": image.name,
            "extension": image.suffix.lower(),
        })

    manifest = _prune_thumbnail_cache(manifest)
    save_json(MANIFEST_FILE, manifest)

    print(
        json.dumps(
            manifest,
            indent=4,
        )
    )


# --------------------------------------------------
# Applying Wallpapers
# --------------------------------------------------

def run_awww(image_path):
    image = Path(image_path).expanduser().resolve()

    if not image.is_file():
        raise FileNotFoundError(
            f"Wallpaper does not exist: {image}"
        )

    if image.suffix.lower() not in SUPPORTED:
        raise ValueError(
            "Unsupported wallpaper format."
        )

    transition_type = "fade"
    transition_duration = 2.0
    try:
        try:
            from . import library as wallpaper_library
        except ImportError:
            from core.wallpaper import library as wallpaper_library
        transition = wallpaper_library.load_library().get("transition", {})
        allowed = {"fade", "left", "right", "top", "bottom", "wipe", "wave", "grow", "center", "outer", "any", "random"}
        candidate_type = transition.get("type")
        candidate_duration = transition.get("durationSeconds")
        if candidate_type in allowed and isinstance(candidate_duration, (int, float)) and not isinstance(candidate_duration, bool) and 0 <= candidate_duration <= 10:
            transition_type = candidate_type
            transition_duration = float(candidate_duration)
    except Exception as error:
        print(f"Wallpaper transition settings warning: {error}", file=sys.stderr)

    try:
        result = subprocess.run(
            [
                "awww",
                "img",
                "--transition-type",
                transition_type,
                "--transition-duration",
                f"{transition_duration:g}",
                str(image),
            ],
            check=False,
            capture_output=True,
            text=True,
            timeout=30,
        )

    except FileNotFoundError:
        raise RuntimeError(
            "awww is not installed."
        )

    except subprocess.TimeoutExpired:
        raise RuntimeError(
            "awww timed out while applying wallpaper."
        )

    if result.returncode != 0:
        raise RuntimeError(
            result.stderr.strip()
            or "awww failed to apply wallpaper."
        )

    return image


def _clear_wallpaper_to_theme_background():
    try:
        from ..theme import tokens as theme_tokens
    except ImportError:
        from theme import tokens as theme_tokens

    palette = theme_tokens.refresh_from_appearance()
    background = palette.get("background.canvas", "#09090B")
    if not isinstance(background, str) or len(background) != 7 or not background.startswith("#"):
        background = "#09090B"

    result = subprocess.run(
        ["awww", "clear", background[1:]],
        check=False,
        capture_output=True,
        text=True,
        timeout=30,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "awww failed to clear the wallpaper")


def apply_wallpaper(path, update_colors=True):
    try:
        image = run_awww(path)

        if update_colors:
            update_chromatic_palette(image)

        state = {
            "currentWallpaper": str(image),
            "source": "local",
            "mode": "static",
            "updatedAt": datetime.now(
                timezone.utc
            ).isoformat(),
        }

        save_state(state)

        print(
            f"Wallpaper applied: {image.name}"
        )

        return True

    except Exception as error:
        print(
            f"Wallpaper error: {error}",
            file=sys.stderr,
        )

        return False


# --------------------------------------------------
# Preview System
# --------------------------------------------------

def preview_wallpaper(path):
    image = Path(
        path
    ).expanduser().resolve()

    if not image.is_file():
        print(
            "Error: Wallpaper does not exist.",
            file=sys.stderr,
        )
        return False

    if image.suffix.lower() not in SUPPORTED:
        print(
            "Error: Unsupported wallpaper format.",
            file=sys.stderr,
        )
        return False

    existing_preview = load_preview()

    # Capture the currently visible appearance.
    current_appearance = appearance.load()

    if existing_preview:
        try:
            original_state = existing_preview[
                "previousState"
            ]

            original_appearance = existing_preview[
                "previousAppearance"
            ]

        except KeyError:
            print(
                "Error: Existing preview data is incomplete.",
                file=sys.stderr,
            )
            return False

    else:
        original_state = load_state()
        original_appearance = current_appearance

    preview_data = {
        "active": True,
        "previewWallpaper": str(image),
        "previousState": original_state,
        "previousAppearance": original_appearance,
        "startedAt": datetime.now(
            timezone.utc
        ).isoformat(),
    }

    try:
        # Save rollback information before changing anything.
        save_json(
            PREVIEW_FILE,
            preview_data,
        )

        run_awww(image)

        update_chromatic_palette(image)

        print(
            f"Previewing: {image.name}"
        )

        return True

    except Exception as error:
        print(
            f"Preview error: {error}",
            file=sys.stderr,
        )

        try:
            if existing_preview:
                # Restore the last successful preview.
                previous_wallpaper = Path(
                    existing_preview["previewWallpaper"]
                ).expanduser()

                if previous_wallpaper.is_file():
                    run_awww(previous_wallpaper)

                # Restore the appearance of that preview.
                appearance.write_config(
                    current_appearance
                )

                # Restore the previous successful preview metadata.
                save_json(
                    PREVIEW_FILE,
                    existing_preview,
                )

            else:
                # Restore the original desktop wallpaper.
                previous_wallpaper = original_state.get(
                    "currentWallpaper"
                )

                if previous_wallpaper:
                    previous_wallpaper = Path(
                        previous_wallpaper
                    ).expanduser()

                    if previous_wallpaper.is_file():
                        run_awww(previous_wallpaper)

                # Restore the original appearance configuration.
                appearance.write_config(
                    original_appearance
                )

                # Restore the original wallpaper state.
                save_state(original_state)

                clear_preview()

        except Exception as rollback_error:
            print(
                f"Preview rollback warning: {rollback_error}",
                file=sys.stderr,
            )

        return False


def commit_preview():
    preview = load_preview()

    if not preview:
        print(
            "No active wallpaper preview."
        )
        return False

    image = Path(
        preview["previewWallpaper"]
    )

    if not image.is_file():
        print(
            "Preview wallpaper no longer exists."
        )
        return False

    state = {
        "currentWallpaper": str(image),
        "source": "local",
        "mode": "static",
        "updatedAt": datetime.now(
            timezone.utc
        ).isoformat(),
    }

    try:
        save_state(state)
        if not clear_preview():
            print("Wallpaper was applied, but its preview rollback record could not be cleared.", file=sys.stderr)
            return False

        print(
            f"Wallpaper confirmed: {image.name}"
        )

        return True

    except Exception as error:
        print(
            f"Commit error: {error}",
            file=sys.stderr,
        )

        return False


def cancel_preview():
    preview = load_preview()

    if not preview:
        print(
            "No active wallpaper preview."
        )
        return False

    previous_state = preview[
        "previousState"
    ]

    previous_appearance = preview[
        "previousAppearance"
    ]

    previous_wallpaper = previous_state.get(
        "currentWallpaper"
    )

    try:
        # Restore the previous wallpaper.
        if previous_wallpaper:
            previous_wallpaper = Path(
                previous_wallpaper
            ).expanduser()

            if previous_wallpaper.is_file():
                run_awww(previous_wallpaper)

            else:
                raise FileNotFoundError(
                    f"Previous wallpaper no longer exists: {previous_wallpaper}"
                )

        # Restore the exact previous appearance configuration first, so a
        # wallpaper-less initial state clears to the correct theme background.
        appearance.write_config(
            previous_appearance
        )

        if not previous_wallpaper:
            _clear_wallpaper_to_theme_background()

        # Restore the previous wallpaper state.
        save_state(previous_state)
        if not clear_preview():
            raise OSError("Could not clear the wallpaper preview rollback record")

        print(
            "Wallpaper preview cancelled."
        )

        return True

    except Exception as error:
        print(
            f"Rollback error: {error}",
            file=sys.stderr,
        )

        return False


# --------------------------------------------------
# CLI
# --------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Yujruu OS Wallpaper Engine"
    )

    commands = parser.add_subparsers(
        dest="command",
        required=True,
    )

    commands.add_parser("list")
    commands.add_parser("status")
    commands.add_parser("cache")
    commands.add_parser("preview-status")

    apply_parser = commands.add_parser(
        "apply"
    )
    apply_parser.add_argument("path")

    preview_parser = commands.add_parser(
        "preview"
    )
    preview_parser.add_argument("path")

    commands.add_parser("commit")
    commands.add_parser("cancel")

    palette_parser = commands.add_parser(
        "palette"
    )
    palette_parser.add_argument("path")

    args = parser.parse_args()

    if args.command == "list":
        for index, image in enumerate(
            find_wallpapers(),
            1,
        ):
            print(
                f"{index}. {image}"
            )

    elif args.command == "status":
        print(
            json.dumps(
                load_state(),
                indent=4,
            )
        )

    elif args.command == "cache":
        generate_cache()

    elif args.command == "preview":
        sys.exit(
            0 if preview_wallpaper(args.path) else 1
        )

    elif args.command == "commit":
        sys.exit(
            0 if commit_preview() else 1
        )

    elif args.command == "cancel":
        sys.exit(
            0 if cancel_preview() else 1
        )

    elif args.command == "preview-status":
        preview = load_preview()

        print(
            json.dumps(
                preview or {"active": False},
                indent=4,
            )
        )

    elif args.command == "apply":
        # Clear the preview only after successful application.
        applied = apply_wallpaper(args.path)

        if applied and not clear_preview():
            applied = False

        sys.exit(
            0 if applied else 1
        )

    elif args.command == "palette":
        image = Path(
            args.path
        ).expanduser().resolve()

        if not image.is_file():
            print(
                "Error: Image does not exist.",
                file=sys.stderr,
            )
            sys.exit(1)

        palette = update_chromatic_palette(
            image
        )

        if palette:
            print(
                json.dumps(
                    palette,
                    indent=4,
                )
            )

            sys.exit(0)

        sys.exit(1)


if __name__ == "__main__":
    try:
        main()

    except KeyboardInterrupt:
        print(
            "\nOperation cancelled.",
            file=sys.stderr,
        )
        sys.exit(130)

    except Exception as error:
        print(
            f"Error: {error}",
            file=sys.stderr,
        )
        sys.exit(1)
