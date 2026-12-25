import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SHELL_DIR = ROOT / "shell"


class ShellIntegrityTests(unittest.TestCase):
    def test_reusable_dock_component_exists_with_case_sensitive_name(self):
        self.assertTrue((SHELL_DIR / "Dock.qml").is_file())

    def test_legacy_dock_entry_resolves_to_reusable_component(self):
        wrapper = (SHELL_DIR / "dock.qml").read_text(encoding="utf-8")
        self.assertIn('import "."', wrapper)
        self.assertIn("Dock {", wrapper)
        self.assertTrue((SHELL_DIR / "Dock.qml").is_file())

    def test_all_dock_instances_share_one_window_service(self):
        shell_main = (SHELL_DIR / "main.qml").read_text(encoding="utf-8")
        dock = (SHELL_DIR / "Dock.qml").read_text(encoding="utf-8")
        service = (SHELL_DIR / "services" / "WindowService.qml").read_text(encoding="utf-8")

        self.assertIn("Services.WindowService", shell_main)
        self.assertIn("windowService: windowService", shell_main)
        self.assertIn("onSettingsRequested: root.openSettings()", shell_main)
        self.assertIn("root.windowService.windows", dock)
        self.assertNotIn("id: windowScanner", dock)
        self.assertIn('command: ["python3", root.scannerPath]', service)

    def test_shell_documentation_describes_the_integrated_entry_point(self):
        readme = (SHELL_DIR / "README.md").read_text(encoding="utf-8")
        self.assertIn("unified Quickshell entry point", readme)
        self.assertNotIn("minimal shell preview entry point", readme)


if __name__ == "__main__":
    unittest.main()
