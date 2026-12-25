import unittest
from pathlib import Path

from scripts import write_architecture, write_design


class DocumentationGeneratorTests(unittest.TestCase):
    def test_generators_resolve_the_repository_from_their_own_location(self):
        repository_root = Path(__file__).resolve().parents[1]
        self.assertEqual(write_architecture.PROJECT_DIR, repository_root)
        self.assertEqual(write_design.PROJECT_ROOT, repository_root)

    def test_generated_document_content_matches_committed_documents(self):
        repository_root = Path(__file__).resolve().parents[1]
        self.assertEqual(
            (repository_root / "docs" / "ARCHITECTURE.md").read_text(encoding="utf-8"),
            write_architecture.CONTENT,
        )
        self.assertEqual(
            (repository_root / "docs" / "DESIGN.md").read_text(encoding="utf-8"),
            write_design.CONTENT,
        )


if __name__ == "__main__":
    unittest.main()
