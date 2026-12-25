import unittest
from pathlib import Path


class QmlPathPortabilityTests(unittest.TestCase):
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
