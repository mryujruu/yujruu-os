import json, tempfile, threading, unittest
from pathlib import Path
from core.integrations import desktop_layouts

class DesktopLayoutTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.path = Path(self.temp.name) / "desktop-layouts.json"
    def tearDown(self): self.temp.cleanup()
    def test_snapshot_exposes_versioned_builtin_presets(self):
        result = desktop_layouts.snapshot(self.path)
        self.assertEqual(result["version"], 1); self.assertEqual(result["active"], "default")
        self.assertEqual({item["name"] for item in result["layouts"]}, {"default", "minimal", "productivity", "gaming"})
    def test_apply_persists_active_layout_and_widget_visibility(self):
        result = desktop_layouts.apply_layout("minimal", self.path)
        self.assertEqual(result["previous"], "default"); self.assertEqual(result["widgets"], {"clock": True, "workspace": False, "media": False})
        self.assertEqual(desktop_layouts.snapshot(self.path)["active"], "minimal")
    def test_custom_layout_save_apply_and_delete(self):
        desktop_layouts.apply_layout("productivity", self.path); desktop_layouts.save_custom("study", "Study", self.path)
        desktop_layouts.apply_layout("gaming", self.path); desktop_layouts.apply_layout("study", self.path)
        self.assertEqual(desktop_layouts.snapshot(self.path)["active"], "study")
        desktop_layouts.delete_custom("study", self.path); self.assertEqual(desktop_layouts.snapshot(self.path)["active"], "default")
    def test_custom_name_cannot_override_builtin(self):
        with self.assertRaises(ValueError): desktop_layouts.save_custom("gaming", "Overwrite", self.path)
    def test_invalid_custom_name_is_rejected(self):
        with self.assertRaises(ValueError): desktop_layouts.save_custom("../unsafe", "Unsafe", self.path)
    def test_widget_visibility_updates_are_persisted(self):
        result = desktop_layouts.set_widget("media", False, self.path)
        self.assertFalse(result["widgets"]["media"]); self.assertFalse(desktop_layouts.snapshot(self.path)["widgets"]["media"])
    def test_malformed_schema_is_rejected_without_overwriting_file(self):
        self.path.write_text(json.dumps({"version": 99}), encoding="utf-8")
        with self.assertRaises(desktop_layouts.LayoutError): desktop_layouts.snapshot(self.path)
        self.assertEqual(json.loads(self.path.read_text())["version"], 99)
    def test_malformed_active_value_falls_back_to_default(self):
        self.path.write_text(json.dumps({"version": 1, "active": [], "widgets": {"clock": True, "workspace": True, "media": True}}), encoding="utf-8")
        self.assertEqual(desktop_layouts.snapshot(self.path)["active"], "default")

    def test_state_lock_serializes_mutations(self):
        acquired = threading.Event()
        started = threading.Event()
        def worker():
            started.set()
            with desktop_layouts._state_lock(self.path):
                acquired.set()
        with desktop_layouts._state_lock(self.path):
            thread = threading.Thread(target=worker)
            thread.start()
            self.assertTrue(started.wait(1))
            self.assertFalse(acquired.wait(0.05))
        self.assertTrue(acquired.wait(1))
        thread.join(timeout=1)

    def test_widget_schema_rejects_non_boolean_values(self):
        self.path.write_text(json.dumps({"version": 1, "widgets": {"clock": "yes"}}), encoding="utf-8")
        with self.assertRaises(desktop_layouts.LayoutError): desktop_layouts.snapshot(self.path)
    def test_reduced_motion_preference_is_persisted(self):
        self.assertTrue(desktop_layouts.set_reduced_motion(True, self.path)["reducedMotion"])
        self.assertTrue(desktop_layouts.snapshot(self.path)["reducedMotion"])
    def test_reduced_motion_rejects_non_boolean_values(self):
        with self.assertRaises(ValueError): desktop_layouts.set_reduced_motion("yes", self.path)
if __name__ == "__main__": unittest.main()
