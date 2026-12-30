"""Setup and checks must work from the Blueprint folder with no launcher installed."""
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SETUP = ROOT / "scripts" / "setup.py"
LAUNCHER_STEP = re.compile(r"agentic-team/launcher|outside launcher", re.I)
CONDITION = re.compile(r"LAUNCHER: ON|launcher is optional|optional launcher|launcher on\b|If AGENTIC_TEAM_HOME", re.I)

BLOCKING = re.compile(r"unset (blocks|stops)|blocks? (work |its )?(dispatch|jobs)|(dispatch|jobs?) (stays?|remains?|is|are) "
                      r"(blocked|on hold)|dispatch on hold|no dispatch while|keep routing .?unset|"
                      r"(every|all|each) (delegated )?jobs? (must|goes?) ", re.I)
WHEN_ON = re.compile(r"LAUNCHER: ON|\bON: |launcher (is )?on\b|launcher jobs|its jobs", re.I)


def unconditional(line: str) -> bool:
    """True for a line that stops work or demands the launcher without saying 'when the launcher is on'."""
    return any(BLOCKING.search(sentence) and not WHEN_ON.search(sentence)
               for sentence in re.split(r"(?<=[.!?])\s+", line))


class Project(unittest.TestCase):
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


class Setup(Project):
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
    def shipped(self):
        """Every tracked instruction, guide, template and script. Task records and the changelog are history."""
        names = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split("\n")
        keep = [n for n in names if n.endswith((".md", ".json", ".toml", ".py"))
                and not re.match(r"docs/team-work/ATB-|CHANGELOG\.md|tests/|docs/DECISIONS\.md", n)]
        self.assertGreater(len(keep), 60)
        return keep

    def test_every_launcher_step_in_the_team_instructions_is_conditional(self):
        """The files a project receives, and the ones an agent reads to set it up, must not require the launcher."""
        read_by_agents = re.compile(r"AGENTS\.md|CLAUDE\.md|canonical/|templates/|docs/team-work/|"
                                    r"docs/(ONBOARDING|GOAL-PROMPT|BLUEPRINT|EXISTING-PROJECT-AUDIT)\.md")
        unconditional = []
        for name in self.shipped():
            if read_by_agents.match(name):
                for number, line in enumerate((ROOT / name).read_text(encoding="utf-8").splitlines(), 1):
                    if LAUNCHER_STEP.search(line) and not CONDITION.search(line):
                        unconditional.append(f"{name}:{number}")
        self.assertEqual(unconditional, [])

    def test_no_shipped_file_requires_the_launcher_or_blocks_work_without_it(self):
        """With the launcher off, nothing in the shipped files may stop hand-run work."""
        found = [f"{name}:{number}" for name in self.shipped()
                 for number, line in enumerate((ROOT / name).read_text(encoding="utf-8").splitlines(), 1)
                 if unconditional(line)]
        self.assertEqual(found, [])

    def test_the_scan_tells_conditional_wording_from_a_requirement(self):
        for line in ("Without the launcher, UNSET blocks dispatch.", "UNSET stops all jobs.",
                     "Every job must use the launcher.", "No dispatch while UNSET.", "Dispatch stays blocked.",
                     "Every job must use the launcher. With the launcher on, it limits access."):
            self.assertTrue(unconditional(line), line)
        for line in ("UNSET stops launcher jobs.", "With the launcher on, its jobs stay blocked until then.",
                     "ON: every delegated job goes through the installed launcher.",
                     "If the team guide says LAUNCHER: ON, every job must use the launcher."):
            self.assertFalse(unconditional(line), line)

    def test_the_front_page_does_not_install_the_launcher(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertNotIn("--install-launcher", readme)
        guide = (ROOT / "docs/team-work/README.md").read_text(encoding="utf-8")
        self.assertIn("\nLAUNCHER: OFF\n", guide)

    def test_the_guide_has_a_whole_job_by_hand(self):
        section = (ROOT / "docs/GUIDE.md").read_text(encoding="utf-8").split("## A job by hand")[1].split("\n## ")[0]
        for step in ["**Brief.**", "**Acceptance tests.**", "**Build.**", "**Review.**", "**Documents.**", "**Check.**",
                     "other provider's app", "stronger model", "**Finish.**", "removes the checklist line", "setup.py\" check-memory"]:
            self.assertIn(step, section)
            section = section.split(step, 1)[1]


class Upgrade(Project):
    """A project made by the earlier public release, upgraded with the current files as the guide describes."""
    RELEASE = "fb1fa4e"

    def test_five_role_release_upgrades_and_then_adds_the_auditor(self):
        archive = subprocess.run(["git", "archive", "--format=tar", self.RELEASE], cwd=ROOT, capture_output=True)
        if archive.returncode:
            self.skipTest(f"Commit {self.RELEASE} is not in this checkout's history.")
        old = self.base / "old"
        with tarfile.open(fileobj=io.BytesIO(archive.stdout)) as tar:
            tar.extractall(old, filter="data")
        code = ("import sys; sys.path.insert(0, sys.argv.pop(1)); import job; sys.exit(job.main())")
        made = subprocess.run([sys.executable, "-I", "-S", "-B", "-c", code, str(old / "scripts"), "init", "--root",
                               str(self.project)], cwd=self.project, env=self.env, capture_output=True, text=True)
        self.assertEqual(made.returncode, 0, made.stdout + made.stderr)
        agents = self.project / ".claude/agents"
        self.assertEqual(len(list(agents.iterdir())), 5)
        manifest = self.project / "team-manifest.json"
        before = json.loads(manifest.read_text(encoding="utf-8"))["files"]

        self.assertIn("Preview only", self.run_setup("update", "--root", ".", "--preview"))
        self.assertFalse((self.base / "no-launcher").exists())  # the preview wrote nothing outside the project
        self.assertIn("Updating: .claude/agents/team-verifier.md", self.run_setup("update", "--root", "."))
        outside = [p.name for p in (self.base / "no-launcher").rglob("*") if p.is_file()]
        self.assertEqual(outside, ["records.guard"])  # the one file the adoption guide discloses
        self.assertIn("PASS", self.run_setup("check-installed", "--root", ".", "--manifest", "team-manifest.json"))
        self.assertIn("PASS", self.run_setup("check-memory"))
        self.assertEqual(len(list(agents.iterdir())), 5)
        self.assertIn("different provider's app", (agents / "team-verifier.md").read_text(encoding="utf-8"))

        # The older guide and rules still demand the launcher; the upgrade checklist replaces that wording.
        guide, rules = self.project / "docs/team-work/README.md", self.project / "AGENTS.md"
        def stale():
            files = [guide, rules, *agents.iterdir(), *(self.project / ".agents/skills").rglob("SKILL.md")]
            return [path.name for path in files for line in path.read_text(encoding="utf-8").splitlines() if unconditional(line)]
        self.assertIn("README.md", stale())
        record = json.loads(manifest.read_text(encoding="utf-8"))
        for path, name in ((guide, "docs/team-work/README.md"), (rules, "AGENTS.md")):
            path.write_bytes((ROOT / name).read_bytes().replace(b"LAUNCHER: OFF\n", b""))
            record["files"][name] = hashlib.sha256(path.read_bytes()).hexdigest()
        manifest.write_text(json.dumps(record), encoding="utf-8")
        self.assertEqual(stale(), [])
        self.assertIn("PASS", self.run_setup("check-installed", "--root", ".", "--manifest", "team-manifest.json"))
        before = record["files"]

        # Add the Auditor by the documented steps.
        created = self.run_setup("init", "--root", ".")
        new = [".claude/agents/team-auditor.md", ".codex/agents/team-auditor.toml",
               ".claude/skills/blueprint-audit/SKILL.md", ".agents/skills/blueprint-audit/SKILL.md"]
        for name in new:
            self.assertIn(f"Created: {name}", created)
        record = json.loads(manifest.read_text(encoding="utf-8"))
        self.assertEqual(set(record["files"]) - set(new), set(before))
        for name in new:
            record["files"][name] = hashlib.sha256((self.project / name).read_bytes()).hexdigest()
        text = guide.read_text(encoding="utf-8")
        self.assertNotIn("LAUNCHER:", text)
        row = next(line for line in text.splitlines() if line.startswith("| Auditor |"))
        text = text.replace("SECURITY APP: Claude\n", "SECURITY APP: Claude\nLAUNCHER: OFF\n")
        guide.write_text(text, encoding="utf-8", newline="\n")
        manifest.write_text(json.dumps(record), encoding="utf-8")
        self.run_setup("check-installed", "--root", ".", "--manifest", "team-manifest.json", code=1)
        record["files"]["docs/team-work/README.md"] = hashlib.sha256(guide.read_bytes()).hexdigest()
        manifest.write_text(json.dumps(record), encoding="utf-8")
        checked = self.run_setup("check-installed", "--root", ".", "--manifest", "team-manifest.json")
        self.assertIn("PASS", checked)
        self.assertIn("auditor", checked)


if __name__ == "__main__":
    unittest.main()
