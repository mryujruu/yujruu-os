
#!/usr/bin/env python3

import colorsys
import json
import sys

from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageOps


def to_hex(rgb):
    return "#{:02x}{:02x}{:02x}".format(*rgb)


def luminance(rgb):
    r, g, b = [channel / 255 for channel in rgb]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def color_distance(first, second):
    return sum(
        (a - b) ** 2
        for a, b in zip(first, second)
    ) ** 0.5


def extract_palette(image_path):
    image_path = Path(image_path).expanduser().resolve()

    if not image_path.is_file():
        raise FileNotFoundError(
            f"Image does not exist: {image_path}"
        )

    with Image.open(image_path) as source:
        source.seek(0)

        image = ImageOps.exif_transpose(source)
        image.thumbnail((180, 180))
        image = image.convert("RGB")

        quantized = image.quantize(
            colors=24,
            method=Image.Quantize.MEDIANCUT,
        )

        palette_data = quantized.getpalette()
        color_counts = quantized.getcolors(
            image.width * image.height
        )

        if not palette_data or not color_counts:
            raise ValueError("Could not extract image colors.")

        candidates = []

        for count, index in color_counts:
            offset = index * 3

            rgb = tuple(
                palette_data[offset:offset + 3]
            )

            hue, saturation, brightness = colorsys.rgb_to_hsv(
                *(channel / 255 for channel in rgb)
            )

            candidates.append({
                "rgb": rgb,
                "count": count,
                "hue": hue,
                "saturation": saturation,
                "brightness": brightness,
            })

    candidates.sort(
        key=lambda item: item["count"],
        reverse=True,
    )

    # Keep visually distinct colors.
    distinct = []

    for candidate in candidates:
        if all(
            color_distance(
                candidate["rgb"],
                existing["rgb"],
            ) >= 35
            for existing in distinct
        ):
            distinct.append(candidate)

        if len(distinct) >= 8:
            break

    if not distinct:
        raise ValueError("No usable colors found.")

    # Accent: prefer saturated colors with balanced brightness.
    accent_candidate = max(
        candidates,
        key=lambda item: (
            item["saturation"] * 0.55
            + (1 - abs(item["brightness"] - 0.58)) * 0.30
            + (item["count"] / (image.width * image.height)) * 0.15
        ),
    )

    # Secondary: a distinct saturated color.
    secondary_candidates = [
        item for item in distinct
        if color_distance(
            item["rgb"],
            accent_candidate["rgb"],
        ) >= 55
    ]

    secondary_candidate = max(
        secondary_candidates or distinct,
        key=lambda item: (
            item["saturation"] * 0.65
            + (item["count"] / (image.width * image.height)) * 0.35
        ),
    )

    # Use a dark, low-saturation color as the background.
    background_candidate = min(
        candidates,
        key=lambda item: (
            item["brightness"]
            + item["saturation"] * 0.25
        ),
    )

    background = background_candidate["rgb"]

    # Create a subtle surface color from the background.
    surface = tuple(
        min(255, int(channel * 0.72 + 255 * 0.28))
        for channel in background
    )

    text_color = (
        (245, 245, 245)
        if luminance(background) < 0.45
        else (28, 28, 28)
    )

    muted_candidates = [
        item for item in candidates
        if item["saturation"] < 0.30
    ]

    muted = (
        muted_candidates[0]["rgb"]
        if muted_candidates
        else surface
    )

    colors = [
        to_hex(item["rgb"])
        for item in distinct
    ]

    return {
        "accent": to_hex(accent_candidate["rgb"]),
        "secondary": to_hex(secondary_candidate["rgb"]),
        "background": to_hex(background),
        "surface": to_hex(surface),
        "text": to_hex(text_color),
        "muted": to_hex(muted),
        "colors": colors,
        "sourceWallpaper": str(image_path),
        "generatedAt": datetime.now(
            timezone.utc
        ).isoformat(),
    }


def main():
    if len(sys.argv) != 2:
        print("Usage: chromatic.py <image-path>")
        return 1

    try:
        palette = extract_palette(sys.argv[1])
        print(json.dumps(palette, indent=4))
        return 0

    except Exception as error:
        print(f"Chromatic Engine error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
