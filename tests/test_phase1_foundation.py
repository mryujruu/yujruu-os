import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Phase1FoundationTests(unittest.TestCase):
    def test_unified_shell_owns_shared_services_and_desktop_surfaces(self):
        source = (ROOT / "shell" / "main.qml").read_text(encoding="utf-8")
        self.assertIn("ShellRoot {", source)
        for declaration in (
            "Services.ThemeService",
            "Services.NotificationService",
            "Services.WindowService",
            "LauncherModule.Launcher",
            "ShellModule.Dock",
            "WallpaperModule.WallpaperCenter",
            "SettingsModule.Settings",
        ):
            with self.subTest(declaration=declaration):
                self.assertIn(declaration, source)

    def test_launcher_has_stable_ipc_and_keyboard_navigation(self):
        source = (ROOT / "apps" / "launcher" / "Launcher.qml").read_text(encoding="utf-8")
        self.assertIn('target: "yujruuLauncher"', source)
        self.assertIn("function openLauncher()", source)
        self.assertIn("function closeLauncher()", source)
        self.assertIn("function toggleLauncher()", source)
        for shortcut in ('sequence: "Escape"', 'sequence: "Down"', 'sequence: "Up"', 'sequence: "Return"'):
            with self.subTest(shortcut=shortcut):
                self.assertIn(shortcut, source)
        self.assertIn("root.visibleApps", source)
        self.assertIn("root.launchApp(root.selectedApp.id)", source)

    def test_dock_instances_reuse_the_shell_window_service(self):
        shell = (ROOT / "shell" / "main.qml").read_text(encoding="utf-8")
        dock = (ROOT / "shell" / "Dock.qml").read_text(encoding="utf-8")
        service = (ROOT / "shell" / "services" / "WindowService.qml").read_text(encoding="utf-8")
        self.assertIn("model: Quickshell.screens", shell)
        self.assertIn("windowService: windowService", shell)
        self.assertIn("root.windowService.windows", dock)
        self.assertNotIn("id: windowScanner", dock)
        self.assertIn('command: ["python3", root.scannerPath]', service)

    def test_appearance_writer_validates_and_uses_private_atomic_replace(self):
        source = (ROOT / "core" / "appearance.py").read_text(encoding="utf-8")
        for required in (
            "validate(settings)",
            "tempfile.mkstemp(",
            "os.fchmod(stream.fileno(), 0o600)",
            "os.fsync(stream.fileno())",
            "os.replace(temporary_path, APPEARANCE_CONFIG)",
        ):
            with self.subTest(required=required):
                self.assertIn(required, source)

    def test_shell_and_launcher_use_repository_relative_paths(self):
        qml_paths = (
            ROOT / "shell" / "Dock.qml",
            ROOT / "apps" / "launcher" / "Launcher.qml",
            ROOT / "apps" / "settings" / "Settings.qml",
        )
        forbidden = "/home/yujruu/Projects/yujruu-os"
        for path in qml_paths:
            with self.subTest(path=str(path)):
                self.assertNotIn(forbidden, path.read_text(encoding="utf-8"))

    def test_core_user_service_allows_only_its_managed_state_directory_to_write(self):
        service = (ROOT / "systemd" / "user" / "yujruu-core.service").read_text(encoding="utf-8")
        self.assertIn("ProtectHome=read-only", service)
        self.assertIn("StateDirectory=yujruu-os", service)
        self.assertIn("ReadWritePaths=%S/yujruu-os", service)


if __name__ == "__main__":
    unittest.main()
