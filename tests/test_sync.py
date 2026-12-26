import importlib.util
from pathlib import Path
import shutil
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("sync_team", ROOT / "scripts/sync-team.py")
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)

class SyncTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        shutil.copytree(ROOT / "canonical", self.root / "canonical")
        self.files = MOD.expected(self.root)
        for rel, data in self.files.items():
            p = self.root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)

    def test_clean(self):
        self.assertEqual(MOD.check(self.root, self.files), [])

    def test_drift(self):
        p = self.root / "templates/claude/agents/team-manager.md"
        p.write_text("drift", encoding="utf-8")
        self.assertTrue(MOD.check(self.root, self.files))

    def test_missing(self):
        (self.root / "templates/codex/skills/team-governance/SKILL.md").unlink()
        self.assertTrue(MOD.check(self.root, self.files))

    def test_extra(self):
        (self.root / "templates/codex/agents/extra.toml").write_text("extra", encoding="utf-8")
        self.assertTrue(MOD.check(self.root, self.files))

    def test_repository(self):
        self.assertEqual(MOD.check(ROOT, MOD.expected(ROOT)), [])

    def test_windows_line_endings(self):
        p = self.root / "templates/claude/agents/team-manager.md"
        p.write_bytes(p.read_bytes().replace(b"\n", b"\r\n"))
        self.assertEqual(MOD.check(self.root, self.files), [])

    def test_missing_canonical_skill(self):
        (self.root / "canonical/skills/engineering-quality/SKILL.md").unlink()
        with self.assertRaises(ValueError):
            MOD.expected(self.root)

    def test_read_only_claude_roles(self):
        for role in ("architect", "security-reviewer"):
            self.assertIn(b"tools: Read, Grep, Glob, Skill\n", self.files[f"templates/claude/agents/team-{role}.md"])

    def test_verifier_can_run_tests(self):
        self.assertIn(b"tools: Read, Grep, Glob, Bash, Skill\n", self.files["templates/claude/agents/team-verifier.md"])

    def test_security_policy_reaches_both_apps(self):
        for tool, suffix in (("claude", ".md"), ("codex", ".toml")):
            for role in ("manager", "builder", "verifier", "security-reviewer"):
                body = self.files[f"templates/{tool}/agents/team-{role}{suffix}"]
                self.assertIn(b"Security builder", body)
                self.assertIn(b"not cross-model", body)
            for role in MOD.ROLES:
                self.assertIn(b"never reword or resend it", self.files[f"templates/{tool}/agents/team-{role}{suffix}"])
            self.assertIn(b"Security builder", self.files[f"templates/{tool}/skills/team-governance/SKILL.md"])

    def test_claude_skill_pointers(self):
        pointer = self.files["templates/claude/skills/living-documentation/SKILL.md"]
        self.assertIn(b".agents/skills/living-documentation/SKILL.md", pointer)
        self.assertTrue(pointer.startswith(b"---"))
        self.assertNotIn(b".agents/skills/", self.files["templates/claude/skills/team-governance/SKILL.md"])

if __name__ == "__main__":
    unittest.main()
