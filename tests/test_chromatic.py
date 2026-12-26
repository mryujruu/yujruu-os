import tempfile
from unittest import mock
import unittest
from pathlib import Path

from PIL import Image

from core.wallpaper import chromatic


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

            palette = chromatic.extract_palette(image_path)

        for key in ("accent", "secondary", "background", "surface", "text", "muted"):
            with self.subTest(key=key):
                value = palette[key]
                self.assertRegex(value, r"^#[0-9a-f]{6}$")

        self.assertGreaterEqual(len(palette["colors"]), 1)
        self.assertLessEqual(len(palette["colors"]), 8)
        self.assertEqual(palette["sourceWallpaper"], str(image_path.resolve()))

    def test_fully_transparent_pixels_do_not_affect_palette(self):
        with tempfile.TemporaryDirectory() as directory:
            image_path = Path(directory) / "transparent.png"
            image = Image.new("RGBA", (40, 40), (255, 0, 0, 0))
            for y in range(20, 40):
                for x in range(40):
                    image.putpixel((x, y), (30, 100, 220, 255))
            image.save(image_path)
            palette = chromatic.extract_palette(image_path)
        for color in palette["colors"]:
            red, green, blue = (int(color[index:index + 2], 16) for index in (1, 3, 5))
            self.assertFalse(red > 200 and green < 80 and blue < 80)

    def test_oversized_image_is_rejected_before_transposition(self):
        with tempfile.TemporaryDirectory() as directory:
            image_path = Path(directory) / "large.png"
            image_path.write_bytes(b"placeholder")
            fake_image = mock.MagicMock()
            fake_image.size = (chromatic.MAX_IMAGE_PIXELS + 1, 1)
            fake_image.__enter__.return_value = fake_image
            with mock.patch.object(chromatic.Image, "open", return_value=fake_image), self.assertRaisesRegex(ValueError, "safety limit"):
                chromatic.extract_palette(image_path)

    def test_pillow_decompression_bomb_is_reported_as_size_error(self):
        with tempfile.TemporaryDirectory() as directory:
            image_path = Path(directory) / "bomb.png"
            image_path.write_bytes(b"placeholder")
            error = chromatic.Image.DecompressionBombError("too large")
            with mock.patch.object(chromatic.Image, "open", side_effect=error), self.assertRaisesRegex(ValueError, "safety limit"):
                chromatic.extract_palette(image_path)

    def test_luminance_uses_srgb_linearization(self):
        self.assertAlmostEqual(chromatic.luminance((119, 119, 119)), 0.1845, places=3)
        best_contrast = max(
            chromatic.contrast_ratio((255, 255, 255), (119, 119, 119)),
            chromatic.contrast_ratio((0, 0, 0), (119, 119, 119)),
        )
        self.assertGreater(best_contrast, 4.5)

    def test_missing_image_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory) / "missing.png"
            with self.assertRaises(FileNotFoundError):
                chromatic.extract_palette(missing)


if __name__ == "__main__":
    unittest.main()
