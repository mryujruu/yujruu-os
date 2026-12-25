import stat
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from core import paths


class UserDirectoryPermissionTests(unittest.TestCase):
    def test_new_project_directories_are_private_without_chmodding_existing_ones(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            existing = root / "existing-config"
            existing.mkdir()
            existing.chmod(0o755)

            targets = {
                "CONFIG_DIR": existing,
                "DATA_DIR": root / "new-data",
                "CACHE_DIR": root / "new-cache",
                "STATE_DIR": root / "new-state",
            }
            with (
                mock.patch.object(paths, "CONFIG_DIR", targets["CONFIG_DIR"]),
                mock.patch.object(paths, "DATA_DIR", targets["DATA_DIR"]),
                mock.patch.object(paths, "CACHE_DIR", targets["CACHE_DIR"]),
                mock.patch.object(paths, "STATE_DIR", targets["STATE_DIR"]),
            ):
                paths.ensure_user_directories()

            self.assertEqual(stat.S_IMODE(existing.stat().st_mode), 0o755)
            for key in ("DATA_DIR", "CACHE_DIR", "STATE_DIR"):
                self.assertEqual(stat.S_IMODE(targets[key].stat().st_mode), 0o700)


if __name__ == "__main__":
    unittest.main()
