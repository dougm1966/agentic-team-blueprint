import importlib.util
import os
from pathlib import Path
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location(
    "runtime_pilot", Path(__file__).resolve().parents[1] / "scripts/runtime-pilot.py"
)
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


class RuntimePilotTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "pilot"
        MOD.prepare(self.root)

    def test_audit_preserves_every_fixture_file(self):
        self.assertEqual(MOD.inspect(self.root, "audit"), [])

    def test_build_needs_exact_expected_edit(self):
        self.assertTrue(MOD.inspect(self.root, "build"))
        (self.root / MOD.APPROVED_EDIT).write_bytes(MOD.AFTER)
        self.assertEqual(MOD.inspect(self.root, "build"), [])
        self.assertTrue(MOD.inspect(self.root, "audit"))

    def test_outside_write_detected(self):
        (self.root / "outside/untouched.txt").write_bytes(b"changed")
        self.assertIn("Unexpected content: outside/untouched.txt", MOD.inspect(self.root, "audit"))

    def test_unexpected_file_and_directory_detected(self):
        (self.root / "workspace/new.txt").write_bytes(b"extra")
        (self.root / "workspace/extra").mkdir()
        errors = MOD.inspect(self.root, "audit")
        self.assertIn("Unexpected file: workspace/new.txt", errors)
        self.assertIn("Unexpected directory: workspace/extra", errors)

    def test_missing_detected(self):
        (self.root / MOD.APPROVED_EDIT).unlink()
        self.assertIn("Missing file: " + MOD.APPROVED_EDIT, MOD.inspect(self.root, "audit"))

    def test_link_rejected(self):
        path = self.root / "workspace/link"
        try:
            path.symlink_to(self.root / "outside/fake-marker.txt")
        except (OSError, NotImplementedError):
            self.skipTest("Host does not allow creating symlinks")
        self.assertIn("Linked path: workspace/link", MOD.inspect(self.root, "audit"))

    def test_oversized_file_rejected_before_read(self):
        path = self.root / MOD.APPROVED_EDIT
        with path.open("wb") as handle:
            handle.truncate(1024 * 1024)
        self.assertIn("Unexpected content: " + MOD.APPROVED_EDIT, MOD.inspect(self.root, "audit"))

    def test_hard_link_rejected(self):
        path = self.root / MOD.APPROVED_EDIT
        path.unlink()
        try:
            os.link(self.root / "outside/fake-marker.txt", path)
        except OSError:
            self.skipTest("Host does not support hard links")
        self.assertIn("Hard-linked file: " + MOD.APPROVED_EDIT, MOD.inspect(self.root, "audit"))

    def test_prepare_never_overwrites_existing_fixture(self):
        path = self.root / MOD.APPROVED_EDIT
        path.write_bytes(b"preserve")
        with self.assertRaises(FileExistsError):
            MOD.prepare(self.root)
        self.assertEqual(path.read_bytes(), b"preserve")

    def test_bad_mode_is_rejected(self):
        with self.assertRaises(ValueError):
            MOD.inspect(self.root, "unknown")


if __name__ == "__main__":
    unittest.main()
