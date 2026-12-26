import unittest
from unittest import mock

from core import dev_toolsets


class DeveloperToolsetTests(unittest.TestCase):
    def test_inventory_reports_detected_tools(self):
        with mock.patch.object(dev_toolsets.shutil, "which", side_effect=lambda name: "/usr/bin/" + name if name in {"python3", "git"} else None):
            result = dev_toolsets.inventory()
        python = next(item for item in result if item["id"] == "python")
        self.assertTrue(next(tool for tool in python["tools"] if tool["name"] == "python3")["available"])

    def test_unknown_toolset_is_rejected(self):
        with self.assertRaises(ValueError):
            dev_toolsets.get_toolset("unknown")


if __name__ == "__main__":
    unittest.main()
