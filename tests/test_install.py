from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from tools.install import extract, verify_digest


class InstallerSecurityTests(unittest.TestCase):
    def test_rejects_traversal_and_duplicate_paths(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = root / "prisma-evaluate.zip"
            manifest = root / "SHA256SUMS"
            for entries in (
                ["prisma-evaluate/../leak"],
                ["prisma-evaluate/assets/COm1"],
                ["prisma-evaluate/assets/one.json", "prisma-evaluate/assets/ONE.json"],
            ):
                with self.subTest(entries=entries):
                    with ZipFile(package, "w") as archive:
                        for entry in entries:
                            archive.writestr(entry, "test")
                    digest = sha256(package.read_bytes()).hexdigest()
                    manifest.write_text(f"{digest}  {package.name}\n", encoding="ascii")
                    with self.assertRaisesRegex(ValueError, "ruta|archivo"):
                        extract(package, manifest, root)
                    self.assertFalse((root / "leak").exists())

    def test_checksum_mismatch_is_rejected_before_extraction(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = root / "prisma-evaluate.zip"
            package.write_text("no ZIP", encoding="ascii")
            manifest = root / "SHA256SUMS"
            manifest.write_text(f"{'0' * 64}  {package.name}\n", encoding="ascii")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                verify_digest(package, manifest)
