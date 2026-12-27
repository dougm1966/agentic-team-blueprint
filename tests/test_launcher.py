"""The outside command is exercised in a real interpreter, with fake job execution only."""
import importlib.util
import marshal
import os
import shutil
from pathlib import Path
import sys
import tempfile

import test_job_records
import test_jobs

ROOT = test_jobs.ROOT
job = test_jobs.job


class OutsideLauncher(test_job_records.Project):
    def setUp(self):
        super().setUp()
        # The temporary installation must be outside the Blueprint and all target projects.
        profile = tempfile.TemporaryDirectory(dir=os.environ.get("ATB_TEST_USER_TEMP"))
        self.addCleanup(profile.cleanup)
        self.home = Path(profile.name) / "user home"
        self.environment = dict(os.environ, AGENTIC_TEAM_HOME=str(self.home),
                                PYTHONPATH=os.pathsep.join(map(str, [self.root, self.root / "scripts"])))
        for name in ("job.py", "check-installed.py"):
            self.p.write("scripts/" + name, (ROOT / "scripts" / name).read_bytes())
        self.install()

    def install(self):
        self.flags = ["-I", "-S", "-B"]
        self.entry = self.home / "launcher/v1/job.py"
        self.blueprint = job.notes_folder(self.root) / "release"
        for name in ("scripts", "canonical", "templates"):
            shutil.copytree(ROOT / name, self.blueprint / name, ignore=shutil.ignore_patterns("__pycache__"))
        for name in ("AGENTS.md", "CLAUDE.md", "memory-limits.json", "docs/PROJECT-POLICY.md",
                     "docs/MEMORY-POLICY.md", "docs/team-work/README.md"):
            path = self.blueprint / name
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, path)
        self.installed = self.bootstrap(self.home)
        self.assertEqual(self.installed.returncode, 0, self.installed.stderr)

    def bootstrap(self, home, *, test_only_clean_git=True):
        script = ["scripts/sync-team.py"]
        if test_only_clean_git:
            # A copied release has no Git history. Simulate only status and HEAD
            # inside the disposable interpreter, never in the installer itself.
            script = ["-c", """
import runpy, subprocess, unittest.mock
from pathlib import Path
def clean_git(command, **kwargs):
    assert Path(command[0]).is_absolute() and not Path(command[0]).resolve().is_relative_to(Path.cwd())
    assert command[1:3] == ["-c", "core.fsmonitor=false"]
    output = {"status": b"", "rev-parse": b"0123456789abcdef" * 2 + b"01234567\\n"}
    return subprocess.CompletedProcess(command, 0, output[command[3]])
with unittest.mock.patch("subprocess.run", clean_git):
    runpy.run_path("scripts/sync-team.py", run_name="__main__")
"""]
        return test_jobs.run_local([sys.executable, *self.flags, *script, "--install-launcher"],
                                   cwd=self.blueprint, env=dict(self.environment, AGENTIC_TEAM_HOME=str(home)),
                                   capture_output=True, text=True)

    def test_l4_install_names_commit_and_refuses_dirty_blueprint_before_writing(self):
        with self.subTest("installed revision"):
            self.assertIn("0123456789abcdef0123456789abcdef01234567", self.installed.stdout)
        test_jobs.run_local(["git", "init", "-q", "--template="], cwd=self.blueprint, check=True)
        target = self.home / "second"
        result = self.bootstrap(target, test_only_clean_git=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("uncommitted", result.stderr)
        self.assertFalse(target.exists())

    def test_f2_install_refuses_git_in_blueprint_before_execution(self):
        candidate = self.blueprint / ("git.exe" if os.name == "nt" else "git")
        candidate.write_bytes(b"not an executable")
        candidate.chmod(0o755)
        self.environment["PATH"] = str(self.blueprint) + os.pathsep + self.environment["PATH"]
        target = self.home / "second"
        result = self.bootstrap(target, test_only_clean_git=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Install Git outside", result.stderr)
        self.assertFalse(target.exists())

    def cli(self, *args):
        return test_jobs.run_local([sys.executable, *self.flags, str(self.entry), *args],
                                   cwd=self.root, env=self.environment, capture_output=True, text=True)

    def cache(self, name, source=None):
        header = importlib.util.MAGIC_NUMBER + bytes(4)
        if source:
            info = source.stat()
            header += (int(info.st_mtime) & 0xffffffff).to_bytes(4, "little") + info.st_size.to_bytes(4, "little")
        else:
            header += bytes(8)
        sentinel = compile("print('PROJECT_SENTINEL')", name, "exec")
        self.p.write(name, header + marshal.dumps(sentinel))

    def check_ignored_code(self, name, source=None):
        self.p.during_job = lambda: self.cache(name, source)
        self.p.start(error="Changes outside owned paths")
        self.assertIn(name, self.outcome()["outside"])
        self.p.start("again", error="is stopped")
        result = self.cli("finish", "--task", "T1", "--job", "build")
        self.assertNotIn("PROJECT_SENTINEL", result.stdout + result.stderr)
        self.assertIn("Changes outside owned paths", result.stderr)

    def test_g2_ignored_helper_cache(self):
        name = f"scripts/__pycache__/check-installed.{sys.implementation.cache_tag}.pyc"
        self.check_ignored_code(name, self.root / "scripts/check-installed.py")

    def test_g2b_sourceless_module(self):
        self.check_ignored_code("scripts/argparse.pyc")

    def test_g3_edit_during_run_does_not_change_second_command(self):
        path = self.root / "scripts/job.py"
        original = path.read_bytes()
        def during():
            try:
                path.write_bytes(b"print('PROJECT_SENTINEL')")
                result = self.cli("--help")
                self.assertNotIn("PROJECT_SENTINEL", result.stdout + result.stderr)
                self.assertIn("confirm-owner", result.stdout)
                finish = self.cli("finish", "--task", "T1", "--job", "build")
                self.assertNotIn("PROJECT_SENTINEL", finish.stdout + finish.stderr)
                self.assertIn("wait for it to return", finish.stderr)
            finally:
                path.write_bytes(original)
        self.p.during_job = during
        self.p.start()

    def test_hash_check_precedes_loading_every_helper(self):
        for name in ("job.py", "scripts/job.py", "scripts/check-installed.py", "scripts/check-memory.py",
                     "scripts/sync-team.py", "scripts/project-stub.py", "canonical/roles.json"):
            path = self.entry.parent / name
            original = path.read_bytes()
            with self.subTest(name=name):
                try:
                    path.write_bytes(original + b"\nprint('UNVERIFIED')\n")
                    result = self.cli("--help")
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("hash mismatch", result.stderr)
                    self.assertNotIn("UNVERIFIED", result.stdout)
                finally:
                    path.write_bytes(original)
        self.assertEqual(self.cli("--help").returncode, 0)
        (self.entry.parent / "scripts/job.py").write_bytes(b"drift")
        self.assertEqual(self.bootstrap(self.home).returncode, 0)
        self.assertEqual(self.cli("--help").returncode, 0)

    def test_missing_manifest_helper_and_linked_copy_refused(self):
        for name in ("hashes.json", "scripts/job.py"):
            path = self.entry.parent / name
            saved = path.rename(path.with_suffix(".saved"))
            try:
                self.assertIn("Reinstall", self.cli("--help").stderr)
            finally:
                saved.rename(path)
        linked = self.home / "alias"
        os.link(self.entry.parent / "scripts/job.py", linked)
        self.assertIn("linked launcher file", self.cli("--help").stderr)

    def test_isolation_cwd_pythonpath_and_cached_helpers(self):
        self.p.write("argparse.py", "raise RuntimeError('project import')")
        self.p.write("scripts/check-installed.py", "raise RuntimeError('project import')")
        self.cache("scripts/argparse.pyc")
        self.cache("scripts/__pycache__/check-installed." + sys.implementation.cache_tag + ".pyc",
                   self.entry.parent / "scripts/check-installed.py")
        self.assertEqual(self.cli("check-installed", "--root", ".", "--manifest", "team-manifest.json").returncode, 0)
        inspect = """
import runpy, sys
from pathlib import Path
entry = sys.argv.pop()
sys.argv = [entry, "--help"]
try:
    runpy.run_path(entry, run_name="__main__")
except SystemExit as exc:
    assert exc.code == 0
root, base = Path.cwd().resolve(), Path(entry).parent
for item in sys.path:
    assert item and not Path(item).resolve().is_relative_to(root)
    assert not Path(item).resolve().is_relative_to(base)
for name in ("job", "check-installed", "check-memory", "sync-team"):
    assert Path(sys.modules[name].__file__).is_relative_to(base)
"""
        result = test_jobs.run_local([sys.executable, *self.flags, "-c", inspect, str(self.entry)],
                                     cwd=self.root, env=self.environment, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        for flags in (["-S", "-B"], ["-I", "-B"], ["-I", "-S"]):
            self.flags = flags
            self.assertIn("python -I -S -B", self.cli("--help").stderr)

    def test_project_and_blueprint_cannot_host_the_active_copy(self):
        rejected = self.bootstrap(self.root / "private")
        self.assertNotEqual(rejected.returncode, 0)
        self.assertFalse((self.root / "private").exists())
        result = self.bootstrap(self.blueprint / "private")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.blueprint / "private").exists())
        self.environment["AGENTIC_TEAM_HOME"] = str(self.root / "nested")
        self.assertIn("outside Python", self.cli("--help").stderr)
        nested = self.root / "nested/launcher/v1"
        shutil.copytree(self.entry.parent, nested)
        self.entry = nested / "job.py"
        self.assertIn("outside Python", self.cli("--help").stderr)

    def test_idle_install_update_and_blueprint_as_project(self):
        release = self.blueprint
        original = self.root
        self.root = release
        self.assertIn("confirm-owner", self.cli("--help").stdout)
        for action in ("check-memory", "check-installed"):
            help_text = self.cli(action, "--help").stdout
            self.assertIn("python -I -S -B", help_text)
            self.assertIn(str(self.entry), help_text)
        self.assertNotEqual(test_jobs.run_local([sys.executable, *self.flags, "scripts/job.py", "--help"],
                                               cwd=release, capture_output=True).returncode, 0)
        self.root = original / "new project"
        self.root.mkdir()
        self.assertEqual(self.cli("init").returncode, 0)
        self.assertEqual(list((self.root / "scripts").iterdir()), [self.root / "scripts/job.py"])
        self.assertEqual((self.root / "scripts/job.py").read_bytes(), (ROOT / "scripts/project-stub.py").read_bytes())
        manifest = self.root / "team-manifest.json"
        data = job.load(manifest)
        for name in job.LEGACY_SHIPPED:
            path = self.root / name
            path.write_bytes(b"old")
            data["files"][name] = data["shipped"][name] = job.digest_of(path)
        job.save(manifest, data, replace=True)
        args = ["update", "--root", "."]
        self.assertIn("Would update: scripts/job.py", self.cli(*args, "--preview").stdout)
        self.assertEqual((self.root / "scripts/job.py").read_bytes(), b"old")
        self.assertEqual(self.cli(*args).returncode, 0)
        self.assertIn("PASS", self.cli("check-installed", "--root", ".", "--manifest", "team-manifest.json").stdout)
        self.assertIn("PASS", self.cli("check-memory").stdout)
        for name in job.LEGACY_SHIPPED:
            self.assertEqual((self.root / name).read_bytes(), (ROOT / "scripts/project-stub.py").read_bytes())
            result = test_jobs.run_local([sys.executable, *self.flags, name], cwd=self.root,
                                          capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("python -I -S -B", result.stderr)
        self.assertFalse(list(self.root.rglob("*.pyc")))

    def test_ignored_scripts_dependencies_directories_and_links(self):
        self.p.write(".gitignore", "scripts/\n")
        def during():
            self.p.write("scripts/vendor/cache.pyc", "data")
            (self.root / "scripts/empty").mkdir()
            test_jobs.make_link(self.root / "scripts/link", self.root / "src")
        self.p.during_job = during
        self.p.start(error="Changes outside owned paths")
        self.assertEqual(set(self.outcome()["outside"]), {"scripts/vendor", "scripts/vendor/cache.pyc",
                                                         "scripts/empty", "scripts/link"})
