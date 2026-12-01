import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location("installed", Path(__file__).resolve().parents[1] / "scripts/check-installed.py")
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)

class InstalledTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / "AGENTS.md"
        self.path.write_bytes(b"approved")
        self.manifest = self.root / "manifest.json"
        self.record("AGENTS.md")
    def record(self, name):
        self.manifest.write_text(json.dumps({"schema_version":1,"files":{name:hashlib.sha256(b"approved").hexdigest()}}))
    def test_match(self):
        self.assertEqual(MOD.check(self.root,self.manifest),[])
    def test_drift(self):
        self.path.write_bytes(b"changed")
        self.assertEqual(MOD.check(self.root,self.manifest),["Drift: AGENTS.md"])
    def test_missing(self):
        self.path.unlink()
        self.assertEqual(MOD.check(self.root,self.manifest),["Missing: AGENTS.md"])
    def test_traversal(self):
        self.record("../AGENTS.md")
        with self.assertRaises(ValueError):
            MOD.check(self.root,self.manifest)

    def test_windows_unsafe_paths(self):
        for name in ("CON", "NUL.txt", "folder/file. ", "folder/aux.md", "C:foo"):
            with self.subTest(name=name):
                self.record(name)
                with self.assertRaises(ValueError):
                    MOD.check(self.root,self.manifest)

if __name__ == "__main__":
    unittest.main()
