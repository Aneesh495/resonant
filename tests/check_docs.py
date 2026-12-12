"""Run the repository's docs check from a different working directory."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CHECK = Path(__file__).resolve().parents[1] / "tools" / "check_docs.py"


class DocsEntryPointTest(unittest.TestCase):
    def test_documentation_and_diagrams_are_resolved_from_the_checkout(self):
        with tempfile.TemporaryDirectory() as cwd:
            Path(cwd, "README.md").write_text("decoy\u2014file\n", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(CHECK)], cwd=cwd, capture_output=True, text=True
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("12 rendered diagrams checked", result.stdout)


if __name__ == "__main__":
    unittest.main()
