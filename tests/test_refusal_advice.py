"""Rehearse launcher refusals against isolated projects and the fake CLI in test_jobs."""
import ast
from contextlib import contextmanager
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys
import unittest
from unittest.mock import patch

import test_jobs

job = test_jobs.job
ROOT = test_jobs.ROOT
GUIDE = "docs/team-work/README.md"
MANIFEST = "team-manifest.json"
CLAUDE = ".claude/agents/team-builder.md"
CODEX = ".codex/agents/team-builder.toml"
SKILL = ".agents/skills/living-documentation/SKILL.md"
JOBS = "docs/team-work/T1/jobs"
CHECK = f"{JOBS}/check"
FIX = "docs/team-work/T1/fix.json"
FINISH = "finish --task T1 --job check".split()

# Each section supplies a documentation row and the cases that exercise it.
# Cases give the handler, the expected diagnostic and the state to arrange.
CASES = {
    ("Setup or update stopped", "Use the named Blueprint command. Review skipped files and approve hashes in "
     "`team-manifest.json` before dispatch."): {
        "setup": [
            ("Choose a separate", "root"), ("separate Blueprint package", "package"),
            ("Before installing", "drift"), ("Unknown Blueprint skills", "unknown"),
            ("Review the existing files", "existing"), ("Required skill files missing", "skill"),
            ("Choose a managed", "unknown merge"), ("Restore the reviewed merge", "missing merge"),
            ("finish the interrupted", "interrupted"), ("Check the pending update", "pending"),
            ("File changed during update", "file race"), ("Manifest changed during update", "manifest race"),
            ("Missing team-manifest.json", "missing manifest"), ("Interrupted update", "dispatch"),
            ("Project root is not a directory", "bad directory"),
        ],
        "manifest": [
            ("valid UTF-8 JSON", "{"), ("approved version 1", {}),
            ("approved file hashes", {"files": {"x": "bad"}}),
            ("project-relative paths", {"files": {"../x": "0" * 64}}),
            ("shipped file hashes", {"shipped": {"x": "bad"}}),
            ("pending update hashes", {"pending": {"x": []}}),
            ("Keep environment files out", "environment"), ("approved SHA-256 hash", "unlisted"),
            ("Add these missing team rules", "contract"), ("Missing: ", "missing"), ("Drift: ", "edited"),
        ],
    },
    ("Role, skill or routing error", "Check the named file and `docs/team-work/README.md` with the owner. "
     "Verify approved hashes after edits."): {
        "role": [
            ("skills list", CODEX, 'skills = "bad"\n'), ("TOML role", CODEX, "bad"),
            ("Claude role header", CLAUDE, "bad"), ("Set one name", CLAUDE, "name:"),
            ("one block list", CLAUDE, "skills: inline"), ("Fix skills list", CLAUDE, "  invalid"),
            ("List the required skills", CLAUDE, "skills:"), ("Fix role name", CLAUDE, "wrong name"),
            ("Missing required skills", CLAUDE, "omit skill"), ("simple task", CLAUDE, "bad skill"),
            ("Install and approve the", CODEX, "unlisted"), ("Install and approve skill", SKILL, "unlisted"),
            ("matching codex role", ".codex/agents/extra.toml", "unpaired"),
        ],
        "extra": [
            ("plain name line", ".codex/agents/custom.toml", 'name = "team-builder'),
            ("plain name line", ".codex/agents/custom.toml", "name = 1"),
            ("plain name line", ".claude/agents/custom.md", "---\nname: [bad]\n---"),
            ("Rename or remove", ".codex/agents/custom.toml", 'name = "team-builder"'),
            ("Replace this linked", ".codex/agents/custom.toml", "link"),
        ],
        "route": [
            ("Set one ACTIVE LEAD", "ACTIVE LEAD:", "LEAD:"),
            ("Set an approved lead", "LEAD: Codex", "LEAD: UNSET"),
            ("FALLBACK to ON or OFF", "FALLBACK: ON", "FALLBACK: maybe"),
            ("Fix the routing row", "Builder | Codex", "Builder | | Codex"),
            ("exact model", "test-model", "UNSET"),
            ("security reviewer to Claude", "Reviewer | Claude", "Reviewer | Codex"),
            ("Security builder to Claude", "Security builder | Claude", "Security builder | Codex"),
            ("needs a Claude lead", "manager", "security"),
            ("Set the verifier to Claude", "builder", "security"),
            ("Set the architect to Claude", "architect", "security"),
            ("Match the approved lead", "Manager | Codex", "Manager | Claude"),
            ("Use the lead tool", "Verifier | Codex", "Verifier | Claude"),
            ("Use the other tool", "single-app", "blended"),
        ],
    },
    ("Start refused", "Correct the named option, brief or settings file. Wait for active jobs. "
     "Use a new job ID for a changed preview."): {
        "preflight": [
            ("sits inside", "inside"), ("Install codex", "missing"), ("valid JSON", b"{"),
            ("Expected a JSON list", b"{}"), ("MCP server names", b"[null]"),
            ("MCP server names", b'[{"name":"a"}]'), ("Verify Codex", "feature"),
            ("Disable these Codex", "server"), ("CLI unavailable", "io"),
            ("releases the lock", "lock"),
        ],
        "settings": [
            ("valid UTF-8 JSON", ".claude/settings.json", "{"),
            ("correct these keys", ".claude/settings.json", '{"extra":1}'),
            ("valid UTF-8 TOML", ".codex/config.toml", "["),
            ("correct these keys", ".codex/config.toml", "extra=1"),
            ("Remove .codex/hooks", ".codex/hooks.json", '{"hooks":[]}'),
            ("Remove the files", ".codex/rules", "rule"),
        ],
        "brief": [
            ("Unsupported Check", "Check: nonsense"), ("Invalid Check", "Check: pytest ../x"),
            ("Label the brief", "unlabelled"), ("Missing file", None), ("Empty file", ""),
        ],
        "ownership": [
            ("project-relative path", "../x"), ("Invalid project path", "CON"),
            ("Linked path", "link"), ("Path outside project", "outside"),
            ("project document", ".env"), ("another Git repository", "repo"),
            ("Cannot check this linked", "unreadable"), ("special file", "special"),
            ("file or directory", "socket"), ("Keep job records", "docs"), ("Keep Git", ".git"),
        ],
        "launch": [
            ("Claude for every role", "claude"), ("same security", "classification"),
            ("Only reviewers", "builder"), ("Only reviewers", "verifier"),
            ("Self-review refused", "self"), ("exact owned paths", "paths"),
            ("Set --review", "unknown"), ("different tool", "blended"),
            ("already started", "duplicate"), ("wait for it", "preview"),
        ],
    },
    ("Launcher killed or job record damaged", "Confirm the job stopped before the owner saves the printed "
     "`exit.json`. Restore the original `job.json` from a trusted copy. A new task ID needs old findings named by hand."): {
        "killed": [("Wait for T1/check", "start"), ("wait for it to return", "finish")],
        "record": [
            ("job.json", "missing"), ("job.json", "invalid"), ("IDs must match", "job"),
            ("recorded role", "role"), ("owned paths", "owned"), ("owned paths", "empty"),
            ("List required skills", "skills"),
        ],
    },
    ("Saved review unusable", "Keep the original. Save the printed FAIL and run its finish command. "
     "Resolve the findings and get a fresh review. Only omitted skill names on a usable pass can be corrected."): {
        "unusable": [
            ("report.json", b""), ("report.json", b"Looks fine."), ("report.json", b"FAIL: SQL injection"),
            ("own IDs", {"job": "other"}), ("own IDs", {"task": "other"}),
            ("List skills", {"skills": None}), ("tests list", {"tests": None}),
            ("Explain why", {"tests": []}), ("integer exit", {"tests": [{}]}),
            ("Label the report", {"label": ""}), ("verdict", {"verdict": None}),
            ("blocking", {"blocking": None}), ("tests list", {"skills": [], "tests": None}),
        ],
        "correction": [("missing required skills", "skill"), ("missing required skills", "builder skill"),
                       ("tests list", "builder tests"), ("Fix failed tests", "failed test")],
    },
    ("Bad `--report` file", "Fix the named file and its IDs, or retry the saved report without `--report`."): {
        "supplied": [("valid UTF-8 JSON", "missing"), ("valid UTF-8 JSON", "typo"),
                     ("own IDs", "wrong"), ("tests list", "tests"), ("JSON document", ".env")],
    },
    ("Review pending, failed or stale", "Finish pending reviews, resolve `blocked.json` findings and run "
     "and finish the required roles with fresh job IDs against the same build."): {
        "finish_job": [
            ("exit code 7", "exit"), ("Missing job exit scope", "scope"),
            ("Changes outside", "outside"), ("Finish review check first", "earlier"),
            ("Finish every review", "pending"), ("independent review", "missing"),
            ("independent review", "changed"), ("Open blocking findings", "open"),
            ("Already recorded", "already"), ("reported blockers", "closed"),
            ("Recorded as a failed review", "crashed"), ("saved a failing report", "builder"),
            ("blocking findings", "saved"), ("blocking findings", "supplied"),
            ("predates", "legacy"), ("Stale review", "stale"),
        ],
    },
    ("Hard stop", "Preserve the evidence. The owner decides how to recover before work resumes."): {
        "damaged_review": [("No self-review", "role"), ("scope or security", "owned"),
                           ("Invalid recorded review", "report")],
    },
}


