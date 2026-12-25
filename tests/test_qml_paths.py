import unittest
from pathlib import Path


class QmlPathPortabilityTests(unittest.TestCase):
    def test_qml_script_paths_have_a_relative_resolver(self):
        for name in ("apps/home/main.qml", "apps/settings/Settings.qml", "shell/Dock.qml"):
            source = Path(name).read_text(encoding="utf-8")
            with self.subTest(path=name):
                self.assertIn("function projectFile(relativePath)", source)
                self.assertIn("Qt.resolvedUrl(relativePath)", source)

        wallpaper = Path("apps/wallpaper/WallpaperCenter.qml").read_text(encoding="utf-8")
        self.assertIn('Qt.resolvedUrl("../../core/wallpaper/wallpaper.py")', wallpaper)


    def test_notification_center_has_no_duplicate_root_properties(self):
        source = Path("shell/components/NotificationCenter.qml").read_text(encoding="utf-8")
        declarations = [
            line.strip()
            for line in source.splitlines()
            if line.strip().startswith("property ") and "targetScreen" in line
        ]
        self.assertEqual(len(declarations), 1, "NotificationCenter must declare targetScreen exactly once")

    def test_qml_does_not_contain_developer_specific_checkout_or_temp_paths(self):
        qml_files = list(Path("apps").rglob("*.qml")) + list(Path("shell").rglob("*.qml"))
        self.assertTrue(qml_files, "Expected application and shell QML files to be present")

        forbidden = (
            "/home/yujruu/Projects/yujruu-os",
            "/home/yujruu/.config/yujruu-os",
            "/tmp/yujruu-dock-previews",
        )
        for path in qml_files:
            source = path.read_text(encoding="utf-8")
            for value in forbidden:
                with self.subTest(path=str(path), forbidden=value):
                    self.assertNotIn(value, source)


if __name__ == "__main__":
    unittest.main()
