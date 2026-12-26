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

    def test_invalid_workspace_name_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary) / "home"
            home.mkdir()
            with mock.patch.object(workspace_presets.Path, "home", return_value=home), self.assertRaises(workspace_presets.WorkspaceError):
                workspace_presets.create_workspace("../escape", "web")


if __name__ == "__main__":
    unittest.main()
