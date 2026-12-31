import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

from test_setup import Project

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


class ModelQuestionTests(Project):
    def setUp(self) -> None:
        super().setUp()
        self.env["CODEX_HOME"] = str(self.base / "no-codex-settings")
        self.run_setup("init", "--root", ".")
        self.manifest = self.project / "team-manifest.json"
        self.guide = self.project / "docs/team-work/README.md"
        self.initial_guide = self.guide.read_text(encoding="utf-8")
        self.initial_roles = {
            path: path.read_text(encoding="utf-8")
            for path in self.project.glob(".*/agents/team-*")
        }

    def approve(self, path: Path, text: str) -> None:
        path.write_text(text, encoding="utf-8", newline="\n")
        record = json.loads(self.manifest.read_text(encoding="utf-8"))
        name = path.relative_to(self.project).as_posix()
        record["files"][name] = hashlib.sha256(path.read_bytes()).hexdigest()
        self.manifest.write_text(json.dumps(record), encoding="utf-8")

    def choose_models(self, app: str) -> None:
        guide = self.initial_guide.replace("ACTIVE LEAD: UNSET", f"ACTIVE LEAD: {app}")
        guide = guide.replace("ACTIVE ROUTE: UNSET", "ACTIVE ROUTE: single-app")
        guide = guide.replace("SECURITY APP: Claude", f"SECURITY APP: {app}")
        for current in ("UNSET", "Claude"):
            guide = guide.replace(f"| {current} | UNSET |", f"| {app} | test-model |")
        self.approve(self.guide, guide)
        for path, text in self.initial_roles.items():
            if path.parent.parent.name == f".{app.lower()}":
                text = text.replace("MODEL_ID_REQUIRED", "test-model")
            self.approve(path, text)

    def open_lines(self) -> list[str]:
        output = self.run_setup("check-installed", "--root", ".", "--manifest", self.manifest.name)
        self.assertIn("PASS:", output)
        return [line for line in output.splitlines() if line.startswith("OPEN:")]

    def assert_open_for(self, role: str) -> None:
        lines = self.open_lines()
        self.assertEqual(len(lines), 1, lines)
        self.assertRegex(lines[0], rf"\b{role}\b")

    def test_single_app_ignores_unused_role_placeholders(self) -> None:
        for app in ("Codex", "Claude"):
            with self.subTest(app=app):
                self.choose_models(app)
                self.assertEqual(self.open_lines(), [])

    def test_unset_row_or_used_app_placeholder_names_role(self) -> None:
        self.choose_models("Codex")
        guide = self.guide.read_text(encoding="utf-8")
        with self.subTest(missing="model table row"):
            self.approve(self.guide, guide.replace("| Architect | Codex | test-model |",
                                                   "| Architect | UNSET | UNSET |"))
            self.assert_open_for("architect")
        with self.subTest(missing="role file for the only Claude row"):
            blended = guide.replace("ACTIVE ROUTE: single-app", "ACTIVE ROUTE: blended")
            self.approve(self.guide, blended.replace("| Verifier | Codex | test-model |",
                                                     "| Verifier | Claude | test-model |"))
            for path, text in self.initial_roles.items():
                if path.suffix == ".md" and path.stem != "team-verifier":
                    self.approve(path, text.replace("MODEL_ID_REQUIRED", "test-model"))
            self.assert_open_for("verifier")

    def test_claude_code_row_with_placeholder_names_role(self) -> None:
        self.choose_models("Codex")
        guide = self.guide.read_text(encoding="utf-8")
        guide = guide.replace("ACTIVE ROUTE: single-app", "ACTIVE ROUTE: blended")
        self.approve(self.guide, guide.replace("| Verifier | Codex | test-model |",
                                               "| Verifier | Claude Code | test-model |"))
        self.assert_open_for("verifier")

    def test_missing_model_table_still_asks_for_models(self) -> None:
        self.choose_models("Codex")
        guide = self.guide.read_text(encoding="utf-8")
        before, table, after = guide.partition("| Role | Tool/application |")
        self.assertTrue(table)
        self.approve(self.guide, before + after.split("\n\n", 1)[1])
        self.assertTrue(self.open_lines())

    def test_fresh_setup_asks_for_models(self) -> None:
        self.assertTrue(self.open_lines())

    def test_a6_unused_codex_roles_in_a_blended_team(self):
        self.choose_models("Codex")
        guide = self.guide.read_text(encoding="utf-8")
        guide = guide.replace("ACTIVE ROUTE: single-app", "ACTIVE ROUTE: blended")
        guide = guide.replace("SECURITY APP: Codex", "SECURITY APP: Claude")
        for row in ("Security builder", "Security & Privacy Reviewer", "Auditor"):
            guide = guide.replace(f"| {row} | Codex |", f"| {row} | Claude |")
        self.approve(self.guide, guide)
        unused = {"team-security-reviewer", "team-auditor"}
        for path, text in self.initial_roles.items():
            if path.suffix == ".md":
                self.approve(path, text.replace("MODEL_ID_REQUIRED", "test-model"))
            elif path.stem in unused:
                self.approve(path, text)
        output = self.run_setup("check-installed", "--root", ".", "--manifest", self.manifest.name)
        self.assertIn("PASS:", output)
        self.assertNotIn("OPEN:", output)
        notes = [line for line in output.splitlines() if "not used" in line.lower()]
        self.assertEqual(len(notes), 1, output)
        for name in ("Codex", "security-reviewer", "auditor", "model table"):
            self.assertIn(name.lower(), notes[0].lower())

    def test_a7_used_codex_placeholder_and_unset_row_still_ask(self):
        self.choose_models("Codex")
        role = self.project / ".codex/agents/team-architect.toml"
        self.approve(role, self.initial_roles[role])
        with self.subTest(reason="Codex is selected"):
            self.assert_open_for("architect")
        self.approve(role, self.initial_roles[role].replace("MODEL_ID_REQUIRED", "test-model"))
        guide = self.guide.read_text(encoding="utf-8")
        self.approve(self.guide, guide.replace("| Architect | Codex | test-model |", "| Architect | UNSET | UNSET |"))
        with self.subTest(reason="unset row"):
            self.assert_open_for("architect")

    def test_a8_active_route_accepts_only_the_three_supported_values(self):
        for route in ("blended", "single-app", "UNSET", "both"):
            with self.subTest(route=route):
                self.approve(self.guide, self.initial_guide.replace("ACTIVE ROUTE: UNSET", f"ACTIVE ROUTE: {route}"))
                args = ("check-installed", "--root", ".", "--manifest", self.manifest.name)
                if route == "both":
                    output = self.run_setup(*args, code=1)
                    for name in ("ACTIVE ROUTE", "blended", "single-app", "UNSET"):
                        self.assertIn(name, output)
                else:
                    self.assertIn("PASS:", self.run_setup(*args))


if __name__ == "__main__":
    unittest.main()
