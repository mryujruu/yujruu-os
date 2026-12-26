import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class UpdateCenterTests(unittest.TestCase):
    def test_desktop_review_requires_typed_confirmation_and_fixed_helper(self):
        qml = (ROOT / "apps" / "update-center" / "main.qml").read_text(encoding="utf-8")
        desktop = (ROOT / "applications" / "yujruu-update-center.desktop").read_text(encoding="utf-8")
        helper = (ROOT / "packaging" / "helpers" / "yujruu-update-helper").read_text(encoding="utf-8")

        self.assertIn("UPDATE YUJRuu OS", qml)
        self.assertIn('["foot", "-e", "pkexec", "/usr/libexec/yujruu-update-helper"]', qml)
        self.assertIn("root.updatesData.count > 0", qml)
        self.assertIn("root.preflightData.ready", qml)
        self.assertNotIn("--noconfirm", qml)
        self.assertIn("Exec=qs -p /usr/share/yujruu-os/apps/update-center/main.qml", desktop)
        self.assertIn('if [[ "$#" -ne 0 ]]', helper)
        self.assertIn("--confirm-system-update", helper)
        self.assertNotIn('"$@"', helper)


if __name__ == "__main__":
    unittest.main()