def help_table():
    return "\n".join(["## If you are stuck", "", "| Problem | Next step |", "|---|---|",
                      *(f"| {problem} | {advice} |" for problem, advice in CASES)])


def refusal_sites():
    """Track actual source locations, including repeated messages and indirect raises."""
    for module in (job, job.installed):
        path = Path(module.__file__)
        tree = ast.parse(path.read_text(encoding="utf-8-sig"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Raise) and node.exc and not (
                    isinstance(node.exc, ast.Name) and node.exc.id in ("ValueError", "TypeError")):
                yield str(path), node.lineno
            if isinstance(node, ast.Call) and (ast.unparse(node.func) == "errors.append" or
                    (ast.unparse(node.func) == "print" and "STOP:" in ast.unparse(node))):
                yield str(path), node.lineno


@contextmanager
def observe_sites(remaining):
    """Only trace our two scripts. A new refusal must actually run in a table case."""
    files = {path for path, _ in remaining}

    def observe(frame, event, arg):
        if frame.f_code.co_filename in files:
            if event == "line":
                remaining.discard((frame.f_code.co_filename, frame.f_lineno))
            return observe

    previous = sys.gettrace()
    try:
        sys.settrace(observe)
        yield
    finally:
        sys.settrace(previous)


class RefusalAdvice(unittest.TestCase):
    def test_help_tables(self):
        for name in ("ADOPTION.md", "GUIDE.md"):
            text = (ROOT / "docs" / name).read_text(encoding="utf-8")
            self.assertEqual(text.count("## If you are stuck"), 1)
            section = text[text.index("## If you are stuck"):].split("\n\n", 2)
            self.assertEqual("\n\n".join(section[:2]).rstrip(), help_table())

    def test_refusals_and_new_refusal_guard(self):
        remaining = set(refusal_sites())
        self.assertGreater(len(remaining), 100)
        with observe_sites(remaining):
            for handlers in CASES.values():
                for handler, cases in handlers.items():
                    for message, *state in cases:
                        with self.subTest(handler=handler, state=state):
                            project = test_jobs.Jobs()
                            try:
                                project.setUp()
                                self.p = project
                                self.root = project.root
                                getattr(self, handler)(message, *state)
                            finally:
                                project.doCleanups()
        with self.subTest(guard="every refusal needs a row"):
            self.assertFalse(remaining, [(Path(p).name, n, Path(p).read_text(encoding="utf-8").splitlines()[n-1])
                                         for p, n in sorted(remaining)])

    def match(self, pattern, text):
        found = re.search(pattern, text)
        self.assertIsNotNone(found, text)
        return found[1]

    def named(self, text, path):
        return self.match("(" + re.escape(path) + ")", text.replace("\\", "/"))

    def command(self, text, action="finish"):
        if action in ("init", "update"):
            line = self.match(rf'python scripts/job.py ({action} --root "[^"]+"(?: --preview)?)', text)
        else:
            line = self.match(rf'python scripts/job.py ({action} [^\n]+)', text)
        return shlex.split(line)

    def hard_stop(self, text):
        self.assertRegex(text, r"(?i)hard stop\..*owner.*decide")

    def retry(self, **args):
        self.assertIn("Job returned", self.p.start(**args))


    def setup(self, message, kind):
        p = self.p
        update = ["update", "--root", str(self.root)]
        init = ["init", "--root", str(self.root)]
        manifest = self.root / MANIFEST
        data = job.load(manifest)
        if kind == "bad directory":
            # check() also serves callers outside the CLI. Project cwd itself always exists.
            with self.assertRaisesRegex(ValueError, message) as error:
                job.installed.check(self.root / "absent", manifest)
            self.assertIn("--root", str(error.exception))
            self.assertEqual(job.installed.check(self.root, manifest), [])
        elif kind == "root":
            text = p.invoke(["init", "--root", str(ROOT)], message)
            args = self.command(text, "init")
            p.invoke([str(self.root) if arg == "PATH" else arg for arg in args])
        elif kind == "package":
            with patch.object(job, "__file__", str(self.root / "installed/scripts/job.py")):
                text = p.invoke(init, message)
            p.invoke(self.command(text, "init"))
        elif kind == "drift":
            with patch.object(sys.modules["sync-team"], "check", return_value=1):
                self.hard_stop(p.invoke(init, message))
            return
        elif kind == "unknown":
            text = p.invoke(init + ["--skill", "typo"], message)
            self.assertIn("Remove unknown --skill", text)
            p.invoke(init)
        elif kind == "existing":
            manifest.unlink()
            for name in job.blueprint_files(self.root, "init"):
                p.write(name, "custom")
            text = p.invoke(init, message)
            self.named(text, MANIFEST)
            for name, source in job.blueprint_files(self.root, "init").items():
                value = source.read_bytes().replace(b"MODEL_ID_REQUIRED", b"test-model")
                p.approve(name, p.guide if name == GUIDE else value)
        elif kind == "missing manifest":
            manifest.unlink()
            text = p.start(error=message)
            p.invoke(self.command(text, "init"))
            self.assertIn("skipped", text)
            restored = job.load(self.root / self.named(text, MANIFEST))
            restored["files"].update(p.files)
            p.write(MANIFEST, json.dumps(restored))
        elif kind == "skill":
            data["files"].pop(SKILL)
            (self.root / SKILL).unlink()
            p.write(MANIFEST, json.dumps(data))
            text = p.invoke(update, message)
            p.invoke(self.command(text, "init"))
            name = self.named(text, SKILL)
            p.approve(name, (self.root / name).read_bytes())
            p.invoke(self.command(text, "update"))
        elif kind in ("pending", "interrupted", "dispatch"):
            name = "AGENTS.md" if kind == "pending" else CODEX
            data["pending"] = {name: [p.files[name]] * 2}
            p.write(MANIFEST, json.dumps(data))
            if kind == "pending":
                self.hard_stop(p.invoke(update, message))
                return
            text = (p.start(error=message) if kind == "dispatch" else
                    p.invoke(update + ["--record-merge", CODEX], message))
            p.invoke(self.command(text, "update"))
            self.assertNotIn("pending", job.load(manifest))
        elif kind in ("unknown merge", "missing merge"):
            if kind == "unknown merge":
                text = p.invoke(update + ["--record-merge", "unknown"], message)
                self.assertIn("Remove the invalid --record-merge", text)
                p.invoke(update + [self.named(text, "--preview")])
            else:
                path = self.root / CODEX
                original = path.read_bytes()
                path.unlink()
                args = update + ["--record-merge", CODEX]
                text = p.invoke(args, message)
                p.write(self.named(text, CODEX), original)
                p.invoke(args)
        else:
            p.approve("scripts/job.py", b"old")
            p.write(MANIFEST, json.dumps({"schema_version": 1, "files": p.files,
                                          "shipped": {"scripts/job.py": p.files["scripts/job.py"]}}))
            replace = job.replace_approved

            def change(root, name, digest, content):
                if name == MANIFEST:
                    replace(root, name, digest, content)
                    if kind == "manifest race":
                        p.write(MANIFEST, "{}")
                else:
                    p.write(name, b"new")
                    replace(root, name, digest, content)

            with patch.object(job, "replace_approved", side_effect=change):
                self.hard_stop(p.invoke(update, message))
            return
        self.retry()

    def manifest(self, message, defect):
        p = self.p
        original = (self.root / MANIFEST).read_bytes()
        data = job.load(self.root / MANIFEST)
        if defect in ("contract", "missing", "edited"):
            path = "AGENTS.md" if defect == "contract" else CODEX
            approved = (self.root / path).read_bytes()
            if defect == "missing":
                (self.root / path).unlink()
            else:
                p.write(path, "custom")
            text = p.start(error=message)
            self.assertRegex(text, "Restore|Add these missing")
            p.write(self.named(text, path), approved)
        else:
            if defect == "environment":
                data["files"][".env"] = "0" * 64
            elif defect == "unlisted":
                data["files"].pop("AGENTS.md")
            elif isinstance(defect, dict):
                data = data | defect if defect else {}
            p.write(MANIFEST, "{" if defect == "{" else json.dumps(data))
            text = p.start(error=message)
            self.assertRegex(text, "Restore|Fix|add its approved|Remove environment")
            p.write(self.named(text, MANIFEST), original)
        self.retry()

    def role(self, message, path, defect):
        p = self.p
        if defect == "unpaired":
            p.approve(".claude/agents/extra.md", (self.root / CLAUDE).read_text().replace("team-builder", "extra"))
            original = (self.root / CODEX).read_text().replace("team-builder", "extra")
        else:
            original = (self.root / path).read_text(encoding="utf-8")
            if defect == "unlisted":
                p.files.pop(path)
                p.write(MANIFEST, json.dumps({"schema_version": 1, "files": p.files}))
            else:
                broken = {
                    "bad": "bad", "name:": original.replace("name:", "other:"),
                    "skills: inline": original.replace("skills:", "skills: inline"),
                    "  invalid": original.replace("  - team-governance", "  invalid"),
                    "skills:": original.replace("  - team-governance\n  - living-documentation\n", ""),
                    "wrong name": original.replace("team-builder", "other"),
                    "omit skill": original.replace("  - living-documentation\n", ""),
                    "bad skill": original.replace("team-governance", "bad!"),
                }.get(defect, defect + original)
                p.approve(path, broken)
        text = p.start(error=message)
        if defect == "omit skill":
            cmd = self.command(text, "update")
            self.assertIn("Merge by hand", p.invoke(cmd))
            self.assertIn("manual merges", text)
        self.assertRegex(text, "Restore|Install|add the missing")
        p.approve(self.named(text, path), original)
        self.retry()

    def extra(self, message, path, contents):
        p = self.p
        agent = p.write(path, contents)
        linked = job.installed.linked
        with patch.object(job.installed, "linked", side_effect=lambda e:
                          (contents == "link" and e.name == agent.name) or linked(e)):
            text = p.start(error=message)
        target = self.named(text, path)
        if "Rename or remove" in text:
            (self.root / target).unlink()
        else:
            self.assertRegex(text, "plain name|Replace this linked")
            p.write(target, 'name = "custom"' if path.endswith(".toml") else "---\nname: custom\n---")
        self.retry()

    def route(self, message, before, after):
        p = self.p
        args = {}
        approved = p.guide
        if after == "security":
            args = dict(role=before, tool="claude", security="yes")
            broken = approved
            if before == "manager":
                approved = approved.replace("Codex", "Claude")
            else:
                approved = approved.replace("Verifier | Codex", "Verifier | Claude")
                if before == "architect":
                    broken = approved
                    approved = approved.replace("Architect | Codex", "Architect | Claude")
        else:
            broken = approved.replace(before, after)
        p.approve(GUIDE, broken)
        text = p.start(error=message, **args)
        self.named(text, MANIFEST)
        p.approve(self.named(text, GUIDE), approved)
        self.retry(**args)

    def preflight(self, message, kind):
        p = self.p
        if kind in ("inside", "missing"):
            original = p.tools.pop("codex")
            if kind == "inside":
                p.tools["codex"] = str(self.root / "codex")
            text = p.start(error=message)
            self.assertRegex(text, "installed outside|add it to PATH")
            p.tools[self.named(text, "codex")] = original
        elif kind == "lock":
            with job.lock(self.root):
                text = p.start(error=message)
                self.assertTrue((self.root / self.named(text, "docs/team-work/.jobs.lock")).is_file())
                self.assertIn("Try again after", text)
        elif isinstance(kind, bytes) or kind == "io":
            options = ({"side_effect": OSError("CLI unavailable")} if kind == "io" else
                       {"return_value": subprocess.CompletedProcess([], 0, kind)})
            with patch.object(job.subprocess, "run", **options):
                self.hard_stop(p.start(error=message))
            return
        else:
            p.ignore_overrides = True
            (p.features if kind == "feature" else p.servers)["apps" if kind == "feature" else "example"] = True
            self.hard_stop(p.start(error=message))
            return
        self.retry()

    def settings(self, message, path, content):
        p = self.p
        args = {}
        if path.startswith(".claude"):
            args["tool"] = "claude"
            p.write(GUIDE, p.guide.replace("Codex", "Claude"))
        p.write(path, content)
        text = p.start(error=message, **args)
        target = self.named(text, path)
        if "Remove .codex" in text or "Remove the files" in text:
            (self.root / target).unlink()
        else:
            self.assertRegex(text, "Restore|correct these keys")
            p.write(target, "{}" if target.endswith(".json") else 'model = "test-model"')
        self.retry(**args)

    def brief(self, message, defect):
        p = self.p
        if defect is None:
            (self.root / "brief.md").unlink()
        else:
            p.write("brief.md", ("not cross-model\n" if defect.startswith("Check:") else "") + defect)
        text = p.start(error=message)
        self.assertRegex(text, "Restore|Label the brief|Correct the Check")
        p.write(self.named(text, "brief.md"), "not cross-model\nCheck: git status")
        self.retry()

    def ownership(self, message, kind):
        p = self.p
        args = {"own": kind}
        if kind == ".env":
            text = p.start(brief=kind, error=message)
            self.assertIn("Use a project document", text)
        elif kind in ("link", "outside", "socket"):
            path = p.write(kind, "data")
            method, value = {"link": ("is_symlink", True), "outside": ("resolve", self.root.parent),
                             "socket": ("is_file", False)}[kind]
            original = getattr(Path, method)
            with patch.object(Path, method, lambda x: value if x == path else original(x)):
                text = p.start(error=message, **args)
            self.named(text, kind)
        elif kind in ("special", "unreadable"):
            # Windows does not offer POSIX FIFOs. Simulate only the directory entry.
            entry = unittest.mock.Mock(path=str(self.root / "src" / kind))
            entry.is_dir.return_value = entry.is_file.return_value = False
            walk = job.installed.walk
            with patch.object(job.installed, "walk", side_effect=lambda root, name:
                              [("src/" + kind, entry, kind == "unreadable")] if name == "src" else walk(root, name)):
                text = p.start(error=message)
            self.named(text, "src/" + kind)
        elif kind == "repo":
            (self.root / "src/.git").mkdir()
            text = p.start(error=message)
            self.named(text, "src/.git")
        else:
            text = p.start(error=message, **args)
        self.assertRegex(text, "Use a |Choose an? |Own |Keep it outside|Narrow --own")
        self.retry(own="src/item.py")

    def launch(self, message, kind):
        p = self.p
        if kind == "claude":
            text = p.start(security="yes", error=message)
            tool = self.match(r"Use (Claude)", text).lower()
            p.write(GUIDE, p.guide.replace("Codex", "Claude"))
            self.retry(tool=tool, security="yes")
            return
        p.start(run=kind != "preview")
        if kind == "classification":
            text = p.start("next", tool="claude", security="yes", error=message)
            record = job.load(self.root / self.named(text, f"{JOBS}/build/job.json"))
            self.retry(name="next", security=record["security"])
        elif kind == "preview":
            text = p.finish(error=message)
            self.assertIn("--run", text)
            self.retry()
        elif kind == "duplicate":
            self.assertIn("new job ID", p.start(error=message))
            self.retry(name="next")
        elif kind == "builder":
            self.assertIn("Only reviewers use --review", p.start("next", review="build", error=message))
            self.retry(name="next")
        else:
            args = dict(name="check", role="verifier", review="build")
            if kind == "blended":
                p.write(GUIDE, p.guide.replace("single-app", "blended").replace("Builder | Codex", "Builder | Claude"))
                text = p.start(error=message, **args)
                self.named(text, GUIDE)
                # The build used Codex. The owner restores the actual builder row and selects Claude.
                p.write(GUIDE, p.guide.replace("single-app", "blended").replace("Verifier | Codex", "Verifier | Claude"))
                args["tool"] = "claude"
            else:
                bad = {"self": {"name": "build"}, "verifier": {"review": None},
                       "paths": {"own": "src/item.py"}, "unknown": {"review": "unknown"}}[kind]
                text = p.start(error=message, **(args | bad))
                if kind == "paths":
                    record = job.load(self.root / self.named(text, f"{JOBS}/build/job.json"))
                    args["own"] = record["owned"][0]
                elif kind == "unknown":
                    self.named(text, JOBS)
                else:
                    self.assertRegex(text, "different job ID|Name the job")
            self.retry(**args)

    def killed(self, message, action):
        p = self.p
        # Use init's installed layout. No guide, templates or canonical sources are present.
        p.invoke(["init", "--root", str(self.root)])
        self.assertFalse((self.root / "docs/GUIDE.md").exists())
        self.assertTrue((self.root / "scripts/job.py").is_file())
        p.start()
        p.start("check", "verifier", "build")
        (self.root / CHECK / "exit.json").unlink()
        text = p.start("retry", error=message) if action == "start" else p.finish("check", error=message)
        self.assertIn("docs/GUIDE.md in the Blueprint folder", text)
        self.assertIn("confirm it has stopped", text)
        payload = self.match(r"save (\{.*?\}) as ", text)
        self.assertEqual(json.loads(payload), {"exit": 1, "ended": 0, "outside": None})
        p.write(self.named(text, f"{CHECK}/exit.json"), payload)
        p.invoke(self.command(text), "Recorded as a failed review")
        self.assertIn(f"{CHECK}/blocked.json", p.start("retry"))

    def record(self, message, kind):
        p = self.p
        p.start()
        p.start("check", "verifier", "build")
        path = self.root / CHECK / "job.json"
        original = path.read_bytes()
        if kind == "missing":
            path.unlink()
        elif kind == "invalid":
            p.write(path, "{")
        else:
            data = job.load(path)
            if kind == "job":
                data["job"] = "wrong"
            elif kind == "empty":
                data["owned"] = []
            else:
                del data[kind]
            p.write(path, json.dumps(data))
        text = p.start("retry", error=message)
        target = self.match(r"Restore the original (\S+/job.json) from a trusted copy", text)
        self.assertEqual(target, f"{CHECK}/job.json")
        self.assertIn("new task ID", text)
        self.assertIn("name old findings by hand", text)
        p.write(target, original)
        pending = p.start("retry", error="Finish review")
        p.invoke(self.command(pending))
        self.retry(name="retry")

    def unusable(self, message, change):
        p = self.p
        p.start()
        good = p.report | {"task": "T1", "job": "check"}
        if isinstance(change, bytes):
            original = change
        else:
            original = json.dumps({k: v for k, v in (good | change).items() if v is not None}).encode()
        p.output = original
        p.start("check", "verifier", "build")
        p.output = None
        pending = p.start("retry", error="Finish review")
        text = p.invoke(self.command(pending), message)
        self.assertNotIn("require verdict pass", text)
        instruction = self.match(r"Save a FAIL report (\{.*\}) as ", text)
        target = self.match(r" as (\S+\.json)\. Run ", text)
        self.assertEqual(json.loads(instruction), {"task": "T1", "job": "check", "verdict": "fail",
                         "blocking": [f"report unusable; read report.json in {CHECK}"]})
        cmd = self.command(text)
        self.assertEqual(cmd, FINISH + ["--report", target])
        p.write(target, json.dumps(good))
        refusal = p.invoke(cmd, "Only a FAIL")
        self.assertNotIn("Save a FAIL report", refusal)
        self.assertIn("fresh review", refusal)
        self.assertEqual(p.invoke(self.command(refusal), message), text)
        self.assertFalse((self.root / CHECK / "review.json").exists())
        self.assertFalse((self.root / CHECK / "blocked.json").exists())
        p.write(target, instruction)
        p.invoke(cmd, "blocking findings")
        self.assertEqual(job.load(self.root / CHECK / "blocked.json"), json.loads(instruction))
        self.assertEqual((self.root / CHECK / "report.json").read_bytes(), original)
        self.assertIn(f"{CHECK}/blocked.json", p.start("retry"))
        p.review("fresh")
        p.finish()

    def supplied(self, message, defect):
        p = self.p
        p.start()
        p.start("check", "verifier", "build")
        path = ".env" if defect == ".env" else FIX
        good = job.load(self.root / CHECK / "report.json")
        if defect != "missing":
            p.write(path, "{" if defect == "typo" else json.dumps(good | (
                {"job": "other", "verdict": "fail"} if defect == "wrong" else {"tests": None})))
        cmd = FINISH + ["--report", path]
        text = p.invoke(cmd, message)
        self.assertNotIn("Save a FAIL report", text)
        self.assertFalse((self.root / CHECK / "blocked.json").exists())
        self.assertFalse((self.root / CHECK / "review.json").exists())
        self.assertIn("Fix --report file", text)
        if path == ".env":
            p.invoke(self.command(text))
        else:
            p.write(self.named(text, path), json.dumps(good))
            p.invoke(cmd)
        p.finish()

    def correction(self, message, kind):
        p = self.p
        if kind == "skill":
            p.start()
            p.output = json.dumps(p.report | {"task": "T1", "job": "check", "skills": ["engineering-quality"]}).encode()
            p.start("check", "verifier", "build")
            text = p.finish("check", error=message)
            path = self.match(r"copy report.json to (\S+)", text)
            report = json.loads(p.output)
            report["skills"].extend(ast.literal_eval(self.match(r"missing required skills: (\[.*?\])", text)))
            p.write(path, json.dumps(report))
            command = self.command(text.split("For a skill correction")[1])
            self.assertEqual(command[-1], path)
            p.invoke(command)
            p.finish()
        elif kind == "failed test":
            p.start()
            p.review()
            text = p.finish(tests=[{"command": "test", "exit": 1}], error=message)
            p.invoke(self.command(text))
        else:
            p.output = json.dumps(p.report | {"task": "T1", "job": "build"} |
                                  ({"skills": []} if kind == "builder skill" else {"tests": None})).encode()
            p.start()
            text = p.finish(error=message)
            self.assertIn("new job", text)
            p.output = None
            self.retry(name="new")

    def finish_job(self, message, kind):
        p = self.p
        if kind == "exit":
            p.exit = 7
            text = p.start(error=message)
            self.assertIn("new job", text)
            self.named(text, "report.json")
            p.exit = 0
            self.retry(name="new")
            return
        if kind == "outside":
            p.during_job = lambda: p.write("unowned", "change")
            self.hard_stop(p.start(error=message))
            return
        if kind == "builder":
            p.output = b'{"verdict":"fail"}'
        p.start()
        p.output = None
        if kind == "builder":
            self.assertIn("new job", p.finish(error=message))
            self.retry(name="new")
            return
        if kind == "scope":
            p.write(f"{JOBS}/build/exit.json", '{"exit":0}')
            self.hard_stop(p.finish(error=message))
            return
        if kind == "legacy":
            p.legacy_review(finished=False)
            text = p.finish("legacy", error=message)
        elif kind in ("changed", "missing", "already"):
            if kind != "missing":
                p.review()
            if kind == "already":
                self.assertIn("new job", p.finish("check", error=message))
                self.retry(name="new")
                return
            if kind == "changed":
                p.write("src/item.py", "changed")
            text = p.finish(error=message)
        else:
            if kind == "crashed":
                p.exit = 1
            if kind in ("saved", "open", "closed"):
                p.report.update(verdict="fail", blocking=["missing tests"])
            p.start("check", "verifier", "build", error="exit code" if p.exit else None)
            p.exit = 0
            p.report.update(verdict="pass", blocking=[])
            if kind in ("earlier", "pending"):
                text = p.start("retry", error=message) if kind == "earlier" else p.finish(error=message)
                p.invoke(self.command(text))
                if kind == "earlier":
                    self.retry(name="retry")
                else:
                    p.finish()
                return
            if kind in ("closed", "open"):
                p.finish("check", error="blocking findings")
            if kind == "stale":
                p.write("src/item.py", "changed")
            kwargs = {"verdict": "fail", "blocking": ["missing tests"]} if kind == "supplied" else {}
            text = p.finish("build" if kind == "open" else "check", error=message, **kwargs)
        if kind in ("open", "missing", "changed"):
            self.assertEqual(self.match(r"--review (\w+)", text), "build")
            self.assertIn("verifier", text)
        else:
            self.assertIn("fresh review", text)
        if kind in ("saved", "closed", "crashed", "supplied"):
            self.assertTrue((self.root / self.named(text, f"{CHECK}/blocked.json")).is_file())
        p.review("fresh")
        p.finish()

    def damaged_review(self, message, field):
        p = self.p
        p.start()
        p.review()
        path = self.root / CHECK / ("review.json" if field == "report" else "job.json")
        data = job.load(path)
        if field == "report":
            del data["verdict"]
        else:
            data[field] = "builder" if field == "role" else ["elsewhere"]
        p.write(path, json.dumps(data))
        self.hard_stop(p.finish(error=message))
