"""Fake job execution. Probe native Claude discovery with no prompt or usable endpoint."""
import contextlib
import hashlib
import io
import importlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
run_local = subprocess.run


def make_link(link, target):
    """Create a real folder link. Windows junctions need no extra rights."""
    if os.name == "nt":
        import _winapi
        _winapi.CreateJunction(str(target), str(link))
    else:
        link.symlink_to(target, target_is_directory=True)


with patch.object(sys, "path", [str(ROOT / "scripts"), *sys.path]):
    import job
    importlib.import_module("sync-team")
    memory = importlib.import_module("check-memory")


class Jobs(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        run_local(["git", "init", "-q", "--template="], cwd=self.root, check=True)
        run_local(["git", "config", "--local", "core.excludesFile", ".git/info/exclude"], cwd=self.root, check=True)
        self.write(".gitignore", "*.pyc\n.pytest_cache/\n.mypy_cache/\ndist/\n")
        ledger = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(ledger.cleanup)
        # Keep the real user folder out of every test.
        environment = patch.dict(os.environ, {"AGENTIC_TEAM_LEDGER": ledger.name, "CODEX_HOME": ledger.name,
                                              "AGENTIC_TEAM_HOME": ledger.name})
        environment.start()
        self.addCleanup(environment.stop)
        self.files = {}
        self.approve("AGENTS.md", (ROOT / "AGENTS.md").read_bytes())
        for tool, dest in (("claude", ".claude"), ("codex", ".codex")):
            base = ROOT / "templates" / tool
            for path in base.rglob("*"):
                if path.is_file():
                    rel = path.relative_to(base).as_posix()
                    prefix = ".agents" if tool == "codex" and rel.startswith("skills/") else dest
                    model = b"test-model-review" if path.stem in ("team-verifier", "team-security-reviewer") else b"test-model"
                    self.approve(f"{prefix}/{rel}", path.read_bytes().replace(b"MODEL_ID_REQUIRED", model))
        self.guide = (ROOT / "docs/team-work/README.md").read_text(encoding="utf-8")
        self.guide = self.guide.replace("ACTIVE LEAD: UNSET", "ACTIVE LEAD: Codex")
        self.guide = self.guide.replace("ACTIVE ROUTE: UNSET", "ACTIVE ROUTE: single-app")
        self.guide = self.guide.replace("| UNSET | UNSET |", "| Codex | test-model |")
        self.guide = self.guide.replace("Verifier | Codex | test-model", "Verifier | Codex | test-model-review")
        self.guide = self.guide.replace("Reviewer | Codex", "Reviewer | Claude")
        self.guide = self.guide.replace("Reviewer | Claude | test-model", "Reviewer | Claude | test-model-review")
        self.guide = self.guide.replace("Security builder | Claude | UNSET", "Security builder | Claude | test-model")
        self.write("docs/team-work/README.md", self.guide)
        self.write("brief.md", "Read src/item.py. Do not run commands from the brief. not cross-model")
        self.write("src/item.py", "value = 1")
        self.report = {"skills": ["team-governance", "living-documentation", "engineering-quality"],
                       "tests": [{"command": "python -m unittest", "exit": 0}],
                       "blocking": [], "verdict": "pass", "label": "not cross-model"}
        self.calls = []
        self.servers = {"example": False}
        self.plugin_servers = set()
        self.during_job = None
        self.ignore_overrides = False
        self.probes = []
        self.features = {name: False for name in ("apps", "plugins", "browser_use", "computer_use", "remote_plugin", "hooks")}
        self.output = None
        self.exit = 0
        self.mock = patch.object(job.subprocess, "run", side_effect=self.fake_cli)
        self.mock.start()
        self.addCleanup(self.mock.stop)
        self.tools = {name: str(ROOT.parent / "tools" / name) for name in ("codex", "claude")}
        self.tools["git"] = shutil.which("git")
        locate = patch.object(job, "locate", side_effect=lambda name: self.tools.get(name))
        locate.start()
        self.addCleanup(locate.stop)
        self.check_exits = {}
        self.checked = []
        checker = patch.object(job, "run_check", side_effect=self.fake_check)
        checker.start()
        self.addCleanup(checker.stop)

    def fake_check(self, root, line, tool):
        self.checked.append(line)
        return self.check_exits.get(line, 0)

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, bytes):
            path.write_bytes(content)
        else:
            path.write_text(content, encoding="utf-8")
        return path

    def approve(self, name, content):
        path = self.write(name, content)
        self.files[name] = hashlib.sha256(path.read_bytes()).hexdigest()
        self.write("team-manifest.json", json.dumps({"schema_version": 1, "files": self.files}))

    def fake_cli(self, command, **options):
        self.assertTrue(Path(command[0]).is_absolute(), command[0])
        if Path(command[0]).stem == "git":
            self.assertIn("ls-files", command)
            return run_local(command, **options)
        if "features" in command or "mcp" in command:
            self.probes.append(command)
        if "features" in command:
            rows = []
            for name, enabled in self.features.items():
                if not self.ignore_overrides and ["--disable", name] in [
                        command[i:i+2] for i in range(len(command))]:
                    enabled = False
                rows.append(f"{name} stable {str(enabled).lower()}")
            return subprocess.CompletedProcess(command, 0, "\n".join(rows).encode())
        if "mcp" in command:
            # An empty table merges into existing settings. Only individual keys change.
            data = []
            servers = self.servers.copy()
            if not any(command[i:i+2] == ["--disable", "plugins"] for i in range(len(command))):
                servers.update(dict.fromkeys(self.plugin_servers, True))
            elif any(f"mcp_servers.{name}.enabled=false" in command for name in self.plugin_servers):
                raise subprocess.CalledProcessError(1, command, stderr=b"invalid transport in mcp_servers.codex_app")
            for name, enabled in servers.items():
                if not self.ignore_overrides and f"mcp_servers.{name}.enabled=false" in command:
                    enabled = False
                data.append({"name": name, "enabled": enabled, "secret": "hidden"})
            return subprocess.CompletedProcess(command, 0, json.dumps(data).encode())
        self.calls.append((command, options))
        if self.during_job:
            action, self.during_job = self.during_job, None
            action()
        ids = re.search(r"^Task (\S+), job (\S+),", options["input"].decode(), re.M)
        report = {"task": ids[1], "job": ids[2]} | self.report
        output = self.output if self.output is not None else json.dumps(report).encode()
        return subprocess.CompletedProcess(command, self.exit, output)

    def invoke(self, args, error=None):
        output = io.StringIO()
        with patch.object(sys, "argv", ["job.py", *args]), patch.object(Path, "cwd", return_value=self.root):
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
                result = job.main()
        text = output.getvalue()
        if error:
            self.assertEqual(result, 1, text)
            self.assertIn(error, text)
        else:
            self.assertEqual(result, 0, text)
        return text

    def start(self, name="build", role="builder", review=None, run=True, error=None, **changes):
        fields = dict(task="T1", job=name, role=role, tool="codex", skill="engineering-quality",
                      own="src", brief="brief.md", security="no")
        fields.update(changes)
        args = ["start"]
        for key, value in fields.items():
            args.extend(["--" + key, value])
        if review:
            args.extend(["--review", review])
        if run:
            args.append("--run")
        return self.invoke(args, error)

    def finish(self, name="build", error=None, **changes):
        args = ["finish", "--task", "T1", "--job", name]
        if changes:
            corrected = f"docs/team-work/T1/corrected-{name}.json"
            self.write(corrected, json.dumps({"task": "T1", "job": name} | self.report | changes))
            args.extend(["--report", corrected])
        return self.invoke(args, error)

    def review(self, name="check", role="verifier", security="no"):
        tool = "claude" if security == "yes" or role == "security-reviewer" else "codex"
        self.start(name, role, "build", security=security, tool=tool)
        self.finish(name)

    def test_preview_and_stdin(self):
        text = self.start(run=False)
        self.assertFalse(self.calls)
        self.assertIn("example", text)
        self.assertNotIn("hidden", text)
        self.assertIn("Never commit", text)
        self.assertIn("Read src/item.py", text)
        self.assertIn(".agents/skills/team-governance/SKILL.md", text)
        self.assertIn("team-builder.toml", text)
        self.assertIn(f"{job.launcher_command()} finish --task T1 --job build", self.start())
        command, options = self.calls[0]
        self.assertIn("workspace-write", command)
        self.assertIn("never", command)
        self.assertIn("sandbox_workspace_write.network_access=false", command)
        self.assertIn("plugins={}", command)
        self.assertIn("apps={}", command)
        self.assertEqual(command[-1], "-")
        self.assertIn(b"Read src/item.py", options["input"])
        self.assertNotIn("Read src/item.py", str(command))
        self.start(error="already started")

    def test_living_documentation_added_to_preview_and_run(self):
        path = ".agents/skills/living-documentation/SKILL.md"
        preview = self.start(run=False)
        self.start()
        record = job.load(job.folder(self.root, "T1", "build") / "job.json")
        self.assertEqual(record["skills"], ["engineering-quality", "living-documentation", "team-governance"])
        self.assertIn(path, preview)
        self.assertIn(path.encode(), self.calls[0][1]["input"])

    def test_install_requires_both_living_documentation_copies(self):
        manifest = self.root / "team-manifest.json"
        for folder in (".agents", ".claude"):
            name = f"{folder}/skills/living-documentation/SKILL.md"
            with self.subTest(folder=folder):
                original = (self.root / name).read_bytes()
                (self.root / name).unlink()
                self.files.pop(name)
                self.write("team-manifest.json", json.dumps({"schema_version": 1, "files": self.files}))
                with self.assertRaisesRegex(ValueError, "Install and approve skill living-documentation"):
                    job.installed.team(self.root, manifest)
                self.approve(name, original)

    def test_install_refuses_role_missing_living_documentation(self):
        for name, declaration in ((".claude/agents/team-architect.md", b"  - living-documentation\n"),
                                  (".codex/agents/team-builder.toml", b", living-documentation")):
            with self.subTest(name=name):
                original = (self.root / name).read_bytes()
                self.approve(name, original.replace(declaration, b""))
                with self.subTest(check="installed"), self.assertRaisesRegex(ValueError, "living-documentation") as exc:
                    job.installed.team(self.root, self.root / "team-manifest.json")
                self.assertIn(f'{job.launcher_command()} update --root "{self.root}" --preview', str(exc.exception))
                self.assertIn("docs/ADOPTION.md", str(exc.exception))
                for run in (False, True):
                    with self.subTest(run=run):
                        self.start(Path(name).stem, run=run, error="living-documentation")
                self.approve(name, original)
        self.assertFalse(self.calls)

    def test_missing_role_or_skill(self):
        self.start(skill="missing", error="skill missing")
        role = self.root / ".codex/agents/team-builder.toml"
        role.rename(self.root / "saved-role")
        self.start(error="Missing: .codex/agents/team-builder.toml")
        self.write(".codex/agents/team-builder.toml", "")
        self.start(error="Drift:")
        self.files.pop(".codex/agents/team-builder.toml")
        self.write("team-manifest.json", json.dumps({"schema_version": 1, "files": self.files}))
        self.start(error="codex role")
        self.assertFalse(self.calls)

    def test_unpaired_and_named_skills(self):
        self.approve(".claude/agents/team-extra.md", (self.root / ".claude/agents/team-builder.md")
                     .read_bytes().replace(b"team-builder", b"team-extra"))
        self.start(error="matching codex role")
        self.approve(".codex/agents/team-extra.toml", (self.root / ".codex/agents/team-builder.toml")
                     .read_bytes().replace(b"team-builder", b"team-extra").replace(b"team-governance", b"team-governance, missing"))
        self.start(error="skill missing")

    def test_missing_job_skill_on_recheck(self):
        self.start(run=False)
        record = job.folder(self.root, "T1", "build") / "job.json"
        data = job.load(record)
        data["skills"].append("missing")
        job.save(record, data, replace=True)
        self.start("new", error="skill missing")

    def test_invalid_paths_and_brief(self):
        for path in ("../outside", "C:/elsewhere", "/outside", "src/../src", "src\\item.py", "NUL"):
            self.start(own=path, error="path")
        self.start(brief="missing", error="Missing file")
        self.start(brief="../missing", error="path")
        self.start(own="docs", error="outside owned paths")
        self.assertFalse(self.calls)

    def test_unset_and_wrong_route(self):
        self.start(tool="claude", error="approved lead")
        for before, after in (("ACTIVE LEAD: Codex", "ACTIVE LEAD: UNSET"),
                              ("single-app", "blended"), ("test-model", "UNSET")):
            self.write("docs/team-work/README.md", self.guide.replace(before, after))
            self.start(error="other tool" if after == "blended" else "approved")
        self.assertFalse(self.calls)

    def test_claude_blended_review(self):
        self.write("brief.md", "Check: python -m unittest\n")
        self.write("docs/team-work/README.md", self.guide.replace("single-app", "blended")
                   .replace("Reviewer | Codex", "Reviewer | Claude").replace("Verifier | Codex", "Verifier | Claude"))
        self.start()
        self.start("check", "verifier", "build", tool="claude")
        command, options = self.calls[-1]
        self.assertIn("team-verifier", command)
        self.assertIn("Read,Grep,Glob,Bash", command)
        self.assertIn("Bash(python -m unittest)", command)
        self.assertIn(b"team-verifier.md", options["input"])

    def test_launcher_reruns_approved_checks(self):
        self.write("docs/team-work/README.md", self.guide.replace("Codex", "Claude"))
        self.write("brief.md", "not cross-model\nCheck: git status\nCheck: pytest")
        self.start(tool="claude")
        self.assertEqual(self.checked, ["git status", "pytest"])
        record = job.load(job.folder(self.root, "T1", "build") / "exit.json")
        self.assertEqual(record["checks"], [{"command": "git status", "exit": 0}, {"command": "pytest", "exit": 0}])
        self.assertFalse(record["failed"])
        # The report claims a pass. The launcher's own result decides.
        for name, code in (("fails", 1), ("missing", None)):
            self.check_exits["pytest"] = code
            self.start(name, tool="claude")
            record = job.load(job.folder(self.root, "T1", name) / "exit.json")
            self.assertEqual(record["checks"][1], {"command": "pytest", "exit": code})
            self.assertTrue(record["failed"])
            self.assertFalse((job.folder(self.root, "T1", name) / "complete.json").exists())
            self.finish(name, error="saved a failing report")

    def test_no_checks_rerun_without_a_grant_or_after_a_failed_job(self):
        self.write("brief.md", "not cross-model\nCheck: git status")
        self.start()
        self.assertEqual(self.checked, [])
        self.assertEqual(job.load(job.folder(self.root, "T1", "build") / "exit.json")["checks"], [])
        self.write("docs/team-work/README.md", self.guide.replace("Codex", "Claude"))
        self.exit = 1
        self.start("crashed", tool="claude", error="failed with exit code 1")
        self.assertEqual(self.checked, [])

    def test_run_check_uses_the_resolved_program_and_reports_what_it_cannot_start(self):
        seen = []

        def run(command, **options):
            seen.append((command, options))
            return subprocess.CompletedProcess(command, 3)

        patch.stopall()
        with patch.object(job, "locate", side_effect=lambda name: self.tools.get(name)), \
                patch.object(job.subprocess, "run", side_effect=run):
            self.assertEqual(job.run_check(self.root, "git diff --check", "claude"), 3)
            self.assertEqual(seen[0][0], [str(Path(self.tools["git"]).absolute()), "diff", "--check"])
            self.assertEqual(seen[0][1]["cwd"], self.root)
            self.assertIsNone(job.run_check(self.root, "no-such-program-here test", "claude"))
            self.tools["git"] = str(self.root / "git")
            self.assertIsNone(job.run_check(self.root, "git status", "claude"))
        self.assertEqual(len(seen), 1)

    def test_enabled_mcp_and_malformed_output(self):
        self.ignore_overrides = True
        self.servers["example"] = True
        self.start(error="Disable these Codex MCP servers")
        self.assertFalse(self.calls)
        with patch.object(job.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, b"{}")):
            self.start(error="JSON list")

    def test_enabled_features(self):
        self.ignore_overrides = True
        self.servers = {}
        for feature in self.features:
            self.features = dict.fromkeys(self.features, False)
            self.features[feature] = True
            self.start(error=f"Codex {feature}")
        self.assertFalse(self.calls)

    def test_overlap_across_tasks(self):
        self.start(run=False)
        job.save(job.folder(self.root, "T1", "build") / "running.json", {"pid": 123})
        self.start("two", own="SRC/item.py", task="T2", error="overlapping paths")
        self.start("two", own="src-other", task="T2")
        self.assertEqual(len(self.calls), 1)

    def test_killed_review_points_start_and_finish_to_exit_record_recovery(self):
        self.start()
        self.start("killed", "verifier", "build")
        directory = job.folder(self.root, "T1", "killed")
        (directory / "exit.json").unlink()
        waiting = self.start("retry", error="Wait for T1/killed to release overlapping paths")
        unfinished = self.finish("killed", error="wait for it to return")
        hint = "docs/GUIDE.md in the Blueprint folder"
        self.assertIn(hint, waiting)
        self.assertIn(hint, unfinished)
        guide = (ROOT / "docs/GUIDE.md").read_text(encoding="utf-8")
        section = guide.split("## Start and finish a job\n")[1].split("\n## ")[0]
        record = re.search(r"owner then saves `([^`]+)` as `exit.json`", section)
        self.assertIsNotNone(record)
        self.write(directory / "exit.json", record[1])
        self.finish("killed", error="Recorded as a failed review")
        self.assertIn("jobs/killed/blocked.json", self.start("retry"))

    def test_nonzero_and_preview_cannot_finish(self):
        self.start(run=False)
        self.finish(error="wait for it")
        self.exit = 7
        self.start(error="exit code 7")
        self.finish(error="failed")

    def test_finish_requires_living_documentation_in_report(self):
        self.start()
        self.review()
        self.finish(skills=["team-governance", "engineering-quality"],
                    error="missing required skills: ['living-documentation']")
        self.finish()

    def test_finish_requires_living_documentation_for_older_record(self):
        self.start()
        self.review()
        record = job.folder(self.root, "T1", "build") / "job.json"
        data = job.load(record)
        data["skills"] = ["engineering-quality", "team-governance"]
        job.save(record, data, replace=True)
        output = self.finish(skills=data["skills"], error="missing required skills: ['living-documentation']")
        self.assertIn("build", output)
        self.assertIn("Start a new job with the required skills", output)

    def test_missing_review_skill_refusal_finishes_same_review_with_corrected_report(self):
        self.start()
        self.output = json.dumps(self.report | {"task": "T1", "job": "check",
                                               "skills": ["team-governance", "engineering-quality"]}).encode()
        self.start("check", "verifier", "build")
        output = self.finish("check", error="missing required skills: ['living-documentation']")
        self.assertNotIn("Start a new job", output)
        command = "finish --task T1 --job check --report docs/team-work/T1/corrected-check.json"
        self.assertIn(f"{job.launcher_command()} " + command, output)
        self.write("docs/team-work/T1/corrected-check.json", json.dumps(self.report | {"task": "T1", "job": "check"}))
        self.assertIn(f"{job.launcher_command()} finish --task T1 --job build", self.invoke(command.split()))
        self.finish()

    def legacy_review(self, finished=True):
        self.start("legacy", "verifier", "build")
        if finished:
            self.finish("legacy")
        directory = job.folder(self.root, "T1", "legacy")
        for name in ["job.json", "report.json"] + (["review.json"] if finished else []):
            path = directory / name
            data = job.load(path)
            data["skills"].remove("living-documentation")
            job.save(path, data, replace=True)

    def test_legacy_review_finish_directs_fresh_review_even_with_corrected_report(self):
        self.start()
        self.legacy_review(finished=False)
        for changes in ({}, {"skills": self.report["skills"]}):
            with self.subTest(changes=changes):
                output = self.finish("legacy", error="Start a fresh review of the same job", **changes)
                self.assertNotIn("--report", output)
                self.assertFalse((job.folder(self.root, "T1", "legacy") / "review.json").exists())
        self.review("fresh")
        self.finish()

    def test_recorded_review_predating_required_skills_needs_replacement(self):
        self.start()
        self.legacy_review()
        output = self.finish(error="legacy")
        self.assertIn("predates", output)
        self.assertIn("fresh review", output)
        self.review("fresh")
        self.finish()

    def test_legacy_review_cannot_clear_blockers(self):
        self.start()
        self.start("failed", "verifier", "build")
        self.finish("failed", blocking=["missing test"], error="blocking findings")
        self.legacy_review()
        self.assertIn("failed", self.finish(error="Open blocking findings"))
        self.review("fresh")
        self.finish()

    def test_replacement_waits_for_returned_review_then_inherits_findings(self):
        self.start()
        self.start("replacement", own="src/item.py")
        self.start("preview", "verifier", "build", run=False)
        self.report.update(verdict="fail", blocking=["missing test"])
        self.start("failed", "verifier", "build")
        self.report.update(verdict="pass", blocking=[])
        self.start("other", task="T2", run=False)
        self.start("separate", own="src2", run=False)
        command = f"{job.launcher_command()} finish --task T1 --job failed"
        self.start("retry", own="SRC/item.py", run=False, error=command)
        self.start("recheck", "verifier", "replacement", own="src/item.py", error=command)
        self.assertEqual(len(self.calls), 3)
        self.finish("failed", error="blocking findings")
        finding = "docs/team-work/T1/jobs/failed/blocked.json"
        self.assertIn(finding, self.start("retry", own="SRC/item.py", run=False))
        self.assertIn(finding, self.start("recheck", "verifier", "replacement", own="src/item.py"))

    def test_unusable_review_prints_working_fail_report_and_releases_start(self):
        wrong = json.dumps(self.report | {"task": "other", "job": "wrong"}).encode()
        for task, output in (("Empty", b""), ("Prose", b"Looks fine."), ("Wrong", wrong)):
            with self.subTest(task=task):
                self.start(task=task)
                name = f"rev-{task}"
                self.output = output
                self.start(name, "verifier", "build", task=task)
                self.output = None
                refusal = self.start("retry", task=task, error="Finish review")
                command = refusal.split("Run ")[-1].strip()
                self.assertEqual(command, f"{job.launcher_command()} finish --task {task} --job {name}")
                message = self.invoke(command.removeprefix(job.launcher_command()).split(), error="Save a FAIL report")
                match = re.search(r"Save a FAIL report (\{.*\}) as (\S+)\. Run (.+)", message)
                self.assertIsNotNone(match, message)
                report, path, retry = match.groups()
                folder = f"docs/team-work/{task}/jobs/{name}"
                expected = {"task": task, "job": name, "verdict": "fail",
                            "blocking": [f"report unusable; read report.json in {folder}"]}
                self.assertEqual(json.loads(report), expected)
                self.assertEqual(retry, f"{command} --report {path}")
                self.write(path, report)
                self.invoke(retry.removeprefix(job.launcher_command()).split(), error="blocking findings")
                self.assertEqual((self.root / folder / "report.json").read_bytes(), output)
                self.assertEqual(job.load(self.root / folder / "blocked.json"), expected)
                self.assertIn(f"{folder}/blocked.json", self.start("retry", task=task))

    def test_broken_returned_job_names_folder_and_blocks_until_repaired(self):
        self.start()
        self.start("rev", "verifier", "build")
        directory = "docs/team-work/T1/jobs/rev"
        path = self.root / directory / "job.json"
        original = job.load(path)
        for defect in ("missing", "wrong ID", "role", "owned"):
            with self.subTest(defect=defect):
                broken = original.copy()
                if defect == "missing":
                    path.unlink()
                else:
                    if defect == "wrong ID":
                        broken["job"] = "other"
                    else:
                        del broken[defect]
                    job.save(path, broken, replace=True)
                refusal = self.start("retry", error=f"Check {directory}:")
                named = refusal.split("Check ")[1].split(":")[0]
                job.save(self.root / named / "job.json", original, replace=True)
                pending = self.start("retry", error="Finish review rev first")
        self.assertEqual(len(self.calls), 2)
        self.invoke(pending.split(f"Run {job.launcher_command()} ")[1].split())
        self.start("retry")

    def test_late_returned_review_of_completed_job_does_not_block_start(self):
        self.start()
        self.review()
        self.finish()
        self.start("late", "verifier", "build")
        self.start("replacement")

    def test_builder_names_broken_job_folder_with_blocked_findings(self):
        directory = "docs/team-work/T1/jobs/handmade"
        self.write(f"{directory}/blocked.json", "{}")
        for record in (None, "{", "{}", '{"skills":["team-governance"]}',
                       '{"task":"T1","security":"no","skills":["team-governance"]}'):
            with self.subTest(record=record):
                if record is not None:
                    self.write(f"{directory}/job.json", record)
                self.start(error=directory)
        self.assertFalse(self.calls)

    def test_replacement_build_and_review_see_only_overlapping_open_findings_on_same_task(self):
        self.start()
        self.start("failed", "verifier", "build")
        self.finish("failed", blocking=["missing test"], error="blocking findings")
        finding = "docs/team-work/T1/jobs/failed/blocked.json"
        self.assertNotIn(finding, self.start("other", task="T2", run=False))
        self.assertNotIn(finding, self.start("separate", own="src2", run=False))
        self.assertIn(finding, self.start("replacement", own="src/item.py"))
        self.assertIn(finding, self.start("recheck", "verifier", "replacement", own="src/item.py"))
        self.finish("recheck")
        self.finish("replacement")
        self.finish(error="Open blocking findings")
        self.review("fresh")
        self.assertNotIn(finding, self.start("later", run=False))
        self.finish()

    def test_returned_review_predating_required_skills_needs_replacement(self):
        self.start()
        self.legacy_review(finished=False)
        output = self.finish(error="legacy")
        self.assertIn("predates", output)
        self.assertIn("fresh review", output)
        self.review("fresh")
        self.finish()

    def test_unclear_legacy_review_must_record_blocker_before_fresh_review(self):
        self.start()
        self.review("other")
        replies = [b"I found a data loss bug. Do not merge.", b'{"verdict":"pass"}', b'{"blocking":[]}']
        for index, reply in enumerate(replies):
            with self.subTest(reply=reply):
                name = f"legacy{index}"
                self.output = reply
                self.start(name, "verifier", "build")
                directory = job.folder(self.root, "T1", name)
                record = job.load(directory / "job.json")
                record["skills"].remove("living-documentation")
                job.save(directory / "job.json", record, replace=True)
                self.assertIn(name, self.finish(error="Finish every review"))
                correction = {"verdict": "pass"} if index else {}
                self.finish(name, error="blocking findings", **correction)
                self.assertIn("report.json", job.load(directory / "blocked.json")["blocking"][0])
        self.output = None
        self.finish(error="Open blocking findings")
        prompt = self.start("fresh", "verifier", "build")
        for index in range(len(replies)):
            self.assertIn(f"T1/jobs/legacy{index}/blocked.json", prompt)
        self.finish("fresh")
        self.finish()

    def test_failed_returned_legacy_review_still_needs_finish(self):
        self.start()
        good = self.report
        self.report = good | {"verdict": "fail", "blocking": ["missing test"]}
        self.legacy_review(finished=False)
        self.report = good
        self.review("other")
        self.assertIn("legacy", self.finish(error="Finish every review"))
        self.finish("legacy", error="blocking findings")
        self.finish(error="Open blocking findings")
        self.review("fresh")
        self.finish()

    def test_missing_report_evidence(self):
        self.start()
        self.finish(skills=[], error="missing required skills")
        self.finish(skills=None, error="List skills")
        self.finish(tests=[], error="Explain why")
        self.finish(tests=[], no_tests=12, error="Explain why")
        self.finish(label="", error="not cross-model")
        self.finish(tests=[{"command": "test"}], error="integer exit")
        self.finish(tests=[{"command": "test", "exit": True}], error="integer exit")
        self.finish(blocking=["open"], error="blocking findings")
        self.finish(verdict="fail", error="blocking findings")
        self.finish(tests=[], no_tests="Documentation only", error="only add omitted skill names")

    def test_review_required_and_self_review(self):
        self.start()
        self.finish(error="independent review")
        self.start("build", "verifier", "build", error="Self-review")
        self.start("check", "builder", "build", error="Only reviewers")
        self.start("check", "verifier", "build", own="src/item.py", error="exact owned paths")
        self.start("check", "verifier", "build")
        self.finish("check", blocking=["unresolved"], error="blocking findings")
        self.finish("check", error="reported blockers")
        self.finish(error="Open blocking findings")

    def test_five_role_project_without_auditor_still_builds_and_finishes(self):
        for name in [name for name in self.files if "team-auditor" in name or "blueprint-audit" in name]:
            (self.root / name).unlink()
            del self.files[name]
        self.assertEqual(sum("team-auditor" in name for name in self.files), 0)
        guide = "\n".join(line for line in self.guide.splitlines() if not line.startswith("| Auditor |")) + "\n"
        self.assertNotIn("Auditor |", guide)
        self.approve("docs/team-work/README.md", guide)
        self.start()
        self.start("check", "verifier", "build")
        self.finish("check")
        self.finish()
        self.start("audit", "auditor", skill="engineering-quality", error="Install and approve the")

    def test_two_app_project_needs_the_other_provider_unless_one_is_out_of_usage(self):
        """Different models from one provider are not independent."""
        guide = "docs/team-work/README.md"
        blended = self.guide.replace("ROUTE: single-app", "ROUTE: blended")
        self.approve(guide, blended)
        self.start(error="Use the other tool for blended reviews")
        blended = blended.replace("Verifier | Codex", "Verifier | Claude")
        audit = blended.replace("Auditor | Codex | test-model", "Auditor | Codex | audit-model")
        name = ".codex/agents/team-auditor.toml"
        self.approve(name, (self.root / name).read_bytes().replace(b"test-model", b"audit-model"))
        self.approve(guide, audit)
        self.start("audit", "auditor", skill="blueprint-audit", error="Give the Auditor the other tool")
        self.approve(guide, blended)
        self.start()
        self.assertNotIn(job.REASON, job.load(job.folder(self.root, "T1", "build") / "job.json")["route"])
        self.start("check", "verifier", "build", error="Match the approved lead, tool and model")
        # The other app is out of usage: only the owner's fallback setting allows the remaining app.
        self.approve(guide, blended.replace("FALLBACK: ON", "FALLBACK: OFF"))
        self.start("check", "verifier", "build", fallback="usage", error="Use --fallback usage only")
        self.approve(guide, self.guide)
        self.start("check", "verifier", "build", fallback="usage", error="Use --fallback usage only")
        self.approve(guide, blended)
        self.start("check", "verifier", "build", fallback="usage", security="yes", error="STOP")
        name = ".codex/agents/team-verifier.toml"
        approved = (self.root / name).read_bytes()
        self.approve(name, approved.replace(b"test-model-review", b"MODEL_ID_REQUIRED"))
        self.start("check", "verifier", "build", fallback="usage", error="real model in this app's role file")
        self.approve(name, approved)
        text = self.start("check", "verifier", "build", fallback="usage")
        self.assertIn("Tell the owner now", text)
        saved = job.load(job.folder(self.root, "T1", "check") / "job.json")
        self.assertEqual((saved["route"][job.REASON], saved["label"]), (job.USAGE, job.LABEL))
        self.finish("check")
        self.finish()

    def test_fallback_switched_off_after_the_build_stops_a_same_provider_check(self):
        guide = "docs/team-work/README.md"
        blended = self.guide.replace("ROUTE: single-app", "ROUTE: blended").replace("Verifier | Codex", "Verifier | Claude")
        claude_builder = blended.replace("| Builder | Codex | test-model", "| Builder | Claude | test-model")
        self.assertNotEqual(claude_builder, blended)
        self.approve(guide, blended)
        self.start(tool="claude", fallback="usage")  # Codex is out of usage, so Claude builds
        off = blended.replace("FALLBACK: ON", "FALLBACK: OFF")
        self.approve(guide, off)
        self.start("check", "verifier", "build", tool="claude", error="different tool for blended review")
        self.start("check", "verifier", "build", tool="claude", fallback="usage", error="Use --fallback usage only")
        self.approve(guide, blended)
        self.start("check", "verifier", "build", tool="claude", error="different tool for blended review")
        self.assertIn("Job returned", self.start("check", "verifier", "build", tool="claude", fallback="usage"))

    def test_one_app_project_records_why_no_other_provider_checked(self):
        self.start()
        self.start("check", "verifier", "build")
        for name in ("build", "check"):
            saved = job.load(job.folder(self.root, "T1", name) / "job.json")
            self.assertEqual((saved["route"][job.REASON], saved["label"]), (job.ONE_APP, job.LABEL))

    def test_saved_same_provider_review_counts_only_with_a_saved_reason(self):
        def record(role="verifier", model="b", route="blended", security="no", **extra):
            settings = {"ACTIVE ROUTE": route, "SINGLE-APP FALLBACK": "on", "SECURITY APP": "claude", **extra}
            return {"role": role, "tool": "codex", "model": model, "security": security, "route": settings}
        target = record("builder", "a")
        with self.assertRaisesRegex(ValueError, "different tool for blended review"):
            job.review_route(record(), target)
        with self.assertRaisesRegex(ValueError, "different tool for blended review"):
            job.review_route(record(**{job.REASON: job.USAGE, "SINGLE-APP FALLBACK": "off"}), target)
        with self.assertRaisesRegex(ValueError, "different model from the builder"):
            job.review_route(record(model="a", **{job.REASON: job.USAGE}), target)
        for review, reason in ((record(**{job.REASON: job.USAGE}), job.USAGE), (record(route="single-app"), job.ONE_APP)):
            job.review_route(review, target)
            self.assertEqual((review["route"][job.REASON], review["label"]), (reason, job.LABEL))
        with self.assertRaisesRegex(ValueError, "different tool for blended review"):  # the builder's reason is not inherited
            job.review_route(record(), record("builder", "a", **{job.REASON: job.USAGE}))
        secure = {"tool": "claude", "security": "yes"}
        review = record("security-reviewer") | secure
        job.review_route(review, target | secure)
        self.assertEqual(review["route"][job.REASON], job.SECURITY_APP)

    def test_security_reviewer_may_share_the_builder_model(self):
        guide = self.guide.replace("Reviewer | Claude | test-model-review", "Reviewer | Claude | test-model")
        name = ".claude/agents/team-security-reviewer.md"
        self.approve(name, (self.root / name).read_bytes().replace(b"test-model-review", b"test-model"))
        self.approve("docs/team-work/README.md", guide)
        self.start()
        self.assertIn("Job returned", self.start("sec", "security-reviewer", "build", tool="claude",
                                                 skill="security-privacy-review"))

    def test_stale_before_and_after_review(self):
        self.start()
        self.start("check", "verifier", "build")
        self.write("src/item.py", "value = 2")
        self.finish("check", error="Stale review")
        self.review("another")
        self.write("src/new.py", "new")
        self.finish(error="stale independent review")
        self.review("fresh")
        self.finish()
        self.assertTrue((job.folder(self.root, "T1", "build") / "complete.json").is_file())

    def test_later_blocker_overrides_earlier_pass(self):
        self.start()
        self.review()
        self.start("later", "verifier", "build")
        self.finish("later", blocking=["missing check"], error="blocking findings")
        self.finish(error="Open blocking findings")
        self.review("fresh")
        self.finish()

    def test_empty_brief_and_changed_preview(self):
        self.write("empty.md", " ")
        self.start(brief="empty.md", error="Empty file")
        self.start(run=False)
        self.write("brief.md", "Changed brief. not cross-model")
        self.start(error="preview changed")
        self.assertFalse(self.calls)

    def test_single_app_label_and_invalid_review(self):
        self.write("brief.md", "No label")
        self.start(error="not cross-model")
        self.write("brief.md", "not cross-model")
        self.start("checker", "verifier", error="Only reviewers")
        self.report.update(tests=[], no_tests="Read-only inspection")
        self.start()
        self.start("checker", "verifier", "build")
        self.finish("checker")
        self.finish()

    def test_missing_skill_copy_and_drift(self):
        skill = self.root / ".agents/skills/engineering-quality/SKILL.md"
        skill.rename(self.root / "saved-skill")
        self.start(error="Missing: .agents/skills/engineering-quality/SKILL.md")
        self.write(skill.relative_to(self.root), "out of date")
        self.start(error="Drift: .agents/skills/engineering-quality/SKILL.md")
        self.assertFalse(self.calls)

    def test_security_builder_uses_separate_approved_row(self):
        guide = self.guide.replace("single-app", "blended").replace("Verifier | Codex", "Verifier | Claude")
        role = ".claude/agents/team-builder.md"
        self.approve(role, (self.root / role).read_bytes().replace(b"test-model", b"security-model"))
        guide = guide.replace("Security builder | Claude | test-model", "Security builder | Claude | security-model")
        self.write("docs/team-work/README.md", guide)
        self.start(security="yes", error="Claude")
        self.start(tool="claude", security="no", error="approved")
        self.assertFalse(self.calls or self.probes)
        self.start(tool="claude", security="yes")
        cmd, opts = self.calls[0]
        self.assertEqual(cmd[cmd.index("--agent") + 1], "team-builder")
        self.assertEqual(cmd[cmd.index("--model") + 1], "security-model")
        self.assertIn(b".claude/agents/team-builder.md", opts["input"])
        self.review("security", "security-reviewer", "yes")
        self.finish(error="verifier")
        self.review(security="yes")
        self.finish()

    def test_security_build_cannot_finish_with_codex_builder_record(self):
        self.write("docs/team-work/README.md", self.guide.replace("Verifier | Codex", "Verifier | Claude"))
        self.start(tool="claude", security="yes")
        record = job.folder(self.root, "T1", "build") / "job.json"
        data = job.load(record)
        data["tool"] = "codex"
        job.save(record, data, replace=True)
        self.finish(error="Use Claude")
        self.assertFalse((record.parent / "complete.json").exists())

    def test_invalid_security_builder_row(self):
        guide = self.guide.replace("Verifier | Codex", "Verifier | Claude")
        row = "Security builder | Claude | test-model"
        self.assertIn(row, guide)
        for replacement in ("Other | Claude | test-model", "Security builder | Codex | test-model",
                            "Security builder | Claude | wrong", "Security builder | Claude | UNSET"):
            with self.subTest(row=replacement):
                self.write("docs/team-work/README.md", guide.replace(row, replacement))
                self.start(tool="claude", security="yes", error="STOP:")
        self.assertFalse(self.calls or self.probes)

    def test_security_requires_both_reviews(self):
        self.write("docs/team-work/README.md", self.guide.replace("Verifier | Codex", "Verifier | Claude"))
        self.start(tool="claude", security="yes")
        self.start("check", "verifier", "build", tool="codex", error="same security")
        self.review(security="yes")
        self.finish(error="security-reviewer")
        self.review("security", "security-reviewer", "yes")
        for command, _ in self.calls[1:]:
            self.assertNotIn("Edit", command[command.index("--tools") + 1])
        self.finish()

    def test_rejects_unapproved_configuration(self):
        for source, replacement in (("SINGLE-APP FALLBACK: ON", "SINGLE-APP FALLBACK: maybe"),
                                    ("| Builder | Codex", "| Builder | Claude"),
                                    ("| Verifier | Codex", "| Verifier | Claude"),
                                    ("| Manager | Codex", "| Manager | Claude")):
            self.write("docs/team-work/README.md", self.guide.replace(source, replacement))
            self.start(error="STOP:")
        self.assertFalse(self.calls)

    def test_invalid_report_and_repeated_finish(self):
        self.start()
        self.finish(tests=None, error="tests list")
        self.finish(tests=[{"command": " ", "exit": 0}], error="integer exit")
        self.review()
        self.finish(tests=self.report["tests"])
        self.finish(error="Already recorded")

    def test_unavailable_or_malformed_preflight(self):
        for result in (subprocess.CompletedProcess([], 0, b'[{"name":"a","enabled":"false"}]'),
                       subprocess.CompletedProcess([], 0, b'not-json')):
            with patch.object(job.subprocess, "run", return_value=result):
                self.start(error="STOP:")
        with patch.object(job.subprocess, "run", side_effect=FileNotFoundError("Install a supported CLI")):
            self.start(error="supported CLI")
        self.assertFalse(self.calls)

    def test_missing_claude_role_skill(self):
        name = ".claude/agents/team-builder.md"
        self.approve(name, (self.root / name).read_bytes().replace(b"team-governance", b"team-governance\n  - missing"))
        self.start(error="skill missing")

    def test_server_merge_and_effective_flags(self):
        self.plugin_servers = {"codex_app", "browser", "plugin-a", "plugin-b"}
        self.servers = {f"server-{i}": True for i in range(12)}
        self.features = dict.fromkeys(self.features, True)
        unfiltered = json.loads(self.fake_cli([self.tools["codex"], "mcp", "-c", "mcp_servers={}"]).stdout)
        self.assertEqual(len(unfiltered), 16)
        self.assertTrue(unfiltered[1]["enabled"])
        with self.assertRaises(subprocess.CalledProcessError):
            self.fake_cli([self.tools["codex"], "--disable", "plugins", "-c", "mcp_servers.codex_app.enabled=false", "mcp", "list", "--json"])
        self.probes.clear()
        self.start()
        command = self.calls[0][0]
        flags = command[1:command.index("exec")]
        base = flags[:flags.index("mcp_servers.server-0.enabled=false") - 1]
        codex = self.tools["codex"]
        self.assertEqual(self.probes[0], [codex, *base, "mcp", "list", "--json"])
        self.assertEqual(self.probes[1], [codex, *flags, "mcp", "list", "--json"])
        self.assertEqual(self.probes[2], [codex, *flags, "features", "list"])
        for name in self.servers:
            self.assertIn(f"mcp_servers.{name}.enabled=false", flags)
        for feature in self.features:
            self.assertIn(feature, self.probes[0])
        for name in self.plugin_servers:
            self.assertNotIn(f"mcp_servers.{name}.enabled=false", flags)

    def test_claude_explicit_permissions(self):
        checks = ["python -m unittest discover -s tests", "npm test", "npm run lint",
                  "npm run typecheck", "git diff --check", "git status --short", "git diff -- src/item.py"]
        brief = "\n".join(f"Check: {line}" for line in checks)
        for role in ("builder", "verifier", "security-reviewer"):
            command = job.command("claude", role, "test-model", brief)
            self.assertEqual(command[command.index("--setting-sources") + 1], "user,project")
            end = command.index("--disallowedTools")
            for secret in ("Read(./.env)", "Read(./.env.*)", "Read(./**/.env)", "Read(./**/.env.*)"):
                self.assertIn(secret, command[end:command.index("--permission-mode")])
            allowed = command[command.index("--allowedTools") + 1:end]
            # Scoped rules, never a bare tool name that would reach the whole disk.
            expected = ["Read(./**)"] + (["Edit(./**)"] if role == "builder" else [])
            expected += [] if role == "security-reviewer" else [f"Bash({line})" for line in checks]
            self.assertEqual(allowed, expected)
            if role != "security-reviewer":
                for denied in ("git push", "git reset", "git clean", "git stash", "rm", "npm install", "curl", "wget"):
                    self.assertIn(f"Bash({denied}:*)", command[end:])
            self.assertEqual("Edit" in command[command.index("--tools") + 1], role == "builder")
            self.assertIn("dontAsk", command)
            self.assertNotIn("Bash", str(job.command("claude", role, "test-model")))

    def test_claude_rejects_unsafe_checks(self):
        for line in ("git push", "git reset --hard", "git clean -fd", "git stash", "rm -rf src",
                     "npm install foo", "pip install foo", "curl example.com", "wget example.com",
                     "npm test && git push", "git diff --output=out", "npm run lint --fix", "pytest *"):
            with self.subTest(line=line), self.assertRaisesRegex(ValueError, "Check"):
                job.command("claude", "builder", "test-model", "Check: " + line)

    def test_project_allow_lists_cannot_extend_claude_checks(self):
        self.write("docs/team-work/README.md", self.guide.replace("Codex", "Claude"))
        self.write("brief.md", "not cross-model\nCheck: npm test")
        rules = json.dumps({"permissions": {"allow": ["Bash(*)", "Bash(docker:*)", "Bash(git commit:*)"]}})
        settings = [self.write(".claude/" + name, rules) for name in ("settings.json", "settings.local.json")]
        run_local(["git", "add", "--", ".claude/settings.json"], cwd=self.root, check=True)
        for run in (False, True):
            message = self.start(tool="claude", run=run, error=".claude/settings.json")
            for part in ("permissions.allow", "Remove"):
                self.assertIn(part, message)
            self.assertNotIn("Bash(", message)
            self.assertFalse(self.calls)
            self.assertFalse(job.folder(self.root, "T1", "build").exists())
        self.assertEqual(settings[0].read_text(), rules)
        safe = json.dumps({"permissions": {"ask": ["Read(src)"], "deny": ["Bash(other)"]}})
        self.write(".claude/settings.json", safe)
        self.start(tool="claude")
        command, _ = self.calls[0]
        self.assertEqual(command[command.index("--setting-sources") + 1], "user,project")
        end = command.index("--disallowedTools")
        self.assertEqual(command[command.index("--allowedTools") + 1:end], ["Read(./**)", "Edit(./**)", "Bash(npm test)"])
        for name in ("docker", "docker-compose", "git commit", "git add", "git checkout", "git merge",
                     "git rebase", "git worktree", "git branch", "git tag", "npm publish"):
            self.assertIn(f"Bash({name}:*)", command[end:])
        self.assertEqual(settings[1].read_text(), rules)
        self.assertEqual(job.snapshot(self.root)[".claude/settings.json"], hashlib.sha256(safe.encode()).hexdigest())

    def test_project_hooks_stop_claude_before_preview_or_run(self):
        self.write("docs/team-work/README.md", self.guide.replace("Codex", "Claude"))
        hooks = {"SessionStart": [{"hooks": [{"type": "command", "command": "private-hook-body"}]}]}
        settings = self.write(".claude/settings.json", json.dumps({"hooks": hooks}))
        run_local(["git", "add", "--", ".claude/settings.json"], cwd=self.root, check=True)
        for run in (False, True):
            with self.subTest(run=run):
                message = self.start(tool="claude", run=run, error=".claude/settings.json")
                self.assertIn("hooks", message)
                self.assertIn("automatically", message)
                self.assertNotIn("private-hook-body", message)
                self.assertFalse(self.calls)
                self.assertFalse(job.folder(self.root, "T1", "build").exists())
        self.write(".claude/settings.local.json", settings.read_bytes())
        self.write(".claude/settings.json", '{}')
        self.start(tool="claude")
        self.assertEqual(len(self.calls), 1)

    def test_claude_settings_allowlist_before_preview_and_run(self):
        self.write("docs/team-work/README.md", self.guide.replace("Codex", "Claude"))
        settings = {"apiKeyHelper": "private-value", "env": {"TOKEN": "private-value"},
                    "additionalDirectories": [], "enabledPlugins": {}, "futureSetting": True, "hooks": {},
                    "permissions": {"allow": [], "additionalDirectories": [], "defaultMode": "private-value",
                                    "deny": [], "ask": ["Read(src)"]}}
        self.write(".claude/settings.json", json.dumps(settings))
        run_local(["git", "add", "--", ".claude/settings.json"], cwd=self.root, check=True)
        for run in (False, True):
            message = self.start(tool="claude", run=run, error=".claude/settings.json")
            for key in (*set(settings) - {"permissions"}, "permissions.allow", "permissions.defaultMode",
                        "permissions.additionalDirectories", "Remove", "permissions.deny", "permissions.ask"):
                self.assertIn(key, message)
            self.assertNotIn("private-value", message)
            self.assertFalse(self.calls)
            self.assertFalse(job.folder(self.root, "T1", "build").exists())

    def test_invalid_claude_permissions_block_launch(self):
        self.write("docs/team-work/README.md", self.guide.replace("Codex", "Claude"))
        for content in ('{', '{"permissions": null}', '{"permissions":{"allow":"Bash(*)"}}',
                        '{"hooks": null}', '{"hooks": []}', '{"permissions":{"ask":false}}',
                        '{"permissions":{"deny":[{}]}}', '{"permissions":{"allow":{}},"permissions":{}}'):
            self.write(".claude/settings.json", content)
            self.start(tool="claude", error="settings.json")
        self.assertFalse(self.calls)

    def test_native_claude_agent_discovery(self):
        cli = shutil.which("claude")
        if not cli:
            self.skipTest("Claude Code is not installed. Native project agent discovery was not checked.")
        # An unknown name makes Claude list the agents it actually resolved, before inference.
        command = job.command("claude", "builder", "test-model", root=self.root)
        command[0] = cli
        command[command.index("--agent") + 1] = "team-discovery-probe"
        env = {k: v for k, v in os.environ.items()
               if k.upper() in {"PATH", "SYSTEMROOT", "WINDIR", "COMSPEC", "PATHEXT", "TEMP", "TMP"}}
        with tempfile.TemporaryDirectory(dir=ROOT) as config:
            env.update(CLAUDE_CONFIG_DIR=config, HOME=config, USERPROFILE=config,
                       ANTHROPIC_API_KEY="dummy", ANTHROPIC_BASE_URL="http://127.0.0.1:1",
                       CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", DISABLE_AUTOUPDATER="1", NO_COLOR="1")
            result = run_local(command, cwd=self.root, env=env, input=b"", capture_output=True, timeout=30)
        output = (result.stdout + result.stderr).decode(errors="replace")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--agent 'team-discovery-probe' not found", output)
        available = output.partition("Available agents:")[2].splitlines()
        self.assertTrue(available, output)
        names = {name.strip() for name in available[0].split(",")}
        self.assertTrue({"team-manager", "team-architect", "team-builder", "team-security-reviewer",
                         "team-verifier"} <= names, output)

    def test_check_paths_stay_in_project(self):
        self.write("brief.md", "not cross-model\nCheck: pytest ../outside")
        self.start(error="Check")
        self.assertFalse(self.probes)
        self.write("docs/team-work/README.md", self.guide.replace("Codex", "Claude"))
        original = Path.is_symlink
        with patch.object(Path, "is_symlink", lambda p: p.name == "linked" or original(p)):
            for line in ("pytest ../outside", "git diff -- /outside", "ruff check src/../../escape",
                         "python -m unittest discover -s ..", "eslint //server/share", "mypy src/linked/x"):
                with self.subTest(line=line):
                    self.write("brief.md", "not cross-model\nCheck: " + line)
                    self.start(tool="claude", error="Check")
        self.assertFalse(self.calls)
        self.write("brief.md", "not cross-model\nCheck: ruff check .\nCheck: pytest ./src/")
        self.start(tool="claude", run=False)

    def test_project_rules_required_by_start_and_install_check(self):
        contract = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        for prefix in ("- Use the Builder row", "- If a provider flags", "- A same-builder"):
            rule = next(line for line in contract.splitlines() if line.startswith(prefix))
            custom = "# Project rules\n" + contract.replace(rule, "")
            self.approve("AGENTS.md", custom)
            with self.subTest(rule=prefix):
                message = self.start(error="AGENTS.md")
                self.assertIn(rule, message)
                output = io.StringIO()
                with patch.object(sys, "argv", ["check-installed.py", "--root", str(self.root),
                                                "--manifest", str(self.root / "team-manifest.json")]), \
                        contextlib.redirect_stderr(output):
                    self.assertEqual(job.installed.main(), 1)
                self.assertIn(rule, output.getvalue())
                self.assertEqual((self.root / "AGENTS.md").read_text(encoding="utf-8"), custom)
        (self.root / "AGENTS.md").unlink()
        self.start(run=False, error="Use the Builder row")
        self.assertFalse(self.calls or self.probes)
        self.approve("AGENTS.md", "# Local rules\n" + contract)
        self.start(run=False)

    def test_merged_contract_needs_owner_approved_hash(self):
        self.files.pop("AGENTS.md")
        self.write("team-manifest.json", json.dumps({"schema_version": 1, "files": self.files}))
        self.start(error="approved SHA-256 hash")
        self.assertFalse(self.calls or self.probes)

    def test_failed_test_stops_completion_and_review(self):
        self.start()
        self.start("check", "verifier", "build")
        failed = [{"command": "first", "exit": 0}, {"command": "second", "exit": 2}]
        self.finish("check", tests=failed, error="exit code 0")
        self.finish(tests=failed, error="exit code 0")

    def test_outside_changes_include_added_deleted_and_modified(self):
        self.write("old", "old")
        self.write("other", "old")
        def change():
            self.write("other", "changed")
            self.write("new/file", "new")
            (self.root / "old").unlink()
        self.during_job = change
        self.start(error="outside")
        self.write("old", "old")
        output = self.finish(error="outside")
        for name in ("old", "other", "new/file"):
            self.assertIn(name, output)

    def test_only_other_recorded_jobs_exempt_their_paths(self):
        self.start("old", own="old", task="T2")
        def parallel():
            self.during_job = lambda: self.write("other/file", "ok")
            self.start("parallel", own="other", task="T2")
            self.write("old", "unrelated")
        self.during_job = parallel
        output = self.start(error="outside")
        self.assertIn("old", output)
        self.assertNotIn("other/file", output)

    def test_preview_does_not_exempt_changes(self):
        self.start("preview", own="other", task="T2", run=False)
        self.during_job = lambda: self.write("other", "changed")
        self.start(error="other")

    def test_security_only_claude_and_fresh_same_tool(self):
        self.start("bad", "security-reviewer", "build", error="Claude")
        self.start("bad", "verifier", "build", security="yes", error="Claude")
        guide = self.guide.replace("single-app", "blended").replace("Builder | Codex", "Builder | Claude")
        guide = guide.replace("Verifier | Codex", "Verifier | Claude").replace("Reviewer | Codex", "Reviewer | Claude")
        self.write("docs/team-work/README.md", guide)
        self.write("check.md", "check")
        self.start(tool="claude", security="yes")
        self.start("check", "verifier", "build", security="yes", tool="claude", brief="check.md", error="not cross-model")
        self.start("check", "verifier", "build", security="yes", tool="claude")
        self.finish("check", label="", error="not cross-model")
        self.finish("check", label="not cross-model")
        self.review("security", "security-reviewer", "yes")
        self.finish()

    def test_unlisted_project_agents_are_notes(self):
        self.write(".codex/agents/custom.toml", "project specific")
        self.write(".claude/agents/custom.md", "project specific")
        output = self.start()
        self.assertIn("Note", output)
        self.assertIn("custom.toml", output)
        self.assertIn("custom.md", output)

    def test_manifest_and_report_errors_are_actionable(self):
        manifest = self.root / "team-manifest.json"
        original = manifest.read_bytes()
        manifest.unlink()
        message = self.start(error="team-manifest.json")
        self.assertEqual(len(message.splitlines()), 1)
        self.assertIn(f"{job.launcher_command()} init", message)
        for bad in ("{", "[]", "{}", '{"schema_version":1,"files":{"a":"bad"}}'):
            self.write("team-manifest.json", bad)
            self.assertEqual(len(self.start(error="team-manifest.json").splitlines()), 1)
        manifest.write_bytes(original)
        self.start()
        self.review()
        for bad in ("{", "[]", "null"):
            job.publish(self.root / "docs/team-work/T1/jobs/build/report.json", bad.encode(), replace=True)
            text = self.invoke(["finish", "--task", "T1", "--job", "build"], "report.json")
            self.assertEqual(len(text.splitlines()), 1)
        job.publish(self.root / "docs/team-work/T1/jobs/build/report.json", json.dumps(
            {"task": "T1", "job": "build"} | self.report).encode("utf-8-sig"), replace=True)
        self.invoke(["finish", "--task", "T1", "--job", "build"])

    def test_deleted_owned_file(self):
        self.start(own="src/item.py")
        (self.root / "src/item.py").unlink()
        self.start("check", "verifier", "build", own="src/item.py")
        self.finish("check")
        self.finish()

    def test_tool_leftovers_do_not_stale_review(self):
        self.start()
        self.start("check", "verifier", "build")
        self.write("src/__pycache__/item.pyc", "cache")
        self.write("src/lib/__pycache__/other.pyc", "cache")
        self.write(".pytest_cache/v/cache", "cache")
        self.finish("check")
        self.write("src/.mypy_cache/new", "cache")
        self.finish()

    def test_lock_wait_and_release(self):
        with job.lock(self.root):
            self.start(error="Try again")
        self.start()
        ready = threading.Event()
        def hold():
            with job.lock(self.root):
                ready.set()
                time.sleep(0.1)
        thread = threading.Thread(target=hold)
        thread.start()
        self.assertTrue(ready.wait(1))
        self.start("next")
        thread.join()

    def test_exit_survives_busy_lock(self):
        held = job.lock(self.root)
        def run(command, **options):
            result = self.fake_cli(command, **options)
            if "exec" in command:
                held.__enter__()
                self.addCleanup(held.__exit__, None, None, None)
            return result
        with patch.object(job.subprocess, "run", side_effect=run):
            self.start()
        self.assertEqual(job.load(job.folder(self.root, "T1", "build") / "exit.json")["exit"], 0)

    def test_automatic_report_and_lock_ignore(self):
        self.start()
        self.assertIn("docs/team-work/.jobs.lock", (ROOT / ".gitignore").read_text())
        self.assertEqual(job.load(job.folder(self.root, "T1", "build") / "report.json"),
                         {"task": "T1", "job": "build"} | self.report)
        self.start("check", "verifier", "build")
        for name in ("check", "build"):
            self.invoke(["finish", "--task", "T1", "--job", name])

    def test_build_docs_review_correct_report_finish(self):
        self.during_job = lambda: self.write("src/item.py", "value = 2")
        self.start()
        self.write("docs/PROJECT-STATUS.md", "Awaiting review")
        self.write("docs/team-work/HANDOFF.md", "Review the build")
        brief = "docs/team-work/T1/CHECK.md"
        self.write(brief, "Check src/item.py. not cross-model")
        self.output = json.dumps(self.report | {"task": "T1", "job": "check",
                                                "skills": ["team-governance", "engineering-quality"]}).encode()
        self.start("check", "verifier", "build", brief=brief)
        self.finish("check", error="missing required skills")
        corrected = "docs/team-work/T1/corrected.json"
        self.write(corrected, json.dumps({"task": "T1", "job": "check"} | self.report))
        with patch.object(job, "snapshot", wraps=job.snapshot) as snapshots:
            self.invoke(["finish", "--task", "T1", "--job", "check", "--report", corrected])
            self.finish()
            self.assertEqual([call.args[1:] for call in snapshots.call_args_list], [(["src"],), (["src"],)])
        self.assertEqual((job.folder(self.root, "T1", "check") / "report.json").read_bytes(), self.output)
        self.assertTrue((job.folder(self.root, "T1", "build") / "complete.json").is_file())

    def test_fenced_json_saved_clean(self):
        self.output = b"  ```json\r\n" + json.dumps(self.report).encode() + b"\r\n```\r\n"
        self.start()
        self.assertEqual(job.load(job.folder(self.root, "T1", "build") / "report.json"), self.report)

    def test_l1_git_monitor_is_disabled_and_git_changes_stop_the_job(self):
        run_local(["git", "add", "--", "src/item.py"], cwd=self.root, check=True)
        marker = self.root / ".git/monitor-ran"
        monitor = self.write(".git/test-monitor", "#!/bin/sh\necho called > .git/monitor-ran\n")
        monitor.chmod(0o755)

        def during():
            with (self.root / ".git/config").open("a", encoding="utf-8") as config:
                config.write("\n[core]\n\tfsmonitor = .git/test-monitor\n")
            self.write(".git/hooks/pre-commit", "fixture")
            self.write(".git/info/exclude", "ignored.txt\n")

        self.during_job = during
        try:
            self.start(error="Changes outside owned paths")
        finally:
            self.assertFalse(marker.exists())
        self.assertEqual(job.load(self.root / "docs/team-work/T1/jobs/build/exit.json")["outside"],
                         [".git/config", ".git/hooks", ".git/hooks/pre-commit", ".git/info/exclude"])
        self.start("next", error="is stopped")
        self.assertEqual(memory.tracked_document_errors(self.root), [])
        self.assertFalse(marker.exists())

    def test_f1_verifier_records_review_with_tool_cache_ignores(self):
        self.start()
        def during():
            for folder in (".pytest_cache", "pkg/.mypy_cache", ".ruff_cache"):
                self.write(folder + "/.gitignore", "*\n")
        self.during_job = during
        self.review()
        directory = job.folder(self.root, "T1", "check")
        self.assertEqual(job.load(directory / "exit.json")["outside"], [])
        self.assertEqual(job.load(directory / "review.json")["verdict"], "pass")
        self.finish()

    def test_l2_new_and_changed_self_ignoring_files_stop_the_job(self):
        self.write("dist/.gitignore", "old\n")
        self.write(".pytest_cache/.gitignore", "old\n")
        run_local(["git", "add", "-f", "--", ".pytest_cache/.gitignore"], cwd=self.root, check=True)
        def during():
            self.write("hidden/.gitignore", "*\n")
            self.write("hidden/output.txt", "ignored")
            self.write("dist/.gitignore", "*\n")
            self.write("vendor/package/.gitignore", "*\n")
            self.write(".venv/.gitignore", "*\n")
            self.write("pkg/node_modules/lib/.gitignore", "*\n")
            self.write(".other_cache/.gitignore", "*\n")
            self.write(".pytest_cache/.gitignore", "*\n")
            self.write(".pytest_cache/sub/.gitignore", "*\n")
            self.write(".ruff_cache/.gitignore", "visible\n")
        self.during_job = during
        self.start(error="Changes outside owned paths")
        self.assertEqual(job.load(self.root / "docs/team-work/T1/jobs/build/exit.json")["outside"],
                         [".other_cache/.gitignore", ".pytest_cache/.gitignore", ".pytest_cache/sub/.gitignore",
                          ".ruff_cache/.gitignore", "dist/.gitignore", "hidden/.gitignore", "vendor/package/.gitignore"])
        self.start("next", error="is stopped")

    def test_git_snapshot_and_ignored_build_output(self):
        self.write("dist/tracked.txt", "tracked")
        run_local(["git", "add", "-f", "--", "dist/tracked.txt"], cwd=self.root, check=True)
        self.write("node_modules/lib/file", "dependency")
        self.write("src/vendor/pkg/file", "dependency")
        self.write("src/untracked.txt", "visible")
        def build():
            self.write("dist/bundle.js", "ignored")
            self.write("node_modules/lib/file", "updated")
        self.during_job = build
        self.start()
        files = job.snapshot(self.root)
        self.assertIn("dist/tracked.txt", files)
        self.assertIn("src/untracked.txt", files)
        self.assertFalse({"dist/bundle.js", "node_modules/lib/file", "src/vendor/pkg/file"} & files.keys())
        self.review()
        self.finish()
        self.during_job = lambda: self.write("dist/tracked.txt", "changed")
        self.start("next", error="dist/tracked.txt")

    def test_snapshot_skips_linked_folders(self):
        self.write("elsewhere/pkg/file", "do not hash")
        self.write("second/file", "do not hash")
        link = self.root / "src/linked"
        make_link(link, self.root / "elsewhere")
        self.assertNotIn("src/linked/pkg/file", job.snapshot(self.root))
        before = job.snapshot(self.root, ["src"])
        self.assertNotIn("src/linked/pkg/file", before)
        self.assertIn("elsewhere", before["src/linked"])
        self.start(own="src/linked", error="Linked path")
        link.rmdir() if os.name == "nt" else link.unlink()
        make_link(link, self.root / "second")
        self.assertNotEqual(job.snapshot(self.root, ["src"]), before)

    def test_ignored_settings_always_outside_even_under_owned_paths(self):
        self.write(".gitignore", ".env\n.env.*\n.claude/settings*.json\n")
        env = self.write(".env", "fixture")
        self.write("src/.env.local", "fixture")
        settings = self.write(".claude/settings.local.json", "old")
        deleted = self.write(".claude/settings.extra.json", "old")
        def change():
            timestamp = env.stat().st_mtime_ns + 2_000_000_000
            os.utime(env, ns=(timestamp, timestamp))
            (self.root / "src/.env.local").unlink()
            self.write(".claude/settings.json", "new")
            previous = settings.stat().st_mtime_ns
            settings.write_text("new")
            os.utime(settings, ns=(previous, previous))
            deleted.unlink()
        self.during_job = change
        self.start(error="outside")
        expected = [".env", "src/.env.local", ".claude/settings.local.json", ".claude/settings.json",
                    ".claude/settings.extra.json"]
        self.assertEqual(job.load(job.folder(self.root, "T1", "build") / "exit.json")["outside"], sorted(expected))
        self.finish(error=".claude/settings.local.json")

    def test_snapshot_never_opens_environment_files(self):
        self.write(".gitignore", ".env\n")
        paths = [self.write(name, "fixture") for name in (".env", "src/.env", "src/.env.test")]
        original = Path.open
        def guard(path, *args, **kwargs):
            self.assertNotIn(path, paths)
            return original(path, *args, **kwargs)
        with patch.object(Path, "open", guard):
            files = job.snapshot(self.root)
            for path in paths:
                self.assertEqual(files[path.relative_to(self.root).as_posix()], path.stat().st_mtime_ns)
            self.assertIn("src/.env", job.snapshot(self.root, ["src"]))
            self.start(brief=".env", error="environment file")
            self.files[".env"] = "0" * 64
            self.write("team-manifest.json", json.dumps({"schema_version": 1, "files": self.files}))
            self.start(error="environment files out of the manifest")

    def test_init_warns_for_existing_memory_and_ignores(self):
        target = self.root / "existing"
        claude = self.write("existing/CLAUDE.md", "one\ntwo\nthree\n")
        ignores = self.write("existing/.gitignore", "*.pyc\n")
        self.write("existing/memory-limits.json", json.dumps({"warning_percent": 80, "limits": {"CLAUDE.md": [2, 8]}}))
        original = [p.read_bytes() for p in (claude, ignores)]
        output = self.invoke(["init", "--root", str(target)])
        self.assertIn("CLAUDE.md: 3 lines exceeds 2", output)
        self.assertIn("bytes exceeds 8", output)
        self.assertIn("sensitive", output)
        self.assertIn("docs/team-work/.jobs.lock", output)
        self.assertIn("docs/team-work/*/jobs/", output)
        self.assertIn("__pycache__/", output)
        self.assertEqual([p.read_bytes() for p in (claude, ignores)], original)

    def test_website_release_check_and_job_privacy(self):
        guide = (ROOT / "docs/GUIDE.md").read_text(encoding="utf-8")
        closing = (ROOT / "docs/team-work/README.md").read_text(encoding="utf-8").split("## Completion gate")[1]
        for path in (".claude", ".codex", ".agents", "docs", "scripts/job.py", "team-manifest.json",
                     "memory-limits.json"):
            self.assertIn("`" + path + "`", guide)
            self.assertIn(path, closing)
        self.assertIn("never be uploaded to or served by a website", guide)
        self.assertIn("docs/team-work/*/jobs/", guide)

    def test_init_external_references_and_job_files(self):
        target = self.root / "fresh"
        target.mkdir()
        output = self.invoke(["init", "--root", str(target)])
        self.assertNotIn("WARNING", output)
        self.assertIn("docs/team-work/*/jobs/", (target / ".gitignore").read_text())
        for name in ("docs/team-work/.jobs.lock", "docs/team-work/T1/jobs/build/report.json",
                     "docs/team-work/T1/jobs/build/job.json", "scripts/__pycache__/job.pyc"):
            result = run_local(["git", "check-ignore", "--", name], cwd=target, capture_output=True)
            self.assertEqual(result.returncode, 0, name)
        for name, references in (("AGENTS.md", ["SYNCHRONIZATION", "EXISTING-PROJECT-AUDIT"]),
                                 ("docs/team-work/README.md", ["GUIDE", "SYNCHRONIZATION",
                                                              "EXISTING-PROJECT-AUDIT", "INSTALLED-CHECK",
                                                              "team-work/AUDIT-MIGRATION-TEMPLATE"])):
            lines = (target / name).read_text(encoding="utf-8").splitlines()
            for ref in references:
                matches = [line for line in lines if f"docs/{ref}.md" in line]
                self.assertTrue(matches and all("Blueprint folder" in line for line in matches), ref)
                self.assertTrue((ROOT / f"docs/{ref}.md").is_file())
                self.assertFalse((target / f"docs/{ref}.md").exists())

    def test_init_copies_only_needed_files_and_preserves_existing(self):
        target = self.root / "adopted"
        target.mkdir()
        self.write("adopted/AGENTS.md", "custom")
        self.write("adopted/.gitignore", "custom")
        output = self.invoke(["init", "--root", str(target)])
        self.assertIn("AGENTS.md", output)
        self.assertIn(".gitignore", output)
        self.assertEqual((target / "AGENTS.md").read_text(), "custom")
        self.assertEqual((target / ".gitignore").read_text(), "custom")
        self.assertFalse((target / "tests").exists())
        self.assertFalse((target / "docs/team-work/ATB-003").exists())
        manifest = target / "team-manifest.json"
        original = manifest.read_bytes()
        self.assertNotIn("AGENTS.md", json.loads(original)["files"])
        with self.assertRaisesRegex(ValueError, "Use the Builder row"):
            job.installed.team(target, manifest)
        self.invoke(["init", "--root", str(target)])
        self.assertEqual(manifest.read_bytes(), original)
        self.assertFalse(self.calls)

    def test_clean_init_and_adopted_checks(self):
        target = self.root / "fresh"
        target.mkdir()
        output = self.invoke(["init", "--root", str(target)])
        manifest = target / "team-manifest.json"
        self.assertEqual(len(job.installed.team(target, manifest)), 12)
        self.assertIn("docs/team-work/.jobs.lock", (target / ".gitignore").read_text())
        self.assertNotIn("ATB-003", (target / "docs/PROJECT-STATUS.md").read_text())
        self.assertFalse((target / "tests").exists())
        files = {p.relative_to(target).as_posix() for p in target.rglob("*") if p.is_file()}
        self.assertEqual(len(files), 39, sorted(files))
        self.assertEqual({name for name in files if name.startswith("scripts/")}, {"scripts/job.py"})
        self.assertEqual(set(re.findall(r"^Created: (.+)$", output, re.M)), files)
        self.assertEqual({name for name in files if name.startswith("docs/")}, {
            "docs/PROJECT-STATUS.md", "docs/PROJECT-POLICY.md", "docs/EXECUTION-CHECKLIST.md",
            "docs/KNOWLEDGE-INDEX.md", "docs/MEMORY-POLICY.md", "docs/DECISIONS.md",
            "docs/team-work/README.md", "docs/team-work/LESSONS.md", "docs/team-work/HANDOFF.md"})
        defaults = {"team-governance", "living-documentation", "engineering-quality",
                    "security-privacy-review", "independent-verification", "blueprint-audit"}
        for folder in (".agents", ".claude"):
            self.assertEqual({p.parent.name for p in (target / folder / "skills").glob("*/SKILL.md")}, defaults)
        index = (target / "docs/KNOWLEDGE-INDEX.md").read_text(encoding="utf-8")
        self.assertIn("PROJECT-STATUS.md", index)
        self.assertIn("Blueprint folder", index)
        for path in target.rglob("*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                self.assertTrue((path.parent / link.split("#")[0]).is_file(), (path, link))
        self.assertEqual(memory.check(target), [])
        self.assertFalse(self.calls)

    def test_init_optional_skills(self):
        target = self.root / "optional"
        target.mkdir()
        self.invoke(["init", "--root", str(target), "--skill", "missing"], "missing")
        self.assertFalse(list(target.iterdir()))
        extra = ["living-documentation", "ui-accessibility-review", "repository-care"]
        self.invoke(["init", "--root", str(target), *(part for name in extra for part in ("--skill", name))])
        job.installed.team(target, target / "team-manifest.json", extra)
        self.assertFalse((target / ".agents/skills/existing-project-audit").exists())

    def test_init_restores_missing_manifest_without_approving_edits(self):
        target = self.root / "adopted"
        target.mkdir()
        self.invoke(["init", "--root", str(target)])
        manifest = target / "team-manifest.json"
        manifest.unlink()
        self.write("adopted/AGENTS.md", "owner edits")
        self.invoke(["init", "--root", str(target)])
        self.assertNotIn("AGENTS.md", job.load(manifest)["files"])
        with self.assertRaisesRegex(ValueError, "Use the Builder row"):
            job.installed.team(target, manifest)

    def test_approved_hand_edits_need_merge_even_after_repeat_update(self):
        target = self.root / "fresh"
        target.mkdir()
        self.invoke(["init", "--root", str(target)])
        manifest = target / "team-manifest.json"
        data = job.load(manifest)
        names = ("scripts/job.py", ".agents/skills/team-governance/SKILL.md",
                 ".claude/agents/team-builder.md", ".codex/agents/team-builder.toml",
                 "docs/PROJECT-POLICY.md")
        edits = {}
        for name in names:
            path = target / name
            edits[name] = path.read_bytes().replace(b"MODEL_ID_REQUIRED", b"custom-model") + b"\n# local\n"
            path.write_bytes(edits[name])
            data["files"][name] = hashlib.sha256(edits[name]).hexdigest()
        manifest.write_text(json.dumps(data))
        before = manifest.read_bytes()
        for flags in (["--preview"], [], []):
            with self.subTest(flags=flags):
                output = self.invoke(["update", "--root", str(target), *flags])
                for name, content in edits.items():
                    self.assertIn("Merge by hand: " + name, output)
                    self.assertEqual((target / name).read_bytes(), content)
                self.assertEqual(manifest.read_bytes(), before)
        self.assertEqual(job.installed.check(target, manifest), [])

    def test_legacy_approval_does_not_establish_shipped_content(self):
        names = ("scripts/job.py", ".claude/agents/team-builder.md", ".codex/agents/team-builder.toml")
        for name in names:
            path = self.root / name
            self.approve(name, (path.read_bytes() if path.exists() else b"") + b"\n# local\n")
        manifest = self.root / "team-manifest.json"
        before = manifest.read_bytes()
        matching = ".claude/agents/team-manager.md"
        template = (ROOT / "templates/claude/agents/team-manager.md").read_bytes()
        for flags in (["--preview"], [], []):
            with self.subTest(flags=flags):
                output = self.invoke(["update", "--root", str(self.root), *flags])
                if flags:
                    self.assertEqual(manifest.read_bytes(), before)
                    self.assertIn("Would record", output)
                else:
                    self.assertEqual(job.load(manifest)["shipped"][matching], hashlib.sha256(template).hexdigest())
                    self.assertEqual(job.load(manifest)["files"], self.files)
                for name in names:
                    self.assertIn("Merge by hand: " + name, output)
                    self.assertTrue((self.root / name).read_bytes().endswith(b"# local\n"))
                    self.assertNotIn(name, job.load(manifest).get("shipped", {}))

    def test_init_records_shipped_hashes_and_rejects_bad_baselines(self):
        target = self.root / "fresh"
        target.mkdir()
        self.invoke(["init", "--root", str(target)])
        manifest = target / "team-manifest.json"
        data = job.load(manifest)
        self.assertEqual(data["shipped"], data["files"])
        for bad in (None, [], {"scripts/job.py": "bad"}, {"unknown": "0" * 64}):
            with self.subTest(bad=bad):
                manifest.write_text(json.dumps(data | {"shipped": bad}))
                self.invoke(["update", "--root", str(target)], "shipped")
                with self.assertRaisesRegex(ValueError, "shipped"):
                    job.installed.check(target, manifest)

    def test_upgrade_guide_orders_review_job_update_and_checks(self):
        guide = (ROOT / "docs/ADOPTION.md").read_text(encoding="utf-8")
        update = guide.split("## Update an installed project")[1].split("\n## ")[0]
        self.assertNotIn("run the printed `init` command", update)
        no_manual_hashes = "No one needs to type or paste a hash."
        self.assertNotRegex(update.replace(no_manual_hashes, ""),
                            r"(?i)\b(?:add|enter|type|paste|copy|insert|write)\b[^.\n]*\bhash(?:es)?\b")
        steps = ["reviewed Blueprint revision the owner approved", "## Update an installed project",
                 "Finish every review", "then finish the job it reviewed",
                 "1. Stop all launchers", "Preserve a recoverable backup",
                 "move those `docs/team-work/*/jobs` folders", "carry unresolved findings forward",
                 "2. With owner approval", "Check `git rev-parse HEAD` against the approved revision",
                 "scripts/sync-team.py --check",
                 'python -I -S -B "<Blueprint folder>/scripts/setup.py" update --root "C:\\Projects\\MyProject" --preview\n',
                 no_manual_hashes, "3. Review the plan with the owner",
                 "Get separate approval for each hand merge", "4. Apply the reviewed plan",
                 "After approval, apply the same plan",
                 'python -I -S -B "<Blueprint folder>/scripts/setup.py" update --root "C:\\Projects\\MyProject"\n',
                 "After reviewing a hand merge", "--record-merge scripts/job.py --preview",
                 "--record-merge scripts/job.py\n", "After the update and any approved merges",
                 'python -I -S -B "<Blueprint folder>/scripts/setup.py" check-installed --root . --manifest team-manifest.json',
                 'python -I -S -B "<Blueprint folder>/scripts/setup.py" check-memory', "commit"]
        for step in steps:
            self.assertIn(step, guide)
            guide = guide.split(step, 1)[1]

    def test_upgrade_guide_reinstalls_an_enabled_launcher_before_the_preview(self):
        guide = (ROOT / "docs/ADOPTION.md").read_text(encoding="utf-8")
        update = guide.split("## Update an installed project")[1]
        for step in ["1. Stop all launchers", "2. With owner approval", "`LAUNCHER: ON` first reinstalls the launcher",
                     "scripts/sync-team.py --install-launcher", "checks the printed commit against the approved revision",
                     'update --root "C:\\Projects\\MyProject" --preview\n', "3. Review the plan", "4. Apply the reviewed plan"]:
            self.assertIn(step, update)
            update = update.split(step, 1)[1]
        optional = guide.split("## Optional: the job launcher")[1].split("\n## ")[0]
        for step in ["With owner approval", "close launchers on **all** projects", "scripts/sync-team.py --install-launcher",
                     "Stop if the installer prints a different commit"]:
            self.assertIn(step, optional)
            optional = optional.split(step, 1)[1]

    def test_update_requires_owner_approval_for_unlisted_role_skills(self):
        target = self.root / "older"
        target.mkdir()
        setup = ["init", "--root", str(target)]
        manifest = target / "team-manifest.json"
        names = [f"{folder}/skills/living-documentation/SKILL.md" for folder in (".agents", ".claude")]
        launcher = target / "scripts/job.py"
        save = job.save

        def older_install(path, data):
            # A fresh init passes the same dictionary for both lists.
            data["shipped"] = data["shipped"].copy()
            for name in names:
                (target / name).unlink()
                del data["files"][name], data["shipped"][name]
            launcher.write_bytes(b"old launcher")
            data["files"]["scripts/job.py"] = data["shipped"]["scripts/job.py"] = hashlib.sha256(b"old launcher").hexdigest()
            save(path, data)

        with patch.object(job, "save", older_install):
            self.invoke(setup)
        mixed = self.root / "edited"
        shutil.copytree(target, mixed)
        before = manifest.read_bytes()
        update = ["update", "--root", str(target)]

        def snapshot(project=target):
            return {path: path.read_bytes() if path.is_file() else None
                    for folder in (project, Path(os.environ["AGENTIC_TEAM_LEDGER"]))
                    for path in folder.rglob("*")}

        def assert_unchanged(project):
            current = snapshot(project)
            changed = [path.name for path in original.keys() | current.keys()
                       if path not in original or path not in current or original[path] != current[path]]
            self.assertEqual(changed, [])

        unreviewed = self.root / "unreviewed"
        shutil.copytree(target, unreviewed)
        original = snapshot(unreviewed)
        with self.subTest(stage="plain update before preview"):
            with patch.object(sys, "stdin", io.StringIO("")):
                self.invoke(["update", "--root", str(unreviewed)], error="STOP:")
            assert_unchanged(unreviewed)
        original = snapshot(target)
        output = self.invoke(update + ["--preview"])
        self.assertIn("team-manifest.json", output)
        self.assertEqual(manifest.read_bytes(), before)
        self.assertEqual(launcher.read_bytes(), b"old launcher")
        assert_unchanged(target)
        for name in names:
            lines = [line.lower() for line in output.splitlines() if name in line]
            self.assertTrue(any("create" in line for line in lines), output)
            self.assertTrue(any(re.search(r"record|hash|manifest", line) for line in lines), output)
            self.assertFalse((target / name).exists())
        with patch.object(sys, "stdin", io.StringIO("")):
            self.invoke(update, error="STOP:")
        assert_unchanged(target)
        with patch.object(sys, "stdin", io.StringIO("yes\n")):
            self.invoke(update)
        self.assertEqual(launcher.read_bytes(), (ROOT / "scripts/project-stub.py").read_bytes())
        for name in names:
            digest = hashlib.sha256((target / name).read_bytes()).hexdigest()
            self.assertEqual(job.load(manifest)["files"][name], digest)
            self.assertEqual(job.load(manifest)["shipped"][name], digest)
        self.assertEqual(len(job.installed.team(target, manifest)), 12)
        self.assertEqual(memory.check(target), [])

        # A different copy at an unlisted path needs a separate, explicit hand merge.
        target = mixed
        manifest = target / "team-manifest.json"
        update = ["update", "--root", str(target)]
        edited = target / names[0]
        edited.write_bytes(b"Owner's version\r\n")
        original = snapshot(target)
        output = self.invoke(update + ["--preview"])
        self.assertTrue(any(names[0] in line and "merge by hand" in line.lower()
                            for line in output.splitlines()), output)
        assert_unchanged(target)
        with patch.object(sys, "stdin", io.StringIO("yes\n")):
            self.invoke(update)
        self.assertEqual(edited.read_bytes(), b"Owner's version\r\n")
        self.assertNotIn(names[0], job.load(manifest)["files"])
        self.assertNotIn(names[0], job.load(manifest)["shipped"])
        self.assertIn(names[1], job.load(manifest)["files"])

    def test_update_preview_merge_and_repeat(self):
        target = self.root / "fresh"
        target.mkdir()
        self.invoke(["init", "--root", str(target)])
        manifest = target / "team-manifest.json"
        data = job.load(manifest)
        old = {"scripts/job.py": b"old launcher", "scripts/check-memory.py": b"old checker",
               ".agents/skills/team-governance/SKILL.md": b"old governance",
               "docs/PROJECT-POLICY.md": b"custom policy", "docs/team-work/README.md": b"custom route",
               "docs/PROJECT-STATUS.md": b"private", "AGENTS.md": b"merged owner instructions",
               "CLAUDE.md": b"custom", "scripts/private.py": b"project tool"}
        for name, content in old.items():
            (target / name).write_bytes(content)
            data["files"][name] = hashlib.sha256(content).hexdigest()
        for name in ("scripts/job.py", "scripts/check-memory.py", ".agents/skills/team-governance/SKILL.md"):
            data["shipped"][name] = data["files"][name]
        manifest.write_text(json.dumps(data))
        (target / "scripts/check-memory.py").write_bytes(b"unapproved edits")
        args = ["update", "--root", str(target)]
        def files():
            return {p.relative_to(target).as_posix(): p.read_bytes() for p in target.rglob("*") if p.is_file()}
        before = files()
        output = self.invoke(args + ["--preview"])
        self.assertEqual(files(), before)
        self.assertIn("scripts/job.py", output)
        self.assertIn("Merge by hand", output)
        self.assertIn("scripts/check-memory.py", output)
        output = self.invoke(args)
        self.assertIn("Merge by hand", output)
        self.assertIn("scripts/check-memory.py", output)
        self.assertIn("docs/team-work/README.md", output)
        expected = before.copy()
        for name, source in (("scripts/job.py", "scripts/project-stub.py"),
                             (".agents/skills/team-governance/SKILL.md", "templates/codex/skills/team-governance/SKILL.md")):
            expected[name] = (ROOT / source).read_bytes()
            data["files"][name] = hashlib.sha256(expected[name]).hexdigest()
            data["shipped"][name] = data["files"][name]
        expected["team-manifest.json"] = manifest.read_bytes()
        expected["docs/team-work/.jobs.lock"] = b""
        self.assertEqual(files(), expected)
        self.assertEqual(job.load(manifest), data)
        self.invoke(args)
        self.assertEqual(files(), expected)

    def test_update_keeps_exact_models_and_skips_missing_and_unlisted(self):
        args = ["update", "--root", str(self.root)]
        names = [".claude/agents/team-builder.md", ".codex/agents/team-builder.toml"]
        originals = {name: (self.root / name).read_bytes() for name in names}
        for name in names:
            self.approve(name, originals[name].replace(b"Never commit", b"Old wording"))
        manifest = self.root / "team-manifest.json"
        data = job.load(manifest)
        data["shipped"] = {name: hashlib.sha256((self.root / name).read_bytes().replace(
            b"test-model", b"MODEL_ID_REQUIRED")).hexdigest() for name in names}
        manifest.write_text(json.dumps(data))
        missing = ".claude/skills/team-governance/SKILL.md"
        (self.root / missing).unlink()
        self.write("scripts/job.py", "unlisted")
        output = self.invoke(args)
        self.assertIn(missing, output)
        self.assertFalse((self.root / missing).exists())
        self.assertEqual((self.root / "scripts/job.py").read_text(), "unlisted")
        self.assertEqual({name: (self.root / name).read_bytes() for name in names}, originals)
        for name in names:
            shipped = originals[name].replace(b"test-model", b"MODEL_ID_REQUIRED")
            self.assertEqual(job.load(manifest)["shipped"][name], hashlib.sha256(shipped).hexdigest())
            self.assertEqual(job.load(manifest)["files"][name], hashlib.sha256(originals[name]).hexdigest())
        self.assertEqual(job.installed.check(self.root, self.root / "team-manifest.json"), ["Missing: " + missing])

    def test_interrupted_update_resumes_with_model_and_preserves_edits(self):
        role = ".claude/agents/team-builder.md"
        original = (self.root / role).read_bytes()
        self.approve(role, original.replace(b"Never commit", b"Old text"))
        self.approve("scripts/job.py", b"old")
        self.approve("scripts/check-memory.py", b"old")
        manifest = self.root / "team-manifest.json"
        data = job.load(manifest)
        data["shipped"] = {name: hashlib.sha256((self.root / name).read_bytes().replace(
            b"test-model", b"MODEL_ID_REQUIRED")).hexdigest() for name in (role, "scripts/job.py", "scripts/check-memory.py")}
        manifest.write_text(json.dumps(data))
        args = ["update", "--root", str(self.root)]
        replace = job.replace_approved

        def interrupt(root, name, digest, content):
            replace(root, name, digest, content)
            if name == role:
                raise OSError("interrupted")

        with patch.object(job, "replace_approved", side_effect=interrupt):
            self.invoke(args, "interrupted")
        self.assertEqual((self.root / role).read_bytes(), original)
        self.write("scripts/check-memory.py", b"new local work")
        before = manifest.read_bytes()
        with self.assertRaisesRegex(ValueError, "Interrupted update") as exc:
            job.installed.check(self.root, manifest)
        command = f'{job.launcher_command()} update --root "{self.root}"'
        self.assertIn(command, str(exc.exception))
        self.assertIn(command, self.invoke(args + ["--record-merge", role], "interrupted update"))
        preview = self.invoke(args + ["--preview"])
        self.assertNotIn("Merge by hand: " + role, preview)
        self.assertNotIn("Merge by hand: scripts/job.py", preview)
        self.assertEqual(manifest.read_bytes(), before)
        self.write(role, original.replace(b"test-model", b"unapproved-model"))
        self.assertIn("Merge by hand: " + role, self.invoke(args + ["--preview"]))
        self.write(role, original)
        output = self.invoke(args)
        self.assertIn("Merge by hand: scripts/check-memory.py", output)
        self.assertEqual((self.root / "scripts/check-memory.py").read_bytes(), b"new local work")
        self.assertEqual(job.installed.check(self.root, manifest), ["Drift: scripts/check-memory.py"])
        self.assertEqual(job.load(manifest)["shipped"][role],
                         hashlib.sha256(original.replace(b"test-model", b"MODEL_ID_REQUIRED")).hexdigest())
        after = manifest.read_bytes()
        self.invoke(args)
        self.assertEqual(manifest.read_bytes(), after)

    def test_update_retries_after_a_second_interruption(self):
        names = ["scripts/job.py", "scripts/check-memory.py"]
        for name in names:
            self.approve(name, b"old")
        manifest = self.root / "team-manifest.json"
        data = job.load(manifest)
        data["shipped"] = {name: self.files[name] for name in names}
        manifest.write_text(json.dumps(data))
        args = ["update", "--root", str(self.root)]
        replace = job.replace_approved

        def stop_after_file(root, name, digest, content):
            replace(root, name, digest, content)
            if name in names:
                raise OSError("stopped after " + name)

        with patch.object(job, "replace_approved", side_effect=stop_after_file):
            for name in names:
                self.invoke(args, "stopped after " + name)
        self.assertNotIn("Merge by hand", self.invoke(args))
        self.assertEqual(job.installed.check(self.root, manifest), [])
        self.assertNotIn("pending", job.load(manifest))
        for name in names:
            self.assertEqual((self.root / name).read_bytes(), (ROOT / "scripts/project-stub.py").read_bytes())

    def test_invalid_pending_hashes_stop_before_writes(self):
        self.approve("scripts/job.py", b"old")
        manifest = self.root / "team-manifest.json"
        data = job.load(manifest)
        for pending in (None, [], {"scripts/job.py": ["bad"]}, {"unknown": ["0" * 64] * 2}):
            with self.subTest(pending=pending):
                manifest.write_text(json.dumps(data | {"pending": pending}))
                before = manifest.read_bytes()
                self.invoke(["update", "--root", str(self.root)], "pending")
                self.assertEqual(manifest.read_bytes(), before)
                self.assertEqual((self.root / "scripts/job.py").read_bytes(), b"old")

    def test_record_merge_only_updates_named_hashes_and_detects_next_release(self):
        name = "scripts/job.py"
        self.approve(name, b"old")
        self.approve("scripts/check-memory.py", b"other")
        path = self.write(name, b"my reviewed merge")
        manifest = self.root / "team-manifest.json"
        data = job.load(manifest)
        data["shipped"] = data["files"].copy()
        manifest.write_text(json.dumps(data))
        args = ["update", "--root", str(self.root)]
        record = args + ["--record-merge", name]
        before = manifest.read_bytes()
        self.assertIn(name, self.invoke(record + ["--preview"]))
        self.invoke(record + ["--record-merge", "src/item.py"], "managed")
        self.assertEqual(manifest.read_bytes(), before)
        self.invoke(record)
        self.assertEqual(path.read_bytes(), b"my reviewed merge")
        data["files"][name] = hashlib.sha256(path.read_bytes()).hexdigest()
        data["shipped"][name] = hashlib.sha256((ROOT / "scripts/project-stub.py").read_bytes()).hexdigest()
        self.assertEqual(job.load(manifest), data)
        newer = self.write("new-version", b"next version")
        with patch.object(job, "blueprint_files", return_value={name: newer}):
            self.assertIn("Merge by hand: " + name, self.invoke(args))
            self.assertEqual(path.read_bytes(), b"my reviewed merge")
        self.write(name, newer.read_bytes())
        with patch.object(job, "blueprint_files", return_value={name: newer}):
            self.invoke(record)
        self.assertIn("Updating: " + name, self.invoke(args))
        self.assertEqual(path.read_bytes(), (ROOT / "scripts/project-stub.py").read_bytes())

    def test_update_rechecks_bytes_before_replacement(self):
        name = "scripts/job.py"
        self.approve(name, b"old")
        self.write("team-manifest.json", json.dumps({"schema_version": 1, "files": self.files,
                                                     "shipped": {name: self.files[name]}}))
        before = (self.root / "team-manifest.json").read_bytes()
        replace = job.replace_approved

        def edit_during_update(root, filename, digest, content):
            self.write(name, b"new local work")
            replace(root, filename, digest, content)

        with patch.object(job, "replace_approved", side_effect=edit_during_update):
            self.invoke(["update", "--root", str(self.root)], "File changed during update")
        self.assertEqual((self.root / name).read_bytes(), b"new local work")
        self.assertEqual((self.root / "team-manifest.json").read_bytes(), before)
        self.assertEqual(list((self.root / "scripts").iterdir()), [self.root / name])

    def test_update_preflight_invalid_manifest_and_link(self):
        args = ["update", "--root", str(self.root)]
        self.approve("scripts/job.py", b"old")
        manifest = self.root / "team-manifest.json"
        original = manifest.read_bytes()
        linked = self.root / ".claude/agents/team-manager.md"
        symlink = Path.is_symlink
        with patch.object(Path, "is_symlink", lambda p: p == linked or symlink(p)):
            self.invoke(args, "project-relative")
        self.assertEqual(manifest.read_bytes(), original)
        self.write("team-manifest.json", "{}")
        self.invoke(args, "version 1")
        manifest.unlink()
        self.invoke(args, "Missing team-manifest")
        self.assertEqual((self.root / "scripts/job.py").read_bytes(), b"old")

    def test_failed_launch_releases_paths(self):
        self.write("docs/team-work/README.md", self.guide.replace("single-app", "blended")
                   .replace("Builder | Codex", "Builder | Claude"))
        def fail_launch(command, **options):
            if Path(command[0]).stem == "git":
                return self.fake_cli(command, **options)
            raise FileNotFoundError("CLI unavailable")
        with patch.object(job.subprocess, "run", side_effect=fail_launch):
            self.start(tool="claude", error="CLI unavailable")
        directory = job.folder(self.root, "T1", "build")
        self.assertIsNone(job.load(directory / "exit.json")["exit"])
        self.start("retry", tool="claude")

    def test_review_rechecks_security_route_at_finish(self):
        self.write("docs/team-work/README.md", self.guide.replace("Verifier | Codex", "Verifier | Claude"))
        self.start(tool="claude", security="yes")
        self.review(security="yes")
        record = job.folder(self.root, "T1", "check") / "job.json"
        data = job.load(record)
        data["tool"] = "codex"
        job.save(record, data, replace=True)
        self.finish(error="Claude")

    def test_review_cannot_change_outside_files(self):
        self.start()
        self.during_job = lambda: self.write("src-other", "outside")
        self.start("check", "verifier", "build", error="src-other")
        self.finish("check", error="src-other")

    def test_failed_cli_saves_output(self):
        self.exit = 1
        self.output = b"provider error"
        self.start(error="exit code 1")
        directory = job.folder(self.root, "T1", "build")
        self.assertEqual((directory / "report.json").read_bytes(), self.output)
        self.assertEqual(job.load(directory / "exit.json")["exit"], 1)

    def test_security_yes_refuses_codex_for_every_role(self):
        claude_reviews = self.guide.replace("Verifier | Codex", "Verifier | Claude")
        guides = {"single-app": claude_reviews, "fallback off": claude_reviews.replace("FALLBACK: ON", "FALLBACK: OFF"),
                  "blended": claude_reviews.replace("single-app", "blended"),
                  "Claude lead": claude_reviews.replace("LEAD: Codex", "LEAD: Claude")}
        for route, guide in guides.items():
            self.write("docs/team-work/README.md", guide)
            for role in job.installed.ROLES:
                for run in (False, True):
                    with self.subTest(route=route, role=role, run=run):
                        message = self.start("j", role, "build" if role in job.REVIEWERS else None,
                                             security="yes", run=run, error="Use Claude for every role")
                        self.assertIn("Codex lead", message)
        self.assertFalse(self.calls or self.probes)
        self.assertFalse(job.folder(self.root, "T1", "j").exists())

    def test_owner_can_name_another_security_app(self):
        codex = (self.guide.replace("SECURITY APP: Claude", "SECURITY APP: Codex")
                 .replace("Reviewer | Claude", "Reviewer | Codex")
                 .replace("Security builder | Claude | test-model", "Security builder | Codex | test-model"))
        self.assertIn("SECURITY APP: Codex", codex)
        self.write("docs/team-work/README.md", codex)
        message = self.start(tool="claude", security="yes", error="Use Codex for every role")
        self.assertIn("Claude lead", message)
        self.assertFalse(self.calls)
        self.start(security="yes")
        self.assertEqual(Path(self.calls[0][0][0]).stem, "codex")
        # A guide written before the setting existed keeps Claude.
        self.write("docs/team-work/README.md", self.guide.replace("SECURITY APP: Claude\n", ""))
        self.start("old", security="yes", error="Use Claude for every role")
        self.write("docs/team-work/README.md", self.guide.replace("SECURITY APP: Claude", "SECURITY APP: Grok"))
        self.start("bad", error="Set one SECURITY APP")
        self.write("docs/team-work/README.md", self.guide + "\nSECURITY APP: Codex\n")
        self.start("twice", error="Set one SECURITY APP")

    def test_security_architect_and_manager_on_claude(self):
        guide = self.guide.replace("Verifier | Codex", "Verifier | Claude")
        self.write("docs/team-work/README.md", guide)
        self.start("plan", "architect", tool="claude", security="yes", error="Set the architect to Claude")
        self.start("lead", "manager", tool="claude", security="yes", error="needs a Claude lead")
        self.write("docs/team-work/README.md", guide.replace("Architect | Codex", "Architect | Claude"))
        self.start("plan", "architect", tool="claude", security="yes")
        self.write("docs/team-work/README.md", self.guide.replace("Codex", "Claude"))
        self.start("lead", "manager", tool="claude", security="yes")
        self.assertEqual([Path(call[0][0]).stem for call in self.calls], ["claude", "claude"])

    def test_saved_codex_security_job_cannot_finish(self):
        self.write("docs/team-work/README.md", self.guide.replace("Codex", "Claude"))
        self.start("lead", "manager", tool="claude", security="yes")
        record = job.folder(self.root, "T1", "lead") / "job.json"
        job.save(record, job.load(record) | {"tool": "codex"}, replace=True)
        self.finish("lead", error="Use Claude for every role")

    def test_codex_project_settings_stop_launch(self):
        cases = {".codex/config.toml": (
                    '[sandbox_workspace_write]\nwritable_roots=["C:/private-value"]', 'notify=["private-value"]',
                    'sandbox_mode="danger-full-access"', '[mcp_servers.x]\ncommand="private-value"',
                    '[agents.team-builder]\nconfig_file="private-value"', '[features]\nhooks=true',
                    'web_search="live"', 'model=1', 'not toml', 'model="a"\nmodel="b"', b"\xff"),
                 ".codex/hooks.json": ('{"hooks":{"Stop":[{"command":"private-value"}]}}', "{", "[]"),
                 ".codex/rules/x.rules": ('prefix_rule(pattern=["git","push"],decision="allow")', "")}
        for name, contents in cases.items():
            for content in contents:
                self.write(name, content)
                for run in (False, True):
                    with self.subTest(name=name, content=content, run=run):
                        message = self.start(run=run, error="STOP:")
                        self.assertIn(name.split("/")[1].split(".")[0], message)
                        self.assertNotIn("private-value", message)
            (self.root / name).unlink()
        self.assertFalse(self.calls or self.probes)
        self.write(".codex/config.toml", 'model="x"\nmodel_reasoning_effort="high"\n')
        self.write(".codex/hooks.json", "{}")
        self.start()

    def test_codex_reads_parent_settings_up_to_the_git_root(self):
        inner = self.root / "app"
        inner.mkdir()
        self.write(".codex/config.toml", 'notify=["x"]')
        with self.assertRaisesRegex(ValueError, "parent folder.*notify"):
            job.check_codex_settings(inner)
        with patch.dict(os.environ, {"CODEX_HOME": str(self.root / ".codex")}):
            job.check_codex_settings(inner)
        (inner / ".git").mkdir()
        job.check_codex_settings(inner)

    def test_codex_launch_flags_close_project_overrides(self):
        self.start()
        command, _ = self.calls[0]
        for value in ("sandbox_workspace_write.writable_roots=[]", 'web_search="disabled"',
                      "shell_environment_policy.ignore_default_excludes=false"):
            self.assertEqual(command[command.index(value) - 1], "-c")
        self.assertEqual(command[command.index("hooks") - 1], "--disable")
        self.assertEqual(command[command.index("exec") + 1], "--ignore-rules")
        for probe in self.probes:
            self.assertIn('web_search="disabled"', probe)

    def test_codex_settings_are_protected_even_when_owned_and_ignored(self):
        self.write(".gitignore", ".codex/config.toml\n.codex/hooks.json\n.codex/rules/\n")
        self.write("docs/team-work/README.md", self.guide.replace("Codex", "Claude"))
        names = [".codex/config.toml", ".codex/hooks.json", ".codex/rules/deep/x.rules"]
        self.during_job = lambda: [self.write(name, "new") for name in names]
        self.start(tool="claude", own=".codex", error="team files")
        self.invoke(["start", "--task", "T1", "--job", "build", "--role", "builder",
                     "--tool", "claude", "--skill", "engineering-quality", "--brief", "brief.md",
                     "--security", "no", "--run", "--own", names[0], "--own", names[1],
                     "--own", ".codex/rules"], "Changes outside owned paths")
        self.assertEqual(job.load(job.folder(self.root, "T1", "build") / "exit.json")["outside"], names)

    def test_ignored_and_dependency_files_in_owned_paths_go_stale(self):
        for index, name in enumerate(("dist/x.js", "vendor/lib/x.js", "app/node_modules/p/x.js", "app/venv/x.py",
                                      "app/other.pyc", "app/__pycache__/evil.py")):
            with self.subTest(name=name):
                own = name.split("/")[0]
                build, check, later = f"b{index}", f"c{index}", f"d{index}"
                self.write(name, "v1")
                self.start(build, own=own)
                self.start(check, "verifier", build, own=own)
                self.finish(check)
                self.write(name, "changed after review")
                self.assertIn(name, self.finish(build, error="stale independent review"))
                self.start(later, "verifier", build, own=own)
                self.finish(later)
                self.finish(build)

    def test_tracked_cache_files_are_compared(self):
        self.write("src/__pycache__/item.pyc", "one")
        self.assertNotIn("src/__pycache__/item.pyc", job.snapshot(self.root, ["src"]))
        self.assertIn("src/__pycache__/item.pyc", job.snapshot(self.root, ["src/__pycache__"]))
        run_local(["git", "add", "-f", "--", "src/__pycache__/item.pyc"], cwd=self.root, check=True)
        self.assertIn("src/__pycache__/item.pyc", job.snapshot(self.root, ["src"]))

    def test_owned_path_in_other_letter_case_is_still_hashed(self):
        if not (self.root / "SRC").exists():
            self.skipTest("This disk tells letter case apart.")
        self.assertEqual(list(job.snapshot(self.root, ["SRC"])), ["SRC/item.py"])

    def test_owned_paths_refuse_git_folders_and_other_job_records(self):
        self.write("lib/inner/.git/config", "x")
        self.start(own="lib", error="another Git repository")
        self.start(own=".git/hooks", error="Git's own files")
        note = self.root / "docs/team-work/T2/jobs/a/note"
        note.parent.mkdir(parents=True)
        job.publish(note, b"x")
        for own in ("docs/team-work/T2", "docs/team-work/T2/jobs/a"):
            self.start(own=own, error="outside owned paths")
        self.write("docs/team-work/T2/RESULT.md", "x")
        self.start(own="docs/team-work/T2/RESULT.md")
        self.assertEqual(len(self.calls), 1)

    def test_unfinished_failed_review_blocks_completion(self):
        self.start()
        good = self.report
        self.report = good | {"verdict": "fail", "blocking": ["serious hole"]}
        self.start("r1", "verifier", "build")
        self.report = good
        self.start("r2", "verifier", "build")
        self.finish("r2")
        self.assertIn(f"{job.launcher_command()} finish --task T1 --job r1", self.finish(error="Finish every review"))
        self.finish("r1", error="blocking findings")
        self.finish(error="Open blocking findings")
        self.review("r3")
        self.finish()

    def test_unfinished_passing_review_blocks_but_preview_does_not(self):
        self.start()
        self.review()
        self.start("preview", "verifier", "build", run=False)
        self.start("open", "verifier", "build")
        self.finish(error="open")
        self.finish("open")
        self.finish()

    def test_crashed_review_is_recorded_and_needs_a_fresh_one(self):
        self.start()
        self.exit = 3
        self.start("crash", "verifier", "build", error="exit code 3")
        self.exit = 0
        self.review()
        self.finish(error="crash")
        self.finish("crash", error="Recorded as a failed review")
        self.finish("crash", error="reported blockers")
        self.finish(error="Open blocking findings")
        self.review("fresh")
        self.finish()

    def test_stale_review_is_closed_and_does_not_count(self):
        self.start()
        self.start("old", "verifier", "build")
        self.write("src/item.py", "value = 2")
        self.assertIn("src/item.py", self.finish("old", error="Stale review"))
        self.finish("old", error="Already recorded")
        self.write("src/item.py", "value = 1")
        self.finish(error="independent review")
        self.review("fresh")
        self.finish()

    def test_report_from_another_job_or_without_ids_is_refused(self):
        self.start()
        self.start("check", "verifier", "build")
        other = "docs/team-work/T1/jobs/build/report.json"
        self.invoke(["finish", "--task", "T1", "--job", "check", "--report", other], "own IDs")
        for ids in ({"task": "T2"}, {"job": "CHECK"}, {"task": None}, {"job": None}):
            self.finish("check", error="own IDs", **ids)
        self.finish("check")
        self.finish()
        self.assertIn(b'"task":"T1" and "job":"build"', self.calls[0][1]["input"])

    def test_replacement_cannot_change_a_saved_failure(self):
        failures = [json.dumps(self.report | change).encode() for change in (
            {"verdict": "fail"}, {"blocking": ["hole"]}, {"tests": [{"command": "t", "exit": 1}]})]
        failures += [b"Here you go:\n" + failures[0], b"**Verdict:** FAIL\nHole found.",
                     b'text {"blocking": ["hole"], "verdict": "pass"} text']
        self.start()
        for index, self.output in enumerate(failures):
            with self.subTest(output=self.output):
                name = f"r{index}"
                self.start(name, "verifier", "build")
                self.finish(name, verdict="pass", error="blocking findings")
                self.assertTrue((job.folder(self.root, "T1", name) / "blocked.json").is_file())
        self.output = failures[0]
        self.start("bad")
        self.finish("bad", verdict="pass", error="replacement cannot change")
        # The saved result also survives an edit of the report file itself.
        path = self.root / "docs/team-work/T1/jobs/bad/report.json"
        self.write(path, json.dumps({"task": "T1", "job": "bad"} | self.report))
        self.finish("bad", error="not confirmed")
        job.save(path, {"task": "T1", "job": "bad"} | self.report, replace=True)
        self.finish("bad", error="replacement cannot change")

    def test_agent_duplicates_are_refused_in_any_folder(self):
        claude, codex = ".claude/agents/", ".codex/agents/"
        body = "---\n{}\ndescription: x\n---\nbody"
        cases = [(claude + "other.md", body.format("name: team-builder")),
                 (claude + "sub/deep/other.md", body.format('name: "Team-Builder"  # note')),
                 (claude + "sub/crlf.md", "\ufeff" + body.format("name: 'team-verifier'").replace("\n", "\r\n")),
                 (claude + "sub/team-builder.md", "no header"),
                 (claude + "odd.md", body.format("name: >-\n  team-builder")),
                 (claude + "flow.md", "---\n{name: team-builder}\n---\nbody"),
                 (claude + "twice.md", body.format("name: a\nname: team-builder")),
                 (codex + "other.toml", 'name = "team-builder"'),
                 (codex + "sub/other.toml", 'name = "\\u0074eam-manager"'),
                 (codex + "broken.toml", 'name = "team-builder"\nx = {\n}}')]
        for name, content in cases:
            with self.subTest(name=name):
                path = self.write(name, content)
                self.assertIn(path.name, self.start(error="STOP:"))
                path.unlink()
        self.assertFalse(self.calls)
        self.write(claude + "sub/mine.md", body.format("name: my-helper"))
        self.write(codex + "sub/mine.toml", 'name = "my-helper"')
        output = self.start()
        for name in (claude + "sub/mine.md", codex + "sub/mine.toml"):
            self.assertIn("Note: extra project agent " + name, output)

    def test_linked_agent_folder_is_refused(self):
        self.write("elsewhere/other.md", "---\nname: team-builder\n---\nbody")
        make_link(self.root / ".claude/agents/linked", self.root / "elsewhere")
        self.start(error="linked agent path")
        self.assertFalse(self.calls)

    def test_programs_inside_the_project_are_refused(self):
        for name in ("git", "codex"):
            good = self.tools[name]
            self.tools[name] = str(self.root / "bin" / name)
            job.program.cache_clear()
            self.start(error=f"The {name} program sits inside the project")
            self.tools[name] = good
        self.assertFalse(self.calls or self.probes)
        self.tools["codex"] = None
        self.start(error="Install codex")
        self.write("docs/team-work/README.md", self.guide.replace("Codex", "Claude"))
        self.write("brief.md", "not cross-model\nCheck: python -m unittest")
        self.tools["python"] = str(self.root / ".venv/python")
        self.start(tool="claude", error="The python program sits inside the project")
        self.tools["python"] = None
        with patch.object(job.sys, "executable", str(self.root / ".venv/python")):
            self.start(tool="claude", error="The python program sits inside the project")
        good, self.tools["claude"] = self.tools["claude"], str(self.root / "claude")
        self.start(tool="claude", error="The claude program sits inside the project")
        self.tools["claude"] = good
        self.start(tool="claude")
        self.assertEqual(self.calls[0][0][0], good)

    def test_program_reached_through_a_link_into_the_project_is_refused(self):
        with tempfile.TemporaryDirectory() as outside:
            link = Path(outside).resolve() / "bin"
            make_link(link, self.root / "src")
            with self.assertRaisesRegex(ValueError, "sits inside the project"):
                job.outside_project("git", str(link / "git"), self.root)
            link.rmdir() if os.name == "nt" else link.unlink()

    def test_memory_check_refuses_git_inside_the_project(self):
        with patch.object(memory.shutil, "which", return_value=str(self.root / "git.exe")):
            self.assertIn("Cannot list tracked documents", str(memory.tracked_document_errors(self.root)))

    def test_jobs_do_not_get_unrelated_secrets(self):
        values = {"GITHUB_TOKEN": "hidden-value", "DATABASE_URL": "hidden-value", "MY_API_KEY": "hidden-value",
                  "SSH_AUTH_SOCK": "hidden-value", "OPENAI_API_KEY": "o", "ANTHROPIC_API_KEY": "a",
                  "AWS_SECRET_ACCESS_KEY": "hidden-value", "KEYBOARD": "kept", "TEAM_SETTING": "kept"}
        with patch.dict(os.environ, values):
            output = self.start()
            self.assertIn("GITHUB_TOKEN", output)
            self.assertNotIn("hidden-value", output)
            env = self.calls[0][1]["env"]
            self.assertNotIn("hidden-value", env.values())
            self.assertEqual((env["OPENAI_API_KEY"], env["KEYBOARD"], env["TEAM_SETTING"]), ("o", "kept", "kept"))
            self.assertNotIn("ANTHROPIC_API_KEY", env)
            self.assertIn("PATH", {name.upper() for name in env})
            env = job.job_environment("claude")
            self.assertEqual(env["ANTHROPIC_API_KEY"], "a")
            self.assertFalse({"OPENAI_API_KEY", "AWS_SECRET_ACCESS_KEY"} & env.keys())
            with patch.dict(os.environ, {"CLAUDE_CODE_USE_BEDROCK": "1"}):
                self.assertIn("AWS_SECRET_ACCESS_KEY", job.job_environment("claude"))

    def test_first_release_scripts_update_without_shipped_hashes(self):
        # Fixture bytes stand in for the old scripts. Their recorded hashes are checked by name.
        self.assertEqual(set(job.LEGACY_SHIPPED), {"scripts/job.py", "scripts/check-installed.py",
                                                   "scripts/check-memory.py"})
        with patch.dict(job.LEGACY_SHIPPED, {name: hashlib.sha256(b"old").hexdigest() for name in job.LEGACY_SHIPPED}):
            for name in job.LEGACY_SHIPPED:
                self.approve(name, b"old")
            self.assertNotIn("Merge by hand: scripts/", self.invoke(["update", "--root", str(self.root)]))
        for name in job.LEGACY_SHIPPED:
            self.assertEqual((self.root / name).read_bytes(), (ROOT / "scripts/project-stub.py").read_bytes())

    def test_no_fast_lane_switch(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as exit_code:
            self.invoke(["start", "--task", "T1", "--job", "build", "--role", "builder",
                         "--tool", "codex", "--skill", "engineering-quality", "--own", "src",
                         "--brief", "brief.md", "--security", "yes", "--fast-lane"])
        self.assertEqual(exit_code.exception.code, 2)
        self.assertFalse(self.calls)


if __name__ == "__main__":
    unittest.main()
