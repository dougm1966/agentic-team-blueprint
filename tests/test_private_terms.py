"""Fail if a term from the owner's private list appears in a tracked file.

The list is a local file that Git ignores, one term per line. It is never committed,
so the terms themselves stay out of the repository. Without the file the test skips.
It therefore runs only on a computer that has the list. A passing run anywhere else,
including on GitHub, says nothing about private names. File names are checked too.
"""
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TERMS = ROOT / "docs" / "private" / "private-terms.txt"


class PrivateTerms(unittest.TestCase):
    def test_no_private_term_in_tracked_files(self):
        if not TERMS.is_file():
            self.skipTest(f"no private term list at {TERMS.relative_to(ROOT)}")
        terms = [line.strip() for line in TERMS.read_text(encoding="utf-8").splitlines()
                 if line.strip() and not line.startswith("#")]
        pattern = re.compile(r"(?<![A-Za-z0-9])(" + "|".join(
            re.escape(term).replace(r"\ ", r"[\s._-]*") for term in terms) + r")(?:e?s)?(?![A-Za-z0-9])", re.I)
        tracked = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True)
        found = []
        for name in tracked.stdout.decode("utf-8").split("\0"):
            path = ROOT / name
            if not name:
                continue
            if pattern.search(name):
                found.append(name)
            if not path.is_file():
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            for number, line in enumerate(text.splitlines(), 1):
                if pattern.search(line):
                    found.append(f"{name}:{number}")
        self.assertEqual(found, [], "private terms found; replace them with generic wording")


if __name__ == "__main__":
    unittest.main()
