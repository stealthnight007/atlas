import importlib.util
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path


MODULE = Path(__file__).resolve().parents[1] / "scripts" / "check_publication.py"
SPEC = importlib.util.spec_from_file_location("check_publication", MODULE)
scanner = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(scanner)


class PublicationScannerTest(unittest.TestCase):
    def scan(self, name: str, content: str, deny_terms=()):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
            return scanner.findings(root, [path], deny_terms=deny_terms)

    def test_safe_architecture_text_and_image_digest(self):
        self.assertEqual(self.scan("README.md", "Private network; image@sha256:" + "a" * 64), [])

    def test_blocks_private_address_and_zone(self):
        self.assertTrue(self.scan("README.md", "server 10.23.45.67 service.home.arpa"))

    def test_blocks_private_policy_term_without_embedding_real_identifier(self):
        self.assertTrue(
            self.scan(
                "README.md",
                "InternalNetworkFixture is private",
                deny_terms=("InternalNetworkFixture",),
            )
        )

    def test_private_policy_is_required_for_full_scan(self):
        with patch.dict(scanner.os.environ, {}, clear=True):
            with self.assertRaises(ValueError):
                scanner.private_terms()

    def test_blocks_private_key_and_credential_identifier(self):
        self.assertTrue(self.scan("notes.md", "-----BEGIN PRIVATE KEY-----"))
        self.assertTrue(self.scan("notes.md", "ATLAS-SYNTHETIC-FIXTURE-TOKEN-v999"))

    def test_blocks_sensitive_file_type(self):
        self.assertTrue(self.scan("archive.p12", "encrypted"))


if __name__ == "__main__":
    unittest.main()
