"""Isolated fixtures; no writes to project documents."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location(
    "check_memory", Path(__file__).resolve().parents[1] / "scripts/check-memory.py"
)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)

class MemoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for name in MODULE.LIMITS:
            p = self.root / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("# Current state\n", encoding="utf-8")
    def write(self, name, text):
        (self.root / name).write_text(text, encoding="utf-8")
    def test_valid_and_read_only(self):
        before = {n: (self.root / n).read_bytes() for n in MODULE.LIMITS}
        self.assertEqual(MODULE.check(self.root), [])
        self.assertEqual(before, {n: (self.root / n).read_bytes() for n in MODULE.LIMITS})
    def test_missing(self):
        (self.root / "AGENTS.md").unlink()
        self.assertTrue(any("AGENTS.md" in x for x in MODULE.check(self.root)))
    def test_lines(self):
        self.write("docs/PROJECT-STATUS.md", "line\n" * 101)
        self.assertTrue(any("101 lines" in x for x in MODULE.check(self.root)))
    def test_exact_limit(self):
        self.write("docs/PROJECT-STATUS.md", "line\n" * 100)
        self.assertEqual(MODULE.check(self.root), [])
    def test_bytes(self):
        self.write("AGENTS.md", "é" * 3001)
        self.assertTrue(any("6002 bytes" in x for x in MODULE.check(self.root)))
    def test_completed_task(self):
        self.write("docs/EXECUTION-CHECKLIST.md", "- [X] Completed\n")
        self.assertTrue(any("completed checkbox" in x for x in MODULE.check(self.root)))
    def test_status_history(self):
        self.write("docs/PROJECT-STATUS.md", "# Project status\n## Completed tasks\n")
        self.assertTrue(any("possible task history" in x for x in MODULE.check(self.root)))
    def test_invalid_encoding(self):
        (self.root / "AGENTS.md").write_bytes(b"\xff")
        self.assertTrue(any("cannot read" in x for x in MODULE.check(self.root)))

if __name__ == "__main__":
    unittest.main()
