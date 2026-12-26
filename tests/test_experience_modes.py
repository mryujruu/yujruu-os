import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from core.system import experience_modes as modes


class ExperienceModeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.state_file = Path(self.temp.name) / "experience-mode.json"
        self.patch = mock.patch.object(modes, "STATE_FILE", self.state_file)
        self.patch.start()
        self.addCleanup(self.patch.stop)
        self.profile = {"current": "balanced"}

    def snapshot(self):
        return {"available": True, "current": self.profile["current"], "profiles": ["balanced", "performance", "power-saver"]}

    def set_profile(self, value):
        self.profile["current"] = value
        return self.snapshot()

    def test_daily_is_default_without_state_file(self):
        self.assertEqual(modes.get_mode()["mode"], "daily")
        self.assertFalse(self.state_file.exists())

    def test_gaming_mode_applies_and_records_previous_profile(self):
        with (
            mock.patch.object(modes.desktop, "power_profile_snapshot", side_effect=self.snapshot),
            mock.patch.object(modes.desktop, "set_power_profile", side_effect=self.set_profile),
        ):
            result = modes.set_mode("hybrid-gaming")
        self.assertEqual(result["mode"], "hybrid-gaming")
        self.assertEqual(self.profile["current"], "performance")
        self.assertEqual(result["ownedSettings"]["powerProfile"], {"previous": "balanced", "applied": "performance"})
        self.assertEqual(self.state_file.stat().st_mode & 0o777, 0o600)

    def test_daily_restores_only_value_owned_by_gaming_mode(self):
        with (
            mock.patch.object(modes.desktop, "power_profile_snapshot", side_effect=self.snapshot),
            mock.patch.object(modes.desktop, "set_power_profile", side_effect=self.set_profile),
        ):
            modes.set_mode("hybrid-gaming")
            result = modes.set_mode("daily")
        self.assertEqual(result["mode"], "daily")
        self.assertEqual(self.profile["current"], "balanced")

    def test_external_power_profile_change_is_not_overwritten(self):
        with (
            mock.patch.object(modes.desktop, "power_profile_snapshot", side_effect=self.snapshot),
            mock.patch.object(modes.desktop, "set_power_profile", side_effect=self.set_profile) as setter,
        ):
            modes.set_mode("hybrid-gaming")
            self.profile["current"] = "power-saver"
            result = modes.set_mode("daily")
        self.assertEqual(self.profile["current"], "power-saver")
        self.assertEqual(setter.call_count, 1)
        self.assertTrue(result["warnings"])

    def test_existing_performance_profile_is_not_claimed_or_restored(self):
        self.profile["current"] = "performance"
        with (
            mock.patch.object(modes.desktop, "power_profile_snapshot", side_effect=self.snapshot),
            mock.patch.object(modes.desktop, "set_power_profile", side_effect=self.set_profile) as setter,
        ):
            modes.set_mode("hybrid-gaming")
            result = modes.set_mode("daily")
        setter.assert_not_called()
        self.assertEqual(self.profile["current"], "performance")
        self.assertEqual(result["mode"], "daily")

    def test_unavailable_power_profile_is_reported_without_failing_mode(self):
        with mock.patch.object(modes.desktop, "power_profile_snapshot", return_value={"available": False, "reason": "not installed"}):
            result = modes.set_mode("hybrid-gaming")
        self.assertEqual(result["mode"], "hybrid-gaming")
        self.assertIn("not installed", result["warnings"][0])

    def test_invalid_mode_is_rejected(self):
        with self.assertRaises(ValueError):
            modes.set_mode("development")

    def test_malformed_state_is_not_silently_overwritten(self):
        self.state_file.write_text("{bad", encoding="utf-8")
        with self.assertRaises(modes.ExperienceModeError):
            modes.get_mode()

    def test_failed_power_change_leaves_daily_state(self):
        with (
            mock.patch.object(modes.desktop, "power_profile_snapshot", side_effect=self.snapshot),
            mock.patch.object(modes.desktop, "set_power_profile", side_effect=RuntimeError("denied")),
            self.assertRaises(modes.ExperienceModeError),
        ):
            modes.set_mode("hybrid-gaming")
        self.assertEqual(modes.get_mode()["mode"], "daily")

    def test_state_write_failure_rolls_back_power_profile(self):
        with (
            mock.patch.object(modes.desktop, "power_profile_snapshot", side_effect=self.snapshot),
            mock.patch.object(modes.desktop, "set_power_profile", side_effect=self.set_profile) as setter,
            mock.patch.object(modes, "_save_state", side_effect=OSError("disk full")),
            self.assertRaises(OSError),
        ):
            modes.set_mode("hybrid-gaming")
        self.assertEqual(self.profile["current"], "balanced")
        self.assertEqual(setter.call_count, 2)


    def test_full_experience_switch_defaults_enabled_and_persists(self):
        self.assertTrue(modes.get_mode()["fullExperienceEnabled"])
        result = modes.set_full_experience(False)
        self.assertFalse(result["fullExperienceEnabled"])
        self.assertFalse(json.loads(self.state_file.read_text(encoding="utf-8"))["fullExperienceEnabled"])
        self.assertEqual(self.state_file.stat().st_mode & 0o777, 0o600)

    def test_full_experience_switch_requires_boolean(self):
        with self.assertRaises(ValueError):
            modes.set_full_experience("off")

    def test_gaming_mode_preserves_full_experience_switch(self):
        modes.set_full_experience(False)
        with (
            mock.patch.object(modes.desktop, "power_profile_snapshot", side_effect=self.snapshot),
            mock.patch.object(modes.desktop, "set_power_profile", side_effect=self.set_profile),
        ):
            result = modes.set_mode("hybrid-gaming")
        self.assertFalse(result["fullExperienceEnabled"])

    def test_boolean_schema_version_is_rejected(self):
        self.state_file.write_text(json.dumps({
            "schemaVersion": True, "mode": "daily", "fullExperienceEnabled": True,
            "ownedSettings": {}, "warnings": [],
        }), encoding="utf-8")
        with self.assertRaises(modes.ExperienceModeError):
            modes.get_mode()

    def test_invalid_full_experience_state_is_rejected(self):
        self.state_file.write_text(json.dumps({
            "schemaVersion": 1, "mode": "daily", "fullExperienceEnabled": "yes",
            "ownedSettings": {}, "warnings": [],
        }), encoding="utf-8")
        with self.assertRaises(modes.ExperienceModeError):
            modes.get_mode()

if __name__ == "__main__":
    unittest.main()
