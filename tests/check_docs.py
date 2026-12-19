"""Run the repository's docs check from a different working directory."""

from pathlib import Path
import subprocess
import shutil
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

    def test_uri_links_are_not_local_files_but_missing_relative_links_still_fail(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "tools").mkdir()
            shutil.copyfile(CHECK, root / "tools" / "check_docs.py")
            shutil.copytree(CHECK.parents[1] / "docs" / "diagrams",
                            root / "docs" / "diagrams", ignore=shutil.ignore_patterns("*.md"))
            readme = root / "README.md"
            readme.write_text("[Maintainer](mailto:maintainer@example.invalid)\n", encoding="utf-8")
            command = [sys.executable, str(root / "tools" / "check_docs.py")]
            good = subprocess.run(command, capture_output=True, text=True, timeout=45)
            self.assertEqual(good.returncode, 0, good.stderr)
            readme.write_text("[Guide](docs/absent.md#install)\n", encoding="utf-8")
            bad = subprocess.run(command, capture_output=True, text=True, timeout=45)
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn("broken local link", bad.stderr)


if __name__ == "__main__":
    unittest.main()
