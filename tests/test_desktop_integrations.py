import unittest
from unittest import mock

from core.integrations import desktop


class DesktopIntegrationTests(unittest.TestCase):
    def test_capabilities_are_reported_without_assuming_services_exist(self):
        with mock.patch.object(desktop.shutil, "which", side_effect=lambda name: "/usr/bin/" + name if name == "nmcli" else None):
            self.assertEqual(desktop.capabilities(), {
                "networkManager": True,
                "pipeWire": False,
                "bluez": False,
                "hyprland": False,
                "powerProfiles": False,
                "brightness": False,
            })

    def test_network_snapshot_parses_devices_and_wifi_state(self):
        with (
            mock.patch.object(desktop.shutil, "which", return_value="/usr/bin/nmcli"),
            mock.patch.object(desktop, "_run", side_effect=[
                "enabled",
                "wlan0:wifi:connected:Home Wi-Fi\neth0:ethernet:unavailable:",
            ]),
        ):
            result = desktop.network_snapshot()
        self.assertTrue(result["wifiEnabled"])
        self.assertEqual(result["devices"][0]["device"], "wlan0")
        self.assertEqual(result["devices"][0]["connection"], "Home Wi-Fi")

    def test_audio_snapshot_parses_volume_and_mute(self):
        with (
            mock.patch.object(desktop.shutil, "which", return_value="/usr/bin/wpctl"),
            mock.patch.object(desktop, "_run", side_effect=["Volume: 0.72", "Volume: 0.35 [MUTED]"]),
        ):
            result = desktop.audio_snapshot()
        self.assertEqual(result["output"]["volume"], 0.72)
        self.assertFalse(result["output"]["muted"])
        self.assertTrue(result["input"]["muted"])


    def test_audio_devices_parse_pipewire_sinks_sources_and_defaults(self):
        output = """Audio
 ├─ Sinks:
 │  * 51. Built-in Audio Analog Stereo [vol: 0.80]
 │    52. USB Headset [vol: 0.55]
 ├─ Sources:
 │  * 61. Built-in Microphone [vol: 1.00]
 │    62. USB Headset Mono [vol: 1.00]
"""
        with (
            mock.patch.object(desktop.shutil, "which", return_value="/usr/bin/wpctl"),
            mock.patch.object(desktop, "_run", return_value=output),
        ):
            result = desktop.audio_devices()
        self.assertTrue(result["available"])
        self.assertEqual(result["sinks"][0], {
            "id": 51, "name": "Built-in Audio Analog Stereo [vol: 0.80]", "default": True
        })
        self.assertFalse(result["sinks"][1]["default"])
        self.assertEqual(result["sources"][0]["id"], 61)
        self.assertTrue(result["sources"][0]["default"])

    def test_audio_device_selection_uses_listed_id_and_verifies_default(self):
        before = """Audio
 ├─ Sinks:
 │  * 51. Built-in Audio Analog Stereo
 │    52. USB Headset
 ├─ Sources:
 │  * 61. Built-in Microphone
"""
        after = """Audio
 ├─ Sinks:
 │    51. Built-in Audio Analog Stereo
 │  * 52. USB Headset
 ├─ Sources:
 │  * 61. Built-in Microphone
"""
        with (
            mock.patch.object(desktop.shutil, "which", return_value="/usr/bin/wpctl"),
            mock.patch.object(desktop, "_run", side_effect=[before, "", after]) as run,
        ):
            result = desktop.set_audio_device("output", 52)
        self.assertTrue(result["available"])
        self.assertTrue(next(item for item in result["sinks"] if item["id"] == 52)["default"])
        self.assertEqual(run.call_args_list[1].args[0], ["wpctl", "set-default", "52"])

    def test_audio_device_selection_rejects_unlisted_ids(self):
        output = """Audio
 ├─ Sinks:
 │  * 51. Built-in Audio Analog Stereo
 ├─ Sources:
 │  * 61. Built-in Microphone
"""
        with (
            mock.patch.object(desktop.shutil, "which", return_value="/usr/bin/wpctl"),
            mock.patch.object(desktop, "_run", return_value=output) as run,
        ):
            with self.assertRaises(ValueError):
                desktop.set_audio_device("output", 999)
            run.assert_called_once_with(["wpctl", "status", "-n"])

    def test_bluetooth_snapshot_parses_power_and_devices(self):
        details = "Controller AA:BB:CC:DD:EE:FF\n\tPowered: yes\n\tDiscovering: no"
        with (
            mock.patch.object(desktop.shutil, "which", return_value="/usr/bin/bluetoothctl"),
            mock.patch.object(desktop, "_run", side_effect=[details, "Device 11:22:33:44:55:66 Headphones"]),
        ):
            result = desktop.bluetooth_snapshot()
        self.assertTrue(result["powered"])
        self.assertEqual(result["devices"][0]["name"], "Headphones")

    def test_power_profile_snapshot_reports_missing_utility(self):
        with mock.patch.object(desktop.shutil, "which", return_value=None):
            result = desktop.power_profile_snapshot()
        self.assertFalse(result["available"])
        self.assertIn("powerprofilesctl", result["reason"])

    def test_power_profile_snapshot_reads_supported_profile(self):
        with (
            mock.patch.object(desktop.shutil, "which", return_value="/usr/bin/powerprofilesctl"),
            mock.patch.object(desktop, "_run", return_value="performance"),
        ):
            result = desktop.power_profile_snapshot()
        self.assertTrue(result["available"])
        self.assertEqual(result["current"], "performance")

    def test_power_profile_set_validates_before_running_command(self):
        with mock.patch.object(desktop, "_run") as run:
            with self.assertRaises(ValueError):
                desktop.set_power_profile("unknown")
            run.assert_not_called()

    def test_power_profile_set_verifies_applied_profile(self):
        with (
            mock.patch.object(desktop, "_run", side_effect=["", "balanced"]) as run,
            mock.patch.object(desktop.shutil, "which", return_value="/usr/bin/powerprofilesctl"),
        ):
            result = desktop.set_power_profile("balanced")
        self.assertEqual(result["current"], "balanced")
        self.assertEqual(run.call_args_list[0].args[0], ["powerprofilesctl", "set", "balanced"])

    def test_brightness_snapshot_parses_percent(self):
        with (
            mock.patch.object(desktop.shutil, "which", return_value="/usr/bin/brightnessctl"),
            mock.patch.object(desktop, "_run", return_value="backlight,amdgpu_bl0,220,255,86%"),
        ):
            result = desktop.brightness_snapshot()
        self.assertTrue(result["available"])
        self.assertEqual(result["percent"], 86)
        self.assertEqual(result["device"], "amdgpu_bl0")

    def test_brightness_snapshot_reports_missing_backend(self):
        with mock.patch.object(desktop.shutil, "which", return_value=None):
            result = desktop.brightness_snapshot()
        self.assertFalse(result["available"])
        self.assertIn("brightnessctl", result["reason"])

    def test_invalid_brightness_is_rejected_before_command(self):
        with mock.patch.object(desktop, "_run") as run:
            with self.assertRaises(ValueError):
                desktop.set_brightness(101)
            run.assert_not_called()

    def test_brightness_set_uses_bounded_percentage_and_verifies(self):
        with (
            mock.patch.object(desktop.shutil, "which", return_value="/usr/bin/brightnessctl"),
            mock.patch.object(desktop, "_run", side_effect=["", "backlight,amdgpu_bl0,128,255,50%"]) as run,
        ):
            result = desktop.set_brightness(50)
        self.assertEqual(result["percent"], 50)
        self.assertEqual(run.call_args_list[0].args[0], ["brightnessctl", "set", "50%"])

    def test_hyprland_snapshot_requires_json_arrays(self):
        with (
            mock.patch.object(desktop.shutil, "which", return_value="/usr/bin/hyprctl"),
            mock.patch.object(desktop, "_run", side_effect=["[]", "[]", "[]"]),
        ):
            result = desktop.hyprland_snapshot()
        self.assertTrue(result["available"])
        self.assertEqual(result["monitors"], [])

    def test_get_layout_reads_the_runtime_layout(self):
        with mock.patch.object(desktop, "_run", return_value='{"str":"dwindle"}'):
            self.assertEqual(desktop.get_layout(), "dwindle")

    def test_set_layout_is_allowlisted_and_returns_previous_value(self):
        with mock.patch.object(desktop, "_run", side_effect=['{"str":"dwindle"}', ""] ) as run:
            result = desktop.set_layout("master")
        self.assertEqual(result, {"previous": "dwindle", "current": "master"})
        self.assertEqual(run.call_args.args[0], ["hyprctl", "keyword", "general:layout", "master"])

    def test_invalid_layout_is_rejected_before_command(self):
        with mock.patch.object(desktop, "_run") as run:
            with self.assertRaises(ValueError):
                desktop.set_layout("arbitrary-command")
            run.assert_not_called()

    def test_invalid_audio_volume_is_rejected_before_command(self):
        with mock.patch.object(desktop, "_run") as run:
            with self.assertRaises(ValueError):
                desktop.set_audio_volume("output", 2.0)
            run.assert_not_called()

    def test_invalid_wifi_state_is_rejected_before_command(self):
        with mock.patch.object(desktop, "_run") as run:
            with self.assertRaises(ValueError):
                desktop.set_wifi_enabled("yes")
            run.assert_not_called()

    def test_cli_dispatches_audio_device_inventory_and_selection(self):
        cases = [
            (["desktop.py", "audio-devices"], "audio_devices", ()),
            (["desktop.py", "audio-device-set", "output", "52"], "set_audio_device", ("output", 52)),
            (["desktop.py", "brightness-set", "45"], "set_brightness", (45,)),
        ]
        for argv, function_name, expected_args in cases:
            with self.subTest(command=argv[1]):
                with (
                    mock.patch("sys.argv", argv),
                    mock.patch.object(desktop, function_name, return_value={"available": True}) as operation,
                    mock.patch("builtins.print"),
                ):
                    self.assertEqual(desktop.main(), 0)
                operation.assert_called_once_with(*expected_args)

    def test_command_timeout_is_reported(self):
        with (
            mock.patch.object(desktop.shutil, "which", return_value="/usr/bin/nmcli"),
            mock.patch.object(desktop.subprocess, "run", side_effect=desktop.subprocess.TimeoutExpired("nmcli", 5)),
        ):
            with self.assertRaises(desktop.IntegrationError):
                desktop._run(["nmcli", "radio", "wifi"])


if __name__ == "__main__":
    unittest.main()
