"""Archive manifests are rooted at the assigned directory, even when stored below it."""

from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from tools import verify


class ArchiveVerifierTests(TestCase):
    def setUp(self):
        workspace = TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name).resolve()
        (self.root / "review").mkdir()
        self.manifest = self.root / "review" / "packet.sha256"
        self.digest = sha256(b"approved").hexdigest()
        self.enterContext(patch.object(verify, "ROOT", self.root))

    def test_nested_manifest_checks_the_assigned_root(self):
        self.manifest.write_text(f"{self.digest}  design.md\n")
        target = self.root / "design.md"
        target.write_bytes(b"approved")
        (self.manifest.parent / "design.md").write_bytes(b"different")
        verify.verify_files(".", "review/packet.sha256")
        target.write_bytes(b"changed")
        with self.assertRaisesRegex(SystemExit, "Digest mismatch"):
            verify.verify_files(".", "review/packet.sha256")

    def test_subdirectory_manifest_stays_in_its_own_root(self):
        (self.root / "design.md").write_bytes(b"approved")
        self.manifest.write_text(f"{self.digest}  ../design.md\n")
        with self.assertRaises(SystemExit):
            verify.verify_files("review", "packet.sha256")
