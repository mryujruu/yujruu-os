import unittest
from unittest import mock

from core import hardware


class HardwareTests(unittest.TestCase):
    def test_cpu_info_parses_selected_fields(self):
        payload = '{"lscpu":[{"field":"Model name:","data":"Example CPU"},{"field":"CPU(s):","data":"8"},{"field":"Serial:","data":"secret"}]}'
        with (
            mock.patch.object(hardware.shutil, "which", return_value="/usr/bin/lscpu"),
            mock.patch.object(hardware, "_run", return_value=(0, payload, "")),
        ):
            result = hardware.cpu_info()
        self.assertEqual(result["details"]["Model name"], "Example CPU")
        self.assertNotIn("Serial", result["details"])

    def test_storage_info_parses_json_without_serials(self):
        payload = '{"blockdevices":[{"name":"nvme0n1","size":1000,"type":"disk","model":"Drive","serial":"secret"}]}'
        with (
            mock.patch.object(hardware.shutil, "which", return_value="/usr/bin/lsblk"),
            mock.patch.object(hardware, "_run", return_value=(0, payload, "")),
        ):
            result = hardware.storage_info()
        self.assertEqual(result["devices"][0]["name"], "nvme0n1")
        self.assertNotIn("serial", result["devices"][0])

    def test_graphics_filters_display_controllers(self):
        with (
            mock.patch.object(hardware.shutil, "which", return_value="/usr/bin/lspci"),
            mock.patch.object(hardware, "_run", return_value=(0, '00:02.0 VGA compatible controller: Intel\n00:14.0 USB controller', "")),
        ):
            result = hardware.graphics_info()
        self.assertEqual(len(result["controllers"]), 1)

    def test_missing_lscpu_is_explicit(self):
        with mock.patch.object(hardware.shutil, "which", return_value=None):
            self.assertFalse(hardware.cpu_info()["available"])

    def test_memory_uses_shared_system_monitor(self):
        with mock.patch.object(hardware, "read_memory", return_value={"totalMB": 1024}) as reader:
            self.assertEqual(hardware.memory_info(), {"totalMB": 1024})
        reader.assert_called_once()


if __name__ == "__main__":
    unittest.main()
