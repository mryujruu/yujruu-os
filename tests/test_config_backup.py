import tempfile
import unittest
from pathlib import Path
from unittest import mock

from core.system import config_backup


class LegacyConfigBackupAllowlistTests(unittest.TestCase):
    def test_yujruu_config_root_is_allowlisted(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            target = home / ".config" / "yujruu-os"
            target.mkdir(parents=True)
            (target / "settings.json").write_text("{}", encoding="utf-8")
            with mock.patch.object(config_backup, "HOME", home.resolve()):
                self.assertIn(".config/yujruu-os", config_backup.ALLOWED_ROOTS)
                self.assertTrue(config_backup._allowed(target))

    def test_unrelated_config_root_is_not_allowlisted(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            target = home / ".config" / "other-app"
            target.mkdir(parents=True)
            with mock.patch.object(config_backup, "HOME", home.resolve()):
                self.assertFalse(config_backup._allowed(target))


if __name__ == "__main__":
    unittest.main()
