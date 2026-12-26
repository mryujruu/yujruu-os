import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from core import workspace_presets


class WorkspacePresetTests(unittest.TestCase):
    def test_create_workspace_adds_manifest_and_preset_folders(self):
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary) / "home"
            home.mkdir()
            with mock.patch.object(workspace_presets.Path, "home", return_value=home):
                result = workspace_presets.create_workspace("demo-project", "python")
            target = Path(result["path"])
            self.assertTrue((target / "src").is_dir())
            manifest = json.loads((target / ".yujruu-workspace.json").read_text())
            self.assertEqual(manifest["preset"], "python")
            self.assertEqual((target / ".yujruu-workspace.json").stat().st_mode & 0o777, 0o600)

    def test_existing_workspace_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary) / "home"
            home.mkdir()
            target = home / "Projects" / "existing"
            target.mkdir(parents=True)
            marker = target / "keep.txt"
            marker.write_text("keep")
            with mock.patch.object(workspace_presets.Path, "home", return_value=home), self.assertRaises(workspace_presets.WorkspaceError):
                workspace_presets.create_workspace("existing", "web")
            self.assertEqual(marker.read_text(), "keep")

    def test_outside_home_root_is_rejected_before_creation(self):
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary) / "home"
            home.mkdir()
            outside = Path(temporary) / "outside" / "new-root"
            with mock.patch.object(workspace_presets.Path, "home", return_value=home), self.assertRaises(workspace_presets.WorkspaceError):
                workspace_presets.create_workspace("demo", "web", outside)
            self.assertFalse(outside.exists())

    def test_list_presets_returns_detached_nested_data(self):
        listed = workspace_presets.list_presets()
        web = next(item for item in listed if item["id"] == "web")
        web["folders"].append("../escape")
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary) / "home"
            home.mkdir()
            with mock.patch.object(workspace_presets.Path, "home", return_value=home):
                result = workspace_presets.create_workspace("safe-project", "web")
            target = Path(result["path"])
            self.assertFalse((home / "escape").exists())
            self.assertEqual(result["folders"], ["src", "public", "docs"])

    def test_unsafe_mutated_preset_folder_is_rejected(self):
        original = workspace_presets.PRESETS["web"]["folders"]
        workspace_presets.PRESETS["web"]["folders"] = ["../escape"]
        try:
            with tempfile.TemporaryDirectory() as temporary:
                home = Path(temporary) / "home"
                home.mkdir()
                with mock.patch.object(workspace_presets.Path, "home", return_value=home), self.assertRaisesRegex(workspace_presets.WorkspaceError, "unsafe folder"):
                    workspace_presets.create_workspace("unsafe-project", "web")
                self.assertFalse((Path(temporary) / "escape").exists())
        finally:
            workspace_presets.PRESETS["web"]["folders"] = original

    def test_non_string_preset_id_is_rejected(self):
        with self.assertRaises(workspace_presets.WorkspaceError):
            workspace_presets.create_workspace("demo", [])

    def test_invalid_workspace_name_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary) / "home"
            home.mkdir()
            with mock.patch.object(workspace_presets.Path, "home", return_value=home), self.assertRaises(workspace_presets.WorkspaceError):
                workspace_presets.create_workspace("../escape", "web")


if __name__ == "__main__":
    unittest.main()
