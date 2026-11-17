
#!/usr/bin/env python3

import argparse
import colorsys
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[2]

WALLPAPER_DIR = ROOT / "wallpapers"
STATE_FILE = ROOT / "core" / "wallpaper" / "state.json"
APPEARANCE_FILE = ROOT / "core" / "appearance.json"

CACHE_DIR = Path.home() / ".cache" / "yujruu-os" / "wallpapers"
MANIFEST_FILE = CACHE_DIR / "manifest.json"

SUPPORTED = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif"}
THUMB_SIZE = (640, 420)


def load_json(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return default.copy()


def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(
        json.dumps(data, indent=4),
        encoding="utf-8"
    )
    temp.replace(path)


def load_state():
    return load_json(STATE_FILE, {
        "currentWallpaper": None,
        "source": "local",
        "mode": "static"
    })


def save_state(state):
    save_json(STATE_FILE, state)


def extract_accent_color(image_path):
    """Extract a suitable accent color from a wallpaper."""

    with Image.open(image_path) as source:
        source.seek(0)

        image = ImageOps.exif_transpose(source)
        image.thumbnail((120, 120))
        image = image.convert("RGB")

        quantized = image.quantize(
            colors=16,
            method=Image.Quantize.MEDIANCUT
        )

        palette = quantized.getpalette()
        color_counts = quantized.getcolors(120 * 120)

        if not palette or not color_counts:
            raise ValueError("Could not extract image colors.")

        candidates = []

        for count, color_index in color_counts:
            offset = color_index * 3

            r, g, b = palette[offset:offset + 3]

            red = r / 255
            green = g / 255
            blue = b / 255

            hue, saturation, brightness = colorsys.rgb_to_hsv(
                red, green, blue
            )

            # Avoid colors that are too dark, too bright,
            # or almost completely gray.
            if saturation < 0.22:
                continue

            if brightness < 0.22 or brightness > 0.92:
                continue

            frequency = count / (120 * 120)

            brightness_score = 1 - abs(brightness - 0.58)

            score = (
                saturation * 0.55
                + frequency * 0.25
                + brightness_score * 0.20
            )

            candidates.append((score, r, g, b))

        if candidates:
            _, r, g, b = max(candidates, key=lambda item: item[0])
        else:
            # Fallback: use the most common color.
            count, color_index = max(color_counts)
            offset = color_index * 3
            r, g, b = palette[offset:offset + 3]

        return f"#{r:02x}{g:02x}{b:02x}"


def update_accent_color(image_path):
    try:
        color = extract_accent_color(image_path)

        appearance = load_json(APPEARANCE_FILE, {
            "accentColor": "#91a9ff",
            "isLight": False,
            "transparency": 0.95,
            "blurAmount": 20
        })

        appearance["accentColor"] = color

        save_json(APPEARANCE_FILE, appearance)

        print(f"Accent color updated: {color}")
        return color

    except Exception as error:
        print(f"Color extraction warning: {error}", file=sys.stderr)
        return None


def find_wallpapers():
    folders = [
        WALLPAPER_DIR,
        Path.home() / "Pictures" / "Wallpapers",
        Path.home() / "Pictures",
        Path.home() / "Downloads"
    ]

    found = {}

    for folder in folders:
        if not folder.exists():
            continue

        try:
            for file in folder.iterdir():
                if file.is_file() and file.suffix.lower() in SUPPORTED:
                    found[str(file.resolve())] = file.resolve()
        except OSError:
            continue

    return sorted(found.values(), key=lambda item: item.name.lower())


def cache_key(image_path):
    stat = image_path.stat()
    raw = f"{image_path}:{stat.st_mtime_ns}:{stat.st_size}"
    return hashlib.sha256(raw.encode()).hexdigest()


def create_thumbnail(image_path):
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    key = cache_key(image_path)
    output = CACHE_DIR / f"{key}.jpg"

    if output.exists():
        return output

    try:
        with Image.open(image_path) as source:
            source.seek(0)

            image = ImageOps.exif_transpose(source)
            image = image.convert("RGB")

            image = ImageOps.fit(
                image,
                THUMB_SIZE,
                method=Image.Resampling.LANCZOS
            )

            image.save(
                output,
                "JPEG",
                quality=85,
                optimize=True
            )

        return output

    except Exception as error:
        print(
            f"Thumbnail error: {image_path}: {error}",
            file=sys.stderr
        )
        return None


def generate_cache():
    wallpapers = find_wallpapers()
    manifest = []

    for index, image in enumerate(wallpapers, 1):
        thumbnail = create_thumbnail(image)

        manifest.append({
            "index": index,
            "path": str(image),
            "thumbnail": str(thumbnail) if thumbnail else str(image),
            "name": image.name
        })

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    save_json(MANIFEST_FILE, manifest)

    print(json.dumps(manifest, indent=4))


def apply_wallpaper(path):
    image = Path(path).expanduser().resolve()

    if not image.is_file() or image.suffix.lower() not in SUPPORTED:
        print("Error: Invalid wallpaper.")
        return False

    try:
        subprocess.run([
            "awww", "img",
            "--transition-type", "fade",
            "--transition-duration", "2",
            str(image)
        ], check=True)

    except (FileNotFoundError, subprocess.CalledProcessError):
        print("Error: awww failed. Check if its daemon is running.")
        return False

    state = load_state()

    state["currentWallpaper"] = str(image)
    state["source"] = "local"
    state["mode"] = (
        "live" if image.suffix.lower() == ".gif" else "static"
    )

    save_state(state)

    print(f"Wallpaper applied: {image.name}")

    update_accent_color(image)

    return True


def main():
    parser = argparse.ArgumentParser(
        description="Yujruu OS Wallpaper Core"
    )

    commands = parser.add_subparsers(
        dest="command",
        required=True
    )

    commands.add_parser("list")
    commands.add_parser("status")
    commands.add_parser("cache")

    apply_parser = commands.add_parser("apply")
    apply_parser.add_argument("path")

    palette_parser = commands.add_parser("palette")
    palette_parser.add_argument("path")

    args = parser.parse_args()

    if args.command == "list":
        for index, image in enumerate(find_wallpapers(), 1):
            print(f"{index}. {image}")

    elif args.command == "status":
        print(json.dumps(load_state(), indent=4))

    elif args.command == "cache":
        generate_cache()

    elif args.command == "apply":
        sys.exit(0 if apply_wallpaper(args.path) else 1)

    elif args.command == "palette":
        image = Path(args.path).expanduser().resolve()

        if not image.is_file():
            print("Error: Image does not exist.")
            sys.exit(1)

        color = update_accent_color(image)
        sys.exit(0 if color else 1)


if __name__ == "__main__":
    main()
