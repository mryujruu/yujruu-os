import os
import tempfile
import unittest
from pathlib import Path

from core import security_audit


class SecurityAuditTests(unittest.TestCase):
    def test_private_owned_directory_is_safe(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "private"
            path.mkdir(mode=0o700)
            os.chmod(path, 0o700)
            result = security_audit.audit((path,))
        self.assertTrue(result["directories"][0]["safe"])
        self.assertEqual(result["issueCount"], 0)

    def test_group_accessible_directory_is_flagged_without_mutation(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "shared"
            path.mkdir(mode=0o755)
            os.chmod(path, 0o755)
            result = security_audit.audit((path,))
            self.assertEqual(path.stat().st_mode & 0o777, 0o755)
        self.assertFalse(result["directories"][0]["safe"])
        self.assertTrue(result["readOnly"])

    def test_missing_directory_is_not_an_error(self):
        with tempfile.TemporaryDirectory() as temporary:
            result = security_audit.audit((Path(temporary) / "missing",))
        self.assertTrue(result["directories"][0]["safe"])


if __name__ == "__main__":
    unittest.main()
