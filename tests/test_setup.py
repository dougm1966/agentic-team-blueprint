"""Setup and checks must work from the Blueprint folder with no launcher installed."""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SETUP = ROOT / "scripts" / "setup.py"
LAUNCHER_STEP = re.compile(r"agentic-team/launcher|outside launcher", re.I)
CONDITION = re.compile(r"LAUNCHER: ON|launcher is optional|optional launcher|launcher on\b|If AGENTIC_TEAM_HOME", re.I)


class Setup(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(dir=os.environ.get("ATB_TEST_USER_TEMP"))
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name).resolve()
        self.project = self.base / "project"
        self.project.mkdir()
        subprocess.run(["git", "init", "-q", str(self.project)], check=True)
        # No launcher exists anywhere this run can reach.
        self.env = {**os.environ, "AGENTIC_TEAM_HOME": str(self.base / "no-launcher")}

    def run_setup(self, *args, code=0):
        result = subprocess.run([sys.executable, "-I", "-S", "-B", str(SETUP), *args], cwd=self.project,
                                env=self.env, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def test_project_is_set_up_and_checked_without_a_launcher(self):
        output = self.run_setup("init", "--root", str(self.project))
        self.assertNotIn("agentic-team/launcher", output.replace("\\", "/"))
        guide = (self.project / "docs/team-work/README.md").read_text(encoding="utf-8")
        self.assertIn("\nLAUNCHER: OFF\n", guide)
        self.assertTrue((self.project / ".claude/agents/team-auditor.md").is_file())
        self.assertIn("PASS", self.run_setup("check-memory"))
        self.assertIn("PASS", self.run_setup("check-installed", "--root", ".", "--manifest", "team-manifest.json"))
        self.assertFalse((self.base / "no-launcher").exists())

    def test_setup_never_starts_a_job(self):
        for action in ("start", "finish", "confirm-owner", ""):
            self.assertIn("STOP", self.run_setup(*([action] if action else []), code=1))

    def test_existing_files_survive_a_second_setup(self):
        own = self.project / ".claude/skills/mine/SKILL.md"
        own.parent.mkdir(parents=True)
        own.write_text("---\nname: mine\ndescription: the project's own skill\n---\nKeep me.\n", encoding="utf-8")
        agents = self.project / "AGENTS.md"
        agents.write_text("# My rules\n", encoding="utf-8")
        output = self.run_setup("init", "--root", str(self.project))
        self.assertIn("Existing, skipped: AGENTS.md", output)
        self.assertEqual(agents.read_text(encoding="utf-8"), "# My rules\n")
        self.assertIn("Keep me.", own.read_text(encoding="utf-8"))
        before = {p: p.read_bytes() for p in self.project.rglob("*") if p.is_file() and ".git" not in p.parts}
        self.assertIn("Existing, skipped", self.run_setup("init", "--root", str(self.project)))
        after = {p: p.read_bytes() for p in self.project.rglob("*") if p.is_file() and ".git" not in p.parts}
        self.assertEqual(before, after)


class Instructions(unittest.TestCase):
    def test_every_launcher_step_in_the_team_instructions_is_conditional(self):
        """The files a project receives must not require the launcher."""
        roles = json.loads((ROOT / "canonical/roles.json").read_text(encoding="utf-8"))["roles"]
        lines = [(f"roles.json {name}", line) for name, role in roles.items() for line in role["instructions"]]
        for path in ["AGENTS.md", "CLAUDE.md", "docs/team-work/README.md", "docs/GOAL-PROMPT.md",
                     *sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "canonical/skills").glob("*/SKILL.md"))]:
            lines += [(path, line) for line in (ROOT / path).read_text(encoding="utf-8").splitlines()]
        unconditional = [where for where, line in lines if LAUNCHER_STEP.search(line) and not CONDITION.search(line)]
        self.assertEqual(unconditional, [])

    def test_the_front_page_does_not_install_the_launcher(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertNotIn("--install-launcher", readme)
        self.assertIn("LAUNCHER: OFF", (ROOT / "docs/team-work/README.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
