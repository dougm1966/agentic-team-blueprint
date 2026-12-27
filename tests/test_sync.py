import importlib.util
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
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

    def test_documented_check_and_preview_exit_codes_on_drift(self):
        path = self.root / "templates/claude/agents/team-manager.md"
        path.write_bytes(b"drift")
        guide = (ROOT / "docs/SYNCHRONIZATION.md").read_text(encoding="utf-8")
        for flag, code in (("--check", 1), ("--preview", 0), ("", 1)):
            with self.subTest(flag=flag):
                command = [sys.executable, "-B", str(ROOT / "scripts/sync-team.py"), "--root", str(self.root)]
                result = subprocess.run(command + ([flag] if flag else []), capture_output=True)
                self.assertEqual(result.returncode, code, result.stderr)
                self.assertIn(b"team-manager.md", result.stdout + result.stderr)
                self.assertEqual(path.read_bytes(), b"drift")
                if flag:
                    self.assertRegex(guide, rf"scripts/sync-team.py {flag}`.*exits {code} on drift")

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

    def test_every_role_requires_living_documentation_and_governance(self):
        for role in MOD.ROLES:
            with self.subTest(role=role):
                header = self.files[f"templates/claude/agents/team-{role}.md"].split(b"\n---\n")[0]
                self.assertIn(b"skills:\n  - team-governance\n  - living-documentation", header)
                agent = tomllib.loads(self.files[f"templates/codex/agents/team-{role}.toml"].decode())
                self.assertEqual(agent["developer_instructions"].splitlines()[0],
                                 "Required skills: team-governance, living-documentation")

    def test_claude_skill_pointers(self):
        pointer = self.files["templates/claude/skills/engineering-quality/SKILL.md"]
        self.assertIn(b".agents/skills/engineering-quality/SKILL.md", pointer)
        self.assertTrue(pointer.startswith(b"---"))
        for skill in ("team-governance", "living-documentation"):
            self.assertEqual(self.files[f"templates/claude/skills/{skill}/SKILL.md"],
                             (self.root / "canonical/skills" / skill / "SKILL.md").read_bytes())

if __name__ == "__main__":
    unittest.main()
