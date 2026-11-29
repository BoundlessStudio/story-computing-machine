import tempfile
import unittest
from pathlib import Path

from evidence_inventory import all_evidence, check_inventory, evidence_digest


class InventoryTests(unittest.TestCase):
    def test_verify_accepts_legacy_case_order_and_detects_changed_content(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            files = [root / "archive.json", root / "REPORT.md"]
            for path in files:
                path.write_text(path.name, encoding="utf-8")
            manifest = root / "EVIDENCE.sha256"
            manifest.write_text(
                "".join(f"{evidence_digest(p)}  {p.name}\n" for p in files),
                encoding="utf-8",
            )
            self.assertEqual(check_inventory(manifest, list(reversed(files)), verify=True), 2)
            files[0].write_text("different", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "changed.*archive.json"):
                check_inventory(manifest, all_evidence(root), verify=True)

    def test_new_inventory_uses_posix_names_and_rejects_extra_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            files = [root / "a.md", root / "sub" / "B.json", root / "REPORT.md"]
            files[1].parent.mkdir()
            for path in files:
                path.write_text(path.name, encoding="utf-8")
            manifest = root / "EVIDENCE.sha256"
            self.assertEqual(check_inventory(manifest, files), 3)
            names = [line.split("  ", 1)[1] for line in manifest.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(names, ["REPORT.md", "a.md", "sub/B.json"])
            (root / "other.json").write_text("{}", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "extra.*other.json"):
                check_inventory(manifest, all_evidence(root), verify=True)
