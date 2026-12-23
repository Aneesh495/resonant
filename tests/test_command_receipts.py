import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from verify_evidence import Rejection, verify_command_records, verify_inventory, RATES, BLOCKS
from evidence import inventory, write


class CommandReceipts(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.path = Path(self.dir.name) / "COMMANDS.jsonl"
        self.report = {"device_requested": False, "gallery_requested": False,
                       "workbench_requested": False, "command_failures": []}
        names = {"compiler", "verifier", "event_tape", "render", "tests", "swap",
                 "allocation", "compiler_version", "cmake_version", "spectral"}
        names |= {f"block-{r}-{b}" for r in RATES for b in BLOCKS}
        names |= {f"scalar-{r}" for r in RATES}
        self.rows = [{"name": n, "required": True, "exit": 0} for n in sorted(names)]
        self.rows.append({"name": "doctor", "required": False, "exit": 1})

    def check(self):
        self.path.write_text("".join(json.dumps(r) + "\n" for r in self.rows))
        verify_command_records(self.path, self.report)

    def test_nested_manifest_is_included_in_collector_inventory(self):
        root = Path(self.dir.name)
        nested = root / "gallery"
        nested.mkdir()
        (nested / "MANIFEST.json").write_text("{}")
        (root / "MANIFEST.json").write_text("{}")
        receipts = inventory(root)
        self.assertEqual(set(receipts), {"gallery/MANIFEST.json"})
        write(root / "MANIFEST.json", receipts)
        self.assertEqual(verify_inventory(root), {"gallery/MANIFEST.json"})

    def test_valid_optional_failure_is_not_a_gate(self):
        self.check()

    def test_required_failure_cannot_be_hidden_by_false_required_flag(self):
        next(r for r in self.rows if r["name"] == "tests").update(required=False, exit=1)
        with self.assertRaises(Rejection):
            self.check()

    def test_missing_parity_command_is_rejected(self):
        self.rows = [r for r in self.rows if r["name"] != "block-44100-32"]
        with self.assertRaises(Rejection):
            self.check()

    def test_duplicate_command_receipt_is_rejected(self):
        self.rows.append(dict(self.rows[0]))
        with self.assertRaises(Rejection):
            self.check()

    def test_claimed_gallery_requires_successful_gallery_command(self):
        self.report["gallery_requested"] = True
        with self.assertRaises(Rejection):
            self.check()

if __name__ == "__main__":
    unittest.main()
