"""Isolated fixtures; no writes to project documents."""
import importlib.util
from pathlib import Path
import subprocess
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

    def test_tracked_documents_reject_user_paths_without_printing_them(self):
        subprocess.run(["git", "init", "-q", "--template="], cwd=self.root, check=True)
        names = ["docs/team-work/evidence/run.txt", "README.md", "docs/check.log", "notes.rst"]
        for name in names:
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            self.write(name, "<repo>/tests/test_jobs.py https://example.org/users/profile\n")
        subprocess.run(["git", "add", "-f", "--", *names], cwd=self.root, check=True)
        example = "private-name/source"
        self.write("untracked.md", "/home/" + example)
        self.assertEqual(MODULE.check(self.root), [])
        for name, prefix in zip(names, ["C:\\Users\\", "d:/users/", "/Users/", "/home/"]):
            self.write(name, "log\n" + prefix + example)
        errors = MODULE.check(self.root)
        for name in names:
            self.assertTrue(any(name + ":2" in error and "<repo>" in error for error in errors), errors)
        self.assertNotIn("private-name", str(errors))

    def test_lines(self):
        self.write("docs/PROJECT-STATUS.md", "line\n" * 101)
        self.assertTrue(any("101 lines" in x for x in MODULE.check(self.root)))
    def test_exact_limit(self):
        self.write("docs/PROJECT-STATUS.md", "line\n" * 100)
        self.assertEqual(MODULE.check(self.root), [])
    def test_bytes(self):
        self.write("AGENTS.md", "é" * 6001)
        self.assertTrue(any("12002 bytes" in x for x in MODULE.check(self.root)))
    def test_completed_task(self):
        self.write("docs/EXECUTION-CHECKLIST.md", "- [X] Completed\n")
        self.assertTrue(any("completed checkbox" in x for x in MODULE.check(self.root)))
    def test_status_history(self):
        self.write("docs/PROJECT-STATUS.md", "# Project status\n## Completed tasks\n")
        self.assertTrue(any("possible task history" in x for x in MODULE.check(self.root)))
    def test_invalid_encoding(self):
        (self.root / "AGENTS.md").write_bytes(b"\xff")
        self.assertTrue(any("cannot read" in x for x in MODULE.check(self.root)))

    def test_warning(self):
        self.write("docs/PROJECT-STATUS.md", "line\n" * 80)
        errors, warnings = MODULE.inspect(self.root)
        self.assertEqual(errors, [])
        self.assertTrue(any("80/100 lines" in x for x in warnings))
    def test_override(self):
        self.write("memory-limits.json", '{"warning_percent":80,"limits":{"docs/PROJECT-STATUS.md":[20,1000]}}')
        self.write("docs/PROJECT-STATUS.md", "line\n" * 21)
        self.assertTrue(any("21 lines" in x for x in MODULE.check(self.root)))
    def test_invalid_override(self):
        self.write("memory-limits.json", '{"warning_percent":100,"limits":{}}')
        self.assertTrue(MODULE.check(self.root))
    def test_empty(self):
        self.write("AGENTS.md", "")
        self.assertTrue(MODULE.check(self.root))

if __name__ == "__main__":
    unittest.main()
