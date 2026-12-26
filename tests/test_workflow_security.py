import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class WorkflowSecurityTests(unittest.TestCase):
    def test_untrusted_pull_requests_do_not_run_privileged_package_builds(self):
        workflow = (ROOT / ".github/workflows/archiso-build.yml").read_text(encoding="utf-8")
        package_job = workflow.split("  package-validation:", 1)[1].split("  build-iso:", 1)[0]
        self.assertNotIn("--privileged", package_job)
        self.assertIn("persist-credentials: false", workflow)

    def test_privileged_iso_build_is_restricted_to_main_dispatch(self):
        workflow = (ROOT / ".github/workflows/archiso-build.yml").read_text(encoding="utf-8")
        build_job = workflow.split("  build-iso:", 1)[1]
        self.assertIn("github.ref == 'refs/heads/main'", build_job)
        self.assertIn("persist-credentials: false", build_job)

    def test_qml_lint_pipeline_propagates_qmllint_failures(self):
        workflow = (ROOT / ".github/workflows/python-quality.yml").read_text(encoding="utf-8")
        qml_job = workflow.split("      - name: Parse all QML files", 1)[1]
        self.assertIn("set -euo pipefail", qml_job)


if __name__ == "__main__":
    unittest.main()
