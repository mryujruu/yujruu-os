import tempfile
import unittest
from pathlib import Path

from PIL import Image

from core.wallpaper.chromatic import extract_palette


class ChromaticPaletteTests(unittest.TestCase):
    def test_extracts_complete_hex_palette_from_image(self):
        with tempfile.TemporaryDirectory() as directory:
            image_path = Path(directory) / "sample.png"
            image = Image.new("RGB", (64, 64))
            pixels = image.load()
            colors = (
                (30, 35, 45),
                (180, 70, 120),
                (70, 150, 180),
                (225, 220, 205),
            )
            for y in range(64):
                for x in range(64):
                    pixels[x, y] = colors[(x // 16 + y // 16) % len(colors)]
            image.save(image_path)

            palette = extract_palette(image_path)

        for key in ("accent", "secondary", "background", "surface", "text", "muted"):
            with self.subTest(key=key):
                value = palette[key]
                self.assertRegex(value, r"^#[0-9a-f]{6}$")

        self.assertGreaterEqual(len(palette["colors"]), 1)
        self.assertLessEqual(len(palette["colors"]), 8)
        self.assertEqual(palette["sourceWallpaper"], str(image_path.resolve()))

    def test_missing_image_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory) / "missing.png"
            with self.assertRaises(FileNotFoundError):
                extract_palette(missing)


if __name__ == "__main__":
    unittest.main()
