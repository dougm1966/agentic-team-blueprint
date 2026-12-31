#!/usr/bin/env python3
"""Set up or update an approved project, or run and check a job from its root."""
import sys

if __name__ == "__main__":
    sys.exit('STOP: From the project root use python -I -S -B "$HOME/.agentic-team/launcher/v1/job.py"')

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, contextmanager
from contextvars import ContextVar
import functools
import hashlib
import importlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import tempfile
import time
import tomllib

installed = importlib.import_module("check-installed")

launcher_command = installed.launcher_command
local = installed.local
read_text = installed.read_text
identifier = installed.identifier
REVIEWERS = {"verifier", "security-reviewer"}
READ_ONLY = REVIEWERS | {"architect", "auditor"}
LIMITS = ("No push, deploy, install, commit or network. Delete only explicitly approved owned files. "
          "Never commit, even as builder. If a provider flags a request, stop, tell the owner, "
          "and never reword or resend it.")
FEATURES = ("plugins", "apps", "browser_use", "computer_use", "remote_plugin", "hooks")
# Project settings that only shape the answer. Everything else can add access or run commands.
CODEX_SETTINGS = {"model", "model_reasoning_effort", "model_reasoning_summary", "model_verbosity"}
LABEL = "not cross-model"
REASON = "SAME-APP REASON"  # recorded with each job that another provider did not check
ONE_APP, USAGE, SECURITY_APP = "one app", "other app out of usage", "security app"
DEFAULT_SKILLS = installed.ROLE_SKILLS | {"blueprint-audit", "engineering-quality", "security-privacy-review", "independent-verification"}
DEPENDENCIES = {".venv", "venv", "node_modules", "vendor"}
# Python tools rewrite these during a review. Tracked copies are still compared.
CACHE_FILE = re.compile(r"/(?:__pycache__/[^/]+\.pyc|\.(?:pytest|mypy|ruff)_cache/.+)$")
CACHE_IGNORE = re.compile(r"(?:^|/)\.(?:pytest|mypy|ruff)_cache/\.gitignore$")
REVIEW_RECORDS = ("review.json", "blocked.json", "stale.json")
GUIDE = installed.GUIDE
OWNER_STOP = "Hard stop. The owner must decide how to restore a trusted state before retrying."
# Names that usually hold secrets or lend out a sign-in. Dropped unless the job's own tool uses them.
SECRET_NAME = re.compile(
    r"(?:^|_)(?:KEYS?|SECRETS?|TOKENS?|PASS|PASSWORD|PASSWD|PASSPHRASE|CREDENTIALS?|PAT|AUTH|DSN|ASKPASS"
    r"|APIKEY|ACCESSKEY|AUTHTOKEN)(?:_|$)"
    r"|(?:DATABASE|DB|POSTGRES\w*|MYSQL|MONGO\w*|REDIS|AMQP)_UR[IL]$|CONNECTION_?STRING"
    r"|^GIT_CONFIG_(?:COUNT|KEY|VALUE|PARAMETERS)", re.I)
TOOL_NAMES = {"claude": ("ANTHROPIC_", "CLAUDE_"), "codex": ("OPENAI_", "CODEX_", "AZURE_OPENAI_")}
CLAUDE_CLOUDS = {"CLAUDE_CODE_USE_BEDROCK": "AWS_", "CLAUDE_CODE_USE_VERTEX": "GOOGLE_",
                 "CLAUDE_CODE_USE_FOUNDRY": "AZURE_"}
HANDOFF_STUB = (b"# Current handoff\n\nNo jobs started.\n\n"
                b"A handoff is not done until the receiver confirms it here with a dated line:\n"
                b"`Received YYYY-MM-DD, <role>: <what was received>`.\n")
JOB_RECORDS = "docs/team-work/*/jobs/"
RECORD = re.compile(r"(?:^|/)docs/team-work/[^/]+/jobs/", re.I)
STAGED = ".staged-"
KILLED = {"exit": 1, "ended": 0, "outside": None}
UNDECIDED = "OWNER DECISION"
JOB_IGNORES = ("docs/team-work/.jobs.lock", JOB_RECORDS, "__pycache__/", "*.pyc")
MODEL_ID = installed.MODEL_ID
# Exact scripts from the first launcher version, whose init did not record shipped hashes.
LEGACY_SHIPPED = {
    "scripts/job.py": "3329111284488c453d585280c1285ff2b75731c54ef6a14a7928adf23530403f",
    "scripts/check-installed.py": "8740dc200f946e9e2f9dbcdd6f742bc5a009c99127cf4698e3247fd61ca76aec",
    "scripts/check-memory.py": "682f1f990449fe6c8fa36b3cba193a512e8f681b5e8707f11502e9b3864e31e5",
}


class JobFailed(ValueError):
    """The job ended without a usable result."""


class MissingSkills(ValueError):
    """An otherwise complete report omits a required skill name."""


class InvalidCheck(ValueError):
    """A Check line in the supplied brief needs correction."""


def locate(name: str) -> str | None:
    # On Windows only .exe files start safely with an argument list.
    return shutil.which(name + ".exe" if os.name == "nt" else name)


def outside_project(name: str, found: str, root: Path) -> str:
    path = Path(os.path.abspath(found))
    if any(place.is_relative_to(root) for place in (path, path.parent.resolve() / path.name, path.resolve())):
        raise ValueError(f"The {name} program sits inside the project, where a job could change it. "
                         f"Use a copy installed outside the project: {found}")
    return str(path)


@functools.lru_cache(maxsize=None)
def program(name: str, root: Path) -> str:
    """Resolve a tool once per run and keep using that full path."""
    found = locate(name)
    if not found:
        raise ValueError(f"Install {name} and add it to PATH{' as an .exe' if os.name == 'nt' else ''}.")
    return outside_project(name, found, root)


def job_environment(tool: str, report: bool = False) -> dict:
    """Pass the environment on without variables that look like secrets for something else."""
    keep = TOOL_NAMES[tool]
    if tool == "claude":
        keep += tuple(prefix for flag, prefix in CLAUDE_CLOUDS.items() if os.environ.get(flag))
    dropped = sorted(name for name in os.environ if SECRET_NAME.search(name) and not name.upper().startswith(keep))
    if report and dropped:
        print("Variables not passed to the job:", json.dumps(dropped))
    return {name: value for name, value in os.environ.items() if name not in dropped}


def security_review(role: str, security: str) -> bool:
    return role == "security-reviewer" or (role == "verifier" and security == "yes")


TOOLS = ("claude", "codex")


def security_app(guide: str) -> str:
    """The one app that does security work. A guide without the line keeps the original choice, Claude."""
    values = re.findall(r"^SECURITY APP: (.+)$", guide, re.M)
    if not values:
        return "claude"
    app = values[0].strip().lower()
    if len(values) != 1 or app not in TOOLS:
        raise ValueError("Set one SECURITY APP in the team guide: Claude or Codex.")
    return app


def check_security_tool(job: dict) -> None:
    # Records saved before the setting existed have no entry and keep Claude.
    app = (job.get("route") or {}).get("SECURITY APP", "claude")
    if job["tool"] != app and (job["security"] == "yes" or job["role"] == "security-reviewer"):
        name, other = app.capitalize(), next(tool for tool in TOOLS if tool != app).capitalize()
        raise ValueError(f"Use {name} for every role with --security yes, and for every security review. "
                         f"No route or fallback changes this. A {other} lead can start these {name} jobs, "
                         f"but a security manager job needs a {name} lead.")


def routing(root: Path, role: str, tool: str, model: str, security: str, fallback: str | None = None) -> dict:
    guide = read_text(local(root, GUIDE))
    try:
        if role is None:
            return {"SECURITY APP": security_app(guide)}
        return check_route(guide, role, tool, model, security, fallback)
    except ValueError as exc:
        raise ValueError(f"{exc} Check {GUIDE} with the owner. After any approved edit, "
                         f"update its hash in {installed.MANIFEST} if listed.") from None


def check_route(guide: str, role: str, tool: str, model: str, security: str, reason: str | None = None) -> dict:
    settings = {}
    for key in ("ACTIVE LEAD", "ACTIVE ROUTE", "SINGLE-APP FALLBACK"):
        values = re.findall(rf"^{key}: (.+)$", guide, re.M)
        if len(values) != 1:
            raise ValueError(f"Set one {key} in the team guide.")
        settings[key] = values[0].strip().lower()
    lead, route, fallback = settings.values()
    secure = settings["SECURITY APP"] = security_app(guide)
    secure_name = secure.capitalize()
    if lead not in ("codex", "claude") or route not in ("single-app", "blended"):
        raise ValueError("Set an approved lead and single-app or blended route. UNSET stops launcher jobs.")
    if fallback not in ("on", "off"):
        raise ValueError("Set SINGLE-APP FALLBACK to ON or OFF.")
    usage = reason == "usage"
    if usage and (route != "blended" or fallback != "on" or security == "yes" or not MODEL_ID.fullmatch(model)
                  or model.upper() in ("UNSET", "MODEL_ID_REQUIRED")):
        raise ValueError("Use --fallback usage only on a blended route with SINGLE-APP FALLBACK: ON, when the other app "
                         "is out of usage, and with a real model in this app's role file. Security work waits for "
                         "the security app.")
    required = {*installed.CORE_ROLES, "security builder"}
    rows = {}
    for name, columns in installed.routing_rows(guide):
        if name in rows or len(columns) != 4:
            raise ValueError(f"Fix the routing row for {name}.")
        rows[name] = (columns[1].lower(), columns[2])
    # The Auditor row counts only for an Auditor job, so a five-role project keeps working.
    rows = {name: row for name, row in rows.items() if name != "auditor" or role == "auditor"}
    if set(rows) - {"auditor"} != required or role not in {*rows, "builder"} or any(
            app not in ("codex", "claude") or not MODEL_ID.fullmatch(value)
            or value.upper() in ("UNSET", "MODEL_ID_REQUIRED") for app, value in rows.values()):
        raise ValueError("Model not chosen yet: ask the owner. Set the approved tool and exact model for every row, "
                         "including Security builder, in the team guide. For the question to ask, run "
                         f"{launcher_command()} check-installed --root . --manifest team-manifest.json")
    if rows["security-reviewer"][0] != secure:
        raise ValueError(f"Set the security reviewer to {secure_name} in the team guide.")
    if rows["security builder"][0] != secure:
        raise ValueError(f"Set Security builder to {secure_name} in the team guide.")
    if security == "yes":
        if role == "manager" and lead != secure:
            raise ValueError(f"A security manager job needs a {secure_name} lead. Ask the owner to switch the lead first.")
        for row in ("verifier", *(["architect"] if role == "architect" else [])):
            if rows[row][0] != secure:
                raise ValueError(f"Set the {row} to {secure_name} for --security yes.")
    selected = "security builder" if role == "builder" and security == "yes" else role
    if rows["manager"][0] != lead or (rows[selected] != (tool, model) and not usage):
        raise ValueError(f"Match the approved lead, tool and model for {selected}.")
    for row, (app, _) in rows.items():
        if row == "security builder" or security_review(row, security) or (
                security == "yes" and row == "architect"):
            continue
        if route == "single-app" and app != lead:
            raise ValueError(f"Use the lead tool for single-app roles except {secure_name} security work.")
        if route == "blended" and row in REVIEWERS and app == rows["builder"][0]:
            raise ValueError("Use the other tool for blended reviews. Get approval for single-app first.")
        if route == "blended" and row == "auditor" and app == lead:
            raise ValueError("Give the Auditor the other tool from the lead. Get approval for single-app first.")
    if role == "auditor" and model.casefold() == rows["manager"][1].casefold():
        raise ValueError("Use a different model from the lead for the Auditor.")
    if route == "single-app" or usage:
        settings[REASON] = USAGE if usage else ONE_APP
    return settings


def codex_servers(codex: str, flags: list[str]) -> dict:
    result = subprocess.run([codex, *flags, "mcp", "list", "--json"], env=job_environment("codex"),
                            capture_output=True, check=True, timeout=30)
    try:
        rows = json.loads(result.stdout)
    except ValueError:
        raise ValueError(f"Check that codex mcp list --json returns valid JSON. {OWNER_STOP}") from None
    if not isinstance(rows, list):
        raise ValueError(f"Expected a JSON list from codex mcp list --json. {OWNER_STOP}")
    servers = {}
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("name"), str):
            raise ValueError(f"Check the Codex MCP server names and enabled flags in codex mcp list --json. {OWNER_STOP}")
        name = row["name"]
        if not name.strip() or name in servers or type(row.get("enabled")) is not bool:
            raise ValueError(f"Check the Codex MCP server names and enabled flags in codex mcp list --json. {OWNER_STOP}")
        servers[name] = row["enabled"]
    return servers


def check_features(codex: str, flags: list[str]) -> None:
    result = subprocess.run([codex, *flags, "features", "list"], env=job_environment("codex"),
                            capture_output=True, check=True, timeout=30)
    for feature in FEATURES:
        rows = [line.split() for line in result.stdout.decode().splitlines()
                if line.split()[:1] == [feature]]
        if len(rows) != 1 or rows[0][-1] != "false":
            raise ValueError(f"Verify Codex {feature} is disabled before running. {OWNER_STOP}")


def claude_checks(brief: str, root: Path | None = None) -> list[str]:
    """Grant exact commands, never a shell prefix or arbitrary brief text."""
    root = root or Path.cwd().resolve()
    checks = re.findall(r"^Check:[ \t]*(.*)$", brief, re.M)
    for line in checks:
        match = re.fullmatch(
                r"(?:npm|pnpm|yarn) (?:run )?(?:test|lint|type-?check|types)"
                r"|(?:python3? (?:-B )?-m (?:unittest|pytest)|pytest|ruff check|mypy|pyright|eslint|tsc --noEmit)"
                r"(?P<args>(?: (?:-[qvs]|--verbose|--quiet|[a-zA-Z0-9_./][a-zA-Z0-9_./-]*))*)"
                r"|git (?:status|diff|log|show|ls-files)(?: (?:--(?:short|stat|check|cached|staged|name-only|oneline)|-\d+))*"
                r"(?: --(?P<paths>(?: [a-zA-Z0-9_./][a-zA-Z0-9_./-]*)+))?"
                r"|git rev-parse HEAD", line)
        if not match:
            raise InvalidCheck(f"Unsupported Check: {line}. Name one test, lint, type or read-only Git check per line.")
        for token in (match["args"] or match["paths"] or "").split():
            path = PurePosixPath(token)
            if token.startswith("-") or not path.parts:
                continue
            try:
                local(root, path.as_posix())
            except ValueError as exc:
                raise InvalidCheck(f"Invalid Check: {exc}") from None
    return [f"Bash({line})" for line in checks]


def check_claude_settings(root: Path) -> None:
    # Claude loads project settings from disk, even before they are added to Git.
    path = local(root, ".claude/settings.json")
    if not path.exists():
        return
    class Pairs(list):
        """Distinguish JSON objects from arrays and retain duplicate keys."""

    try:
        settings = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=Pairs)
        if not isinstance(settings, Pairs):
            raise ValueError
    except (ValueError, RecursionError):
        raise ValueError("Restore .claude/settings.json as a valid UTF-8 JSON object.") from None
    refused = set()
    seen = set()
    for key, value in settings:
        if key != "permissions" or not isinstance(value, Pairs):
            refused.add(key)
            continue
        if key in seen:
            refused.add(key)
        seen.add(key)
        for field, rules in value:
            name = "permissions." + field
            if (field not in ("deny", "ask") or name in seen or type(rules) is not list
                    or not all(isinstance(rule, str) for rule in rules)):
                refused.add(name)
            seen.add(name)
    if refused:
        raise ValueError(f"Remove or correct these keys in .claude/settings.json: {json.dumps(sorted(refused))}. "
                         "Keep only permissions.deny and permissions.ask as lists of strings, each once. "
                         "Other settings can run commands automatically or change the job. Retry preview.")


def codex_folders(root: Path) -> list[Path]:
    """Codex can read .codex in every folder from the Git root down to the project."""
    user = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    for index, folder in enumerate((root, *root.parents)):
        if (folder / ".git").exists():
            return [root, *(place for place in list(root.parents)[:index] if place / ".codex" != user)]
    return [root]


def check_codex_settings(root: Path) -> None:
    for folder in codex_folders(root):
        where = "" if folder == root else f" in the parent folder {folder.name}"
        path = local(folder, ".codex/config.toml")
        if path.exists():
            try:
                settings = tomllib.loads(path.read_text(encoding="utf-8-sig"))
            except (ValueError, RecursionError):
                raise ValueError(f"Restore .codex/config.toml{where} as valid UTF-8 TOML.") from None
            refused = sorted(key for key, value in settings.items()
                             if key not in CODEX_SETTINGS or not isinstance(value, str))
            if refused:
                raise ValueError(f"Remove or correct these keys in .codex/config.toml{where}: {json.dumps(refused)}. "
                                 f"Keep only {', '.join(sorted(CODEX_SETTINGS))} as strings. "
                                 "Other settings can add access or run commands. Retry preview.")
        hooks = local(folder, ".codex/hooks.json")
        if hooks.exists() and installed.read_json(hooks):
            raise ValueError(f"Remove .codex/hooks.json{where}. Hooks run commands automatically. Retry preview.")
        rules = local(folder, ".codex/rules")
        if rules.exists() and (not rules.is_dir() or any(rules.iterdir())):
            raise ValueError(f"Remove the files in .codex/rules{where}. They can approve commands. Retry preview.")


def check_python(checks: list[str], root: Path) -> None:
    """A named check runs the python found on PATH."""
    for name in sorted({line.split()[0] for line in checks} & {"python", "python3"}):
        found = locate(name)
        if found:
            outside_project(name, found, root)


def command(tool: str, role: str, model: str, brief: str = "", *, root: Path | None = None) -> list[str]:
    # Validate named checks before any tool preflight, even when the role gets no Bash grants.
    root = root or Path.cwd().resolve()
    declared = claude_checks(brief, root)
    if tool == "claude":
        check_claude_settings(root)
        checks = declared if role in ("builder", "verifier") else []
        check_python([rule[5:-1] for rule in checks], root)
        tools = "Read,Grep,Glob" + (",Edit,Write" if role not in READ_ONLY else "")
        # Read rules also cover Grep and Glob. Edit rules also cover Write.
        files = ["Read(./**)", *(["Edit(./**)"] if role not in READ_ONLY else [])]
        denied = ("docker", "docker-compose", "git commit", "git add", "git rm", "git mv", "git restore",
                  "git checkout", "git switch", "git branch", "git tag", "git worktree", "git config",
                  "git merge", "git rebase", "git revert", "git cherry-pick", "git apply", "git update-ref",
                  "git push", "git reset", "git clean", "git stash", "rm", "rmdir", "del", "mv",
                  "npm publish", "pnpm publish", "yarn publish", "npm uninstall", "pnpm remove", "yarn remove",
                  "npm install", "npm i", "npm ci", "pnpm install", "pnpm add", "yarn install", "yarn add",
                  "pip install", "python -m pip install", "curl", "wget", "ssh", "scp", "git fetch", "git pull", "git clone")
        # Deny rules win over the Read(./**) grant. Environment files usually hold real secrets.
        secrets = ("Read(./.env)", "Read(./.env.*)", "Read(./**/.env)", "Read(./**/.env.*)")
        deny_flags = ["--disallowedTools", *secrets, *((f"Bash({name}:*)" for name in denied) if checks else ())]
        return [program("claude", root), "--print", "--setting-sources", "user,project", "--agent", f"team-{role}", "--model", model,
                "--tools", tools + (",Bash" if checks else ""),
                "--allowedTools", *files, *checks, *deny_flags,
                "--permission-mode", "dontAsk", "--strict-mcp-config",
                "--mcp-config", '{"mcpServers":{}}']
    sandbox = "read-only" if role in READ_ONLY else "workspace-write"
    check_codex_settings(root)
    codex = program("codex", root)
    flags = ["--ask-for-approval", "never", "--sandbox", sandbox,
             "-c", "sandbox_workspace_write.network_access=false",
             "-c", "sandbox_workspace_write.writable_roots=[]",
             "-c", 'web_search="disabled"',
             "-c", "shell_environment_policy.ignore_default_excludes=false",
             "-c", "plugins={}", "-c", "apps={}"]
    for feature in FEATURES:
        flags.extend(["--disable", feature])
    configured = codex_servers(codex, flags)
    print("Configured Codex MCP servers:", json.dumps(configured))
    for name in configured:
        key = name if re.fullmatch(r"[a-zA-Z0-9_-]+", name) else json.dumps(name, ensure_ascii=False)
        flags.extend(["-c", f"mcp_servers.{key}.enabled=false"])
    effective = codex_servers(codex, flags)
    enabled = [name for name, active in effective.items() if active]
    if enabled:
        raise ValueError(f"Disable these Codex MCP servers before running: {enabled}. {OWNER_STOP}")
    check_features(codex, flags)
    return [codex, *flags, "exec", "--ignore-rules", "--model", model, "-"]


@contextmanager
def lock(root: Path, path: Path | None = None, *, probe: bool = False):
    """Hold an OS lock until close. A probe never waits for a running launcher."""
    path = path or local(root, f"{installed.TEAM}/.jobs.lock")
    with path.open("a+b") as handle:
        deadline = time.monotonic() + 0.5
        while True:
            try:
                if os.name == "nt":
                    import msvcrt
                    handle.seek(0)
                    msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError:
                if probe:
                    yield False
                    return
                if time.monotonic() >= deadline:
                    raise ValueError(f"Try again after the other job releases the lock on {path}.") from None
                time.sleep(0.05)
        yield True


def notes_folder(root: Path) -> Path:
    home = Path(os.environ.get("AGENTIC_TEAM_HOME") or Path.home() / ".agentic-team")
    base = Path(os.environ.get("AGENTIC_TEAM_LEDGER") or home / "records").resolve()
    if base.is_relative_to(root):
        raise ValueError("Set AGENTIC_TEAM_LEDGER to the same folder outside the project for every launcher. "
                         "Restore trusted notes there before retrying.")
    return base


def run_folder(root: Path) -> Path:
    key = hashlib.sha256(root.as_posix().casefold().encode()).hexdigest()
    directory = notes_folder(root) / key
    if directory.resolve() != directory:
        raise ValueError("Restore the unlinked project notes folder under AGENTIC_TEAM_LEDGER before retrying.")
    return directory


def running_jobs(root: Path) -> dict[str, str]:
    """Discover launchers even if their entire project job directory disappears."""
    active = {}
    for path in sorted(run_folder(root).glob("*.lock")):
        with lock(root, path, probe=True) as free:
            if not free:
                task, name, mode = path.stem.split(".")
                active[f"{task}/{name}"] = mode
    return active


def grants_checks(job: dict) -> bool:
    command = job["command"]
    return job["tool"] == "claude" and "Bash" in command[command.index("--tools") + 1].split(",")


def approved_checks(job: dict) -> list[str]:
    """The exact commands this job was granted, read from its own saved command."""
    if not grants_checks(job):
        return []
    command = job["command"]
    granted = command[command.index("--allowedTools") + 1:command.index("--disallowedTools")]
    return [rule[5:-1] for rule in granted if rule.startswith("Bash(")]


def run_check(root: Path, line: str, tool: str) -> int | None:
    """Run one approved check. None means the launcher could not start it."""
    words = line.split()
    # Check lines hold only fixed words and plain paths, so a Windows script wrapper is safe here.
    found = locate(words[0]) or shutil.which(words[0])
    try:
        return subprocess.run([outside_project(words[0], found, root), *words[1:]], cwd=root,
                              env=job_environment(tool), stdin=subprocess.DEVNULL,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
    except (OSError, ValueError, TypeError):
        return None


def run_checks(root: Path, job: dict) -> list[dict]:
    """Rerun the approved checks so the result does not rest on the job's own report."""
    results = []
    for line in approved_checks(job):
        results.append({"command": line, "exit": run_check(root, line, job["tool"])})
        print(f"Launcher check: {line} -> exit {results[-1]['exit']}", flush=True)
    return results


def ledger(path: Path, digest: str) -> Path | None:
    """Name the note, kept outside the project, that says the launcher wrote these bytes."""
    if not RECORD.search(path.as_posix()):
        return None
    base = run_folder(path.parents[5])
    key = f"{path.resolve().as_posix().casefold()}\0{digest}"
    return base / hashlib.sha256(key.encode()).hexdigest()


def publish(path: Path, content: bytes, replace: bool = False) -> None:
    """Appear whole or not at all. Never overwrite unless the launcher is correcting its own record."""
    digest = hashlib.sha256(content).hexdigest()
    note = ledger(path, digest)
    if not note:
        write_atomic(path, content, replace)
        return
    root = path.parents[5]
    with record_lock(root) as index:
        new_folder = not path.parent.exists()
        if new_folder:
            path.parent.mkdir(parents=True, exist_ok=True)
        write_atomic(path, content, replace)
        note.touch()
        view = CHECKED.get()
        if view is not None and root == view[0]:
            view[1][path] = content
        state = expected_records(index)
        if state is not None:
            rel = path.relative_to(root).as_posix()
            state["paths"][rel] = stamp(path, digest)
            for parent in (path.parent, path.parent.parent):
                key = parent.relative_to(root).as_posix()
                if parent == path.parent or new_folder or key not in state["folders"]:
                    state["folders"][key] = parent.stat().st_mtime_ns
            save(index, state, replace=True)


LOCKED_INDEX = ContextVar("locked_index", default=None)


@contextmanager
def record_lock(root: Path):
    """Serialize scans with publication. A returning launcher publishes under the same lock."""
    index = run_folder(root) / "expected.json"
    if LOCKED_INDEX.get() == index:
        yield index
        return
    index.parent.mkdir(parents=True, exist_ok=True)
    with lock(root, index.with_name("records.guard")):
        token = LOCKED_INDEX.set(index)
        try:
            yield index
        finally:
            LOCKED_INDEX.reset(token)


def expected_records(index: Path) -> dict | None:
    """Never substitute the current project listing for a lost active baseline."""
    try:
        state = load(index)
    except ValueError:
        return None
    if not all(isinstance(state.get(key), dict) for key in ("paths", "folders", "observed", "open")):
        return None
    return state


def write_atomic(path: Path, content: bytes, replace: bool) -> None:
    handle = tempfile.NamedTemporaryFile(dir=path.parent, prefix=STAGED, delete=False)
    staged = Path(handle.name)
    try:
        with handle:
            handle.write(content)
        if replace:
            staged.replace(path)
        elif os.name == "nt":
            staged.rename(path)
        else:
            os.link(staged, path)
    finally:
        staged.unlink(missing_ok=True)


def save(path: Path, data: dict, replace: bool = False) -> None:
    publish(path, json.dumps(data, indent=2, ensure_ascii=False).encode("utf-8"), replace)


# A gate reads only its own checked directory listing and bytes. Nested calls and
# simultaneous launchers must never share the current decision's view.
CHECKED = ContextVar("checked_records", default=None)


def record_bytes(path: Path) -> bytes:
    view = CHECKED.get()
    if view is not None and path.is_relative_to(view[0]) and RECORD.match(path.relative_to(view[0]).as_posix()):
        return view[1].get(path, b"")
    return path.read_bytes()


def load(path: Path) -> dict:
    if CHECKED.get() is not None and RECORD.search(path.as_posix()):
        return installed.read_json(path, content=record_bytes(path))
    return installed.read_json(path)


def present(path: Path) -> bool:
    view = CHECKED.get()
    return path in view[1] if view is not None else path.is_file()


def listed(base: Path, pattern: str):
    view = CHECKED.get()
    if view is None:
        yield from base.glob(pattern)
        return
    depth = len(pattern.split("/"))
    for path in view[1]:
        if path.is_relative_to(base):
            rel = path.relative_to(base)
            if len(rel.parts) == depth and rel.match(pattern):
                yield path


def job_directories(root: Path):
    return sorted({path.parent for path in listed(root / installed.TEAM, "*/jobs/*/*")})


@contextmanager
def use_records(root: Path, content: dict):
    token = CHECKED.set((root, content))
    try:
        yield
    finally:
        CHECKED.reset(token)


@contextmanager
def checked_records(root: Path):
    content = {}
    active = confirm_records(root, content)
    with use_records(root, content):
        yield active


def check_spelling(parent: Path, name: str) -> None:
    """IDs ignore case everywhere, so a project behaves the same on Windows and Linux."""
    if not parent.is_dir():
        return
    found = sorted(entry.name for entry in os.scandir(parent)
                   if entry.is_dir() and entry.name.casefold() == name.casefold())
    if len(found) > 1:
        raise ValueError(f"Folders differ only by case: {', '.join(found)}. Use a new ID.")
    if found and found[0] != name:
        raise ValueError(f"IDs ignore case. Use the existing spelling {found[0]} instead of {name}, "
                         "or choose a different ID.")


def folder(root: Path, task: str, job: str) -> Path:
    path = local(root, f"{installed.TEAM}/{identifier(task)}/jobs/{identifier(job)}")
    check_spelling(path.parents[2], task)
    check_spelling(path.parent, job)
    return path


def digest_of(path: Path) -> str | None:
    return hashlib.sha256(record_bytes(path)).hexdigest() if present(path) else None


def stamp(path: Path, digest: str) -> list:
    """Also detect replacements and edits undone before the next comparison."""
    info = path.stat(follow_symlinks=False)
    return [digest, info.st_ino, info.st_mtime_ns, info.st_ctime_ns]


def record_snapshot(root: Path, content: dict) -> dict:
    """Keep exact spelling from scandir, even on case-insensitive file systems."""
    files = {}
    if not local(root, installed.TEAM).is_dir():
        return files
    for rel, entry, link in installed.walk(root, installed.TEAM):
        if link:
            files[rel] = ["link"]
        elif RECORD.search(rel) and not entry.name.startswith(STAGED) and entry.is_file(follow_symlinks=False):
            path = root / rel
            try:
                raw = path.read_bytes()
                files[rel] = stamp(path, hashlib.sha256(raw).hexdigest())
            except FileNotFoundError:
                # It vanished after enumeration. Leave it out of both views.
                continue
            content[path] = raw
    return files


def folder_times(root: Path, files: dict) -> dict:
    """Only jobs/ and its job folders are reserved exclusively for records."""
    parents = {parent for rel, value in files.items() if value != ["link"]
               for parent in (PurePosixPath(rel).parent, PurePosixPath(rel).parent.parent)}
    return {parent.as_posix(): (root / parent).stat().st_mtime_ns for parent in parents}


def differences(root: Path, state: dict, current: dict) -> dict:
    """A missing path or a restored original is an incident, not a tainted original hash."""
    expected = state["paths"]
    changes = {}
    for rel in expected.keys() | current.keys():
        old, new = expected.get(rel), current.get(rel)
        if old != new:
            changes[rel] = new[0] if new and (not old or old[0] != new[0]) else None
    # Renaming a file away and back need not change its timestamps on Windows.
    # If only the parent changed, name all records that may have been moved.
    for parent, modified in folder_times(root, current).items():
        if modified != state["folders"].get(parent) and not any(p.startswith(parent + "/") for p in changes):
            changes.update({p: None for p in expected if p.startswith(parent + "/")})
    return changes


def check_notes(root: Path) -> set[str]:
    return {p.name for p in run_folder(root).iterdir() if re.fullmatch("[0-9a-f]{64}", p.name)}


def record_changes(root: Path, job: dict, before: dict, notes: set | None, content: dict) -> dict:
    """Compare against all publications, including those made by later launchers."""
    index = run_folder(root) / "expected.json"
    state = expected_records(index)
    after = record_snapshot(root, content)
    if state is None:
        changed = {"outside notes/expected.json": None}
        changed.update(differences(root, before, after))
    else:
        baseline = before if notes is not None else state
        changed = state["observed"] | differences(root, baseline, after)
    if notes is not None:
        # No other launcher may publish while granted commands run. Preserve
        # unexpected notes under inert names so they cannot grant credit later.
        current = check_notes(root)
        for name in current ^ notes:
            changed[f"outside notes/{name}"] = None
        for name in current - notes:
            path = index.parent / name
            path.rename(path.with_suffix(f".untrusted-{time.time_ns()}"))
    # Nothing can have reviewed a job that has not returned.
    jobs = root / installed.TEAM / job["task"] / "jobs"
    for path in listed(jobs, "*/review.json"):
        if reviews(path.parent, job["job"]):
            rel = path.relative_to(root).as_posix()
            changed[rel] = after[rel][0]
    return changed


def reviews(directory: Path, job: str) -> bool:
    try:
        return str(load(directory / "job.json").get("review")).casefold() == job.casefold()
    except ValueError:
        return False


def killed_record(path: Path, content: bytes) -> bool:
    try:
        data = installed.read_json(path, content=content)
        return data == KILLED and type(data["exit"]) is int and type(data["ended"]) is int
    except ValueError:
        return False


def outcome_of(path: Path) -> dict:
    """Name the damaged exit record. It can block every task, so say how to get past it."""
    try:
        return load(path)
    except ValueError as exc:
        name = path.relative_to(path.parents[5]).as_posix()
        raise ValueError(f"{exc} Restore {name} from a trusted copy. If its launcher was cut short, confirm the job "
                         f"has stopped and the owner saves {json.dumps(KILLED, separators=(',', ':'))} there "
                         "instead. Then retry.") from None


def stopped_by(directory: Path) -> Path | None:
    """Name the record that puts this job under a hard stop."""
    end = directory / "exit.json"
    if present(end):
        outcome = outcome_of(end)
        if outcome != KILLED and outcome.get("outside") != []:
            return end
    return directory / "stop.json" if present(directory / "stop.json") else None


def changed_records(root: Path) -> dict:
    """Collect the job records that any returned job changed, with the bytes it left."""
    changed = {}
    for path in listed(root / installed.TEAM, "*/jobs/*/exit.json"):
        for rel, digest in (outcome_of(path).get("records") or {}).items():
            changed.setdefault(rel, set()).add(digest)
    return changed


def tainted(root: Path, directory: Path, changed: dict) -> list[str]:
    """A record still holding what another job left there proves nothing."""
    prefix = directory.relative_to(root).as_posix().casefold() + "/"
    return sorted(rel for rel, digests in changed.items()
                  if rel.casefold().startswith(prefix) and digest_of(root / rel) in digests)


def decision_digest(root: Path, source: Path, changed: dict) -> str | None:
    """The owner's decision names the exact record it answers, so it cannot be written in advance."""
    path = source.parent / "owner.json"
    digest = digest_of(path)
    if not digest or digest in changed.get(path.relative_to(root).as_posix(), ()):
        return None
    try:
        data = load(path)
    except ValueError:
        return None
    reason = data.get("decision")
    if (data.get("stop") == digest_of(source) and isinstance(reason, str)
            and reason.strip() not in ("", UNDECIDED) and digest == digest_of(path)):
        return digest
    return None


def run_state(index: Path, active: dict) -> dict | None:
    """After first dispatch, a lost list is never evidence of an idle project."""
    state = expected_records(index)
    if state is None and (active or index.with_name("expected.required").exists()):
        wait = f"Wait for {', '.join(active)} to return. " if active else ""
        raise ValueError(f"{wait}The outside expected.json list is missing or damaged. Preserve the evidence. "
                         "Restore the trusted outside list and notes before retrying. Never rebuild from the project.")
    return state


def interrupted(root: Path, state: dict, current: dict, active: dict, args=None) -> None:
    """Only an idle owner may close an abandoned run, after restoring every expected record."""
    name = min(state["open"].keys() - active.keys())
    task, job = name.split("/")
    directory = folder(root, task, job)
    prefix = directory.relative_to(root).as_posix()
    owner = directory / "owner.json"
    end = directory / "exit.json"
    expected = state["paths"]
    source = end if f"{prefix}/exit.json" in expected else directory / "running.json"
    problems = {rel for rel, value in expected.items()
                if rel not in current or current[rel][0] != value[0]}
    extras = current.keys() - expected.keys() - {f"{prefix}/owner.json"}
    if f"{prefix}/exit.json" in extras and killed_record(end, record_bytes(end)):
        extras.remove(f"{prefix}/exit.json")
    problems.update(extras)
    for rel, value in expected.items():
        path = root / rel
        if path.name == "owner.json" or (path.name == "exit.json" and killed_record(path, record_bytes(path))):
            continue
        if value == ["link"] or not ledger(path, value[0]).is_file():
            problems.add(rel)
    message = (f"Open run {name}. Wait for all jobs, confirm it has stopped and check for leftover processes. "
               "Preserve evidence and restore trusted records and notes. ")
    if problems or active:
        raise ValueError(message + "Retry when idle. Missing, changed or unexpected: "
                         + ", ".join(sorted(problems or active.keys())) + completion_warning(root, state["observed"]))
    digest = decision_digest(root, source, changed_records(root))
    if not digest:
        payload = json.dumps({"stop": digest_of(source), "decision": UNDECIDED}, separators=(",", ":"))
        raise ValueError(message + f"The owner saves {payload} as {prefix}/owner.json, replacing {UNDECIDED} "
                         "with the decision. Retry for the confirm-owner command.")
    if not args or (args.task, args.job, args.sha256) != (task, job, digest):
        if source == end and (records := outcome_of(end).get("records")):
            message += f"It changed job records: {', '.join(sorted(records))}. "
        raise ValueError(message + "After checking the decision, the owner runs "
                         f"{launcher_command()} confirm-owner --task {task} --job {job} --sha256 {digest}")
    if source != end:
        save(end, KILLED, replace=present(end))
    ledger(owner, digest).touch()
    index = run_folder(root) / "expected.json"
    # Re-read after publication. Never discard the baseline of another interrupted run.
    updated = load(index)
    updated["paths"][f"{prefix}/owner.json"] = stamp(owner, digest)
    del updated["open"][name]
    save(index, updated, replace=True)
    print(f"Confirmed the owner decision for {name}. Run {finish_command(task, job)}")


def confirm_owner(root: Path, args: argparse.Namespace) -> None:
    """Only the owner runs this separate step, after checking the exact decision."""
    with lock(root):
        active = running_jobs(root)
        if active:
            raise ValueError(f"Wait for {', '.join(active)} to return. Confirm owner decisions only when idle.")
        with record_lock(root) as index:
            state = run_state(index, active)
            if state and state["open"]:
                content = {}
                current = record_snapshot(root, content)
                with use_records(root, content):
                    interrupted(root, state, current, active, args)
                return
        with checked_records(root):
            directory = folder(root, args.task, args.job)
            source = stopped_by(directory)
            digest = decision_digest(root, source, changed_records(root)) if source else None
            confirmed = digest and digest == args.sha256 and ledger(source, digest_of(source)).is_file()
            # Only originals have an expected hash. A job may also have added
            # untrusted files that the owner has since set aside.
            records = outcome_of(source).get("records") if confirmed and source.name == "exit.json" else {}
            expected = state["paths"] if state else {}
            missing = sorted(rel for rel in records or {}
                             if rel in expected and digest_of(root / rel) != expected[rel][0])
            if missing:
                raise ValueError("Restore missing or changed records before confirming: " + ", ".join(missing))
        if not confirmed:
            raise ValueError(f"Check {args.task}/{args.job} owner.json against the original launcher stop. "
                             "Restore trusted records, retry the stopped command and check the new confirmation "
                             "command before running it.")
        ledger(directory / "owner.json", digest).touch()
        print(f"Confirmed the owner decision for {args.task}/{args.job}. Retry the stopped operation.")


def completion_warning(root: Path, records: dict) -> str:
    """A changed review can invalidate an earlier completion, even if its target was erased."""
    tasks = {name.split("/")[2].casefold() for name in records if RECORD.match(name)}
    if not tasks:
        return ""
    names = {f"{path.parents[2].name}/{path.parent.name}"
             for path in listed(root / installed.TEAM, "*/jobs/*/complete.json")
             if path.parents[2].name.casefold() in tasks}
    for rel in records:
        if RECORD.match(rel) and rel.casefold().endswith("/complete.json"):
            names.add(f"{rel.split('/')[2]}/{rel.split('/')[4]}")
    return f" Check for wrongly completed jobs before relying on them: {', '.join(sorted(names))}." if names else ""


def stop_advice(source: Path) -> str:
    root = source.parents[5]
    payload = json.dumps({"stop": digest_of(source), "decision": UNDECIDED}, separators=(",", ":"))
    target = (source.parent / "owner.json").relative_to(root).as_posix()
    warning = completion_warning(root, load(source).get("records") or {}).strip()
    advice = (f"Hard stop. No new job on this task starts until the owner decides. Preserve the evidence. "
            f"The owner restores a trusted state, then while no job is running saves {payload} as {target}, "
            f"replacing {UNDECIDED} with the decision. Preview a new job on this task to get the confirm-owner command.")
    return f"{warning} {advice}" if warning else advice


def check_stops(root: Path, task: str, active: dict) -> None:
    """Changed job records stop every task. Other stray changes stop their own task."""
    changed = changed_records(root)
    for directory in job_directories(root):
        source = stopped_by(directory)
        if not source:
            continue
        records = load(source).get("records") if source.name == "exit.json" else None
        if records or directory.parents[1].name.casefold() == task.casefold():
            name = f"{directory.parents[1].name}/{directory.name}"
            what = f" It changed job records: {', '.join(sorted(records))}." if records else ""
            digest = decision_digest(root, source, changed)
            if digest:
                if active:
                    raise ValueError(f"Wait for {', '.join(active)} to return. Retry when idle to use the "
                                     f"owner decision for {name}.")
                if ledger(directory / "owner.json", digest).is_file():
                    continue
                raise ValueError(f"Job {name} is stopped.{what}{completion_warning(root, records or {})} "
                                 f"After checking the stop and owner.json, the owner confirms it while idle. Run "
                                 f"{launcher_command()} confirm-owner --task {directory.parents[1].name} "
                                 f"--job {directory.name} --sha256 {digest}")
            raise ValueError(f"Job {directory.parents[1].name}/{directory.name} is stopped.{what} "
                             f"{stop_advice(source)}")


def confirm_records(root: Path, content: dict | None = None, *, reset: bool = False) -> dict:
    """Validate the entire project and remember violations even if the paths return."""
    content = {} if content is None else content
    with record_lock(root) as index:
        active = running_jobs(root)
        current = record_snapshot(root, content)
        problems = {}
        state = run_state(index, active)
        if state and not state["open"] and not active:
            state = None
        if state:
            observed = differences(root, state, current)
            # An extra unconfirmed file is refused below. Only expected records
            # need a durable history when they disappear or change and return.
            problems = {rel: value for rel, value in observed.items() if rel in state["paths"]}
            if problems:
                state["observed"].update(problems)
                save(index, state, replace=True)
            problems = state["observed"]
            if state["open"].keys() - active.keys():
                with use_records(root, content):
                    interrupted(root, state, current, active)
        for name, mode in active.items():
            if mode == "check":
                raise ValueError(f"Wait for {name} to return before starting or finishing jobs. "
                                 "It has Check: commands and must run alone.")
            task, job = name.split("/")
            directory = root / installed.TEAM / task / "jobs" / job
            if ((directory / "exit.json") in content or (directory / "job.json") not in content
                    or (directory / "running.json") not in content):
                raise ValueError(f"Wait for {name} to return. Its launcher still holds the run lock. "
                                 "Then check its job records and retry.")
        if problems:
            raise ValueError(f"Wait for {', '.join(active)} to return. Missing or changed record: "
                             f"{min(problems)}.{completion_warning(root, problems)} Preserve the evidence, "
                             "restore trusted records and follow the owner's hard stop instructions before retrying.")
        unconfirmed = {}
        for rel, value in sorted(current.items()):
            path, digest = root / rel, value[0]
            note = ledger(path, digest) if digest != "link" else None
            if note and note.is_file() and (state is None or rel in state["paths"]):
                continue
            # A decision can only be used through check_stops after separate confirmation.
            if not active and digest != "link" and len(Path(rel).parts) == 6 and (
                    path.name == "owner.json" or (path.name == "exit.json" and killed_record(path, content[path]))):
                continue
            unconfirmed[rel] = digest
        if unconfirmed:
            reason = (f"{next(iter(unconfirmed))} is not confirmed as the launcher's."
                      f"{completion_warning(root, unconfirmed)}")
            if active:
                raise ValueError(f"Wait for {', '.join(active)} to return, then retry. {reason}")
            raise ValueError(f"Hard stop. {reason} Preserve the evidence. Restore the original "
                             "record and notes from a trusted copy or have the owner archive untrusted records "
                             "outside the project and recheck affected work before retrying.")
        if reset and not active:
            save(index, {"paths": current, "folders": folder_times(root, current),
                         "observed": {}, "open": {}}, replace=True)
            index.with_name("expected.required").touch()
        return active


def damaged(root: Path, directory: Path, reason: str) -> ValueError:
    """Record a damaged review so the stop holds for later jobs too."""
    source = directory / "stop.json"
    if not present(source):
        save(source, {"reason": reason})
    return ValueError(f"{reason} {stop_advice(source)}")


def protected_setting(name: str) -> bool:
    return installed.environment_file(name) or bool(
        re.search(r"(?:^|/)(?:\.claude/settings[^/]*\.json|\.codex/(?:config\.toml|hooks\.json|rules(?:/.*)?))$",
                  name, re.I))


def git_files(root: Path, *options: str) -> set[str]:
    result = subprocess.run([program("git", root), "-c", "core.fsmonitor=false", "ls-files", "-z", *options],
                            cwd=root, stdout=subprocess.PIPE, check=True)
    return set(os.fsdecode(result.stdout).split("\0"))


def snapshot_names(root: Path) -> set[str]:
    excludes = [f"--exclude={name}/" for name in DEPENDENCIES]
    names = git_files(root, "--cached", "--others", "--exclude-standard", *excludes)
    # Include sensitive settings even when the whole parent is ignored. Git lists names only.
    extra = git_files(root, "--others", "--", ":(glob,icase)**/.gitignore",
                      ":(glob,icase)**/.env", ":(glob,icase)**/.env.*",
                      ":(glob,icase)**/.claude/settings*.json", ":(glob,icase)**/.codex/config.toml",
                      ":(glob,icase)**/.codex/hooks.json", ":(glob,icase)**/.codex/rules/**")
    # Keep tracked and normally visible files from the first listing.
    return names | {name for name in extra if not CACHE_IGNORE.search(name)}


def owned_entries(root: Path, paths: list[str]) -> dict:
    """List everything in owned paths, including files Git ignores. Files to hash map to None."""
    files = {}
    caches = set()
    for name in paths:
        item = local(root, name)
        if not item.is_dir():
            files[name] = None if item.exists() else "missing"
            continue
        for rel, entry, link in installed.walk(root, name):
            if link:
                try:
                    files[rel] = "link:" + os.readlink(entry.path)
                except (OSError, ValueError):
                    raise ValueError(f"Cannot check this linked path. Own the files beside it by name: {rel}") from None
            elif entry.is_dir(follow_symlinks=False):
                if entry.name.casefold() == ".git":
                    raise ValueError(f"Owned path holds another Git repository. Own its inner paths by name: {rel}")
            elif entry.is_file(follow_symlinks=False):
                files[rel] = None
                if not contains("scripts", rel) and CACHE_FILE.search(rel[len(name):]):
                    caches.add(rel)
            else:
                raise ValueError(f"Cannot check this special file. Keep it outside owned paths: {rel}")
    if caches:
        tracked = {name.casefold() for name in git_files(root, "--cached")}
        for rel in caches:
            if rel.casefold() not in tracked:
                del files[rel]
    return files


def fingerprint(path: Path) -> str | int:
    if installed.environment_file(path.name):
        return path.stat().st_mtime_ns
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def owned_snapshot(root: Path, paths: list[str]) -> dict:
    files = owned_entries(root, paths)
    names = [name for name, value in files.items() if value is None]
    with ThreadPoolExecutor(max_workers=16) as pool:
        files.update(zip(names, pool.map(lambda name: fingerprint(root / name), names)))
    return files


def team_files(root: Path) -> set[str]:
    """Check the approvals even when the project's Git rules ignore them."""
    manifest = local(root, installed.MANIFEST)
    listed = load(manifest).get("files") if manifest.is_file() else None
    return {installed.MANIFEST, GUIDE, "scripts/job.py", *(listed if isinstance(listed, dict) else ())}


def snapshot(root: Path, paths: list[str] | None = None) -> dict:
    """Compare all owned content during review, or Git's working files across the project."""
    if paths is not None:
        return owned_snapshot(root, paths)
    files = {}
    # Git omits its own files and ignored scripts. Compare both trees directly.
    for tree in ("scripts", ".git/hooks"):
        if not local(root, tree).is_dir():
            continue
        if tree == ".git/hooks":
            files[tree] = "directory"
        for rel, entry, link in installed.walk(root, tree):
            if link:
                files[rel] = "link:" + os.readlink(entry.path)
            elif entry.is_dir(follow_symlinks=False):
                files[rel] = "directory"
            elif entry.is_file(follow_symlinks=False):
                files[rel] = fingerprint(root / rel)
            else:
                raise ValueError(f"Cannot compare special file under {tree}. Restore ordinary files: {rel}")
    for rel in snapshot_names(root) | team_files(root) | {".git/config", ".git/info/exclude"}:
        if rel in files:
            continue
        if not rel or rel.endswith("/"):
            continue
        dependencies = DEPENDENCIES.intersection(rel.split("/")[:-1])
        if dependencies and (dependencies & {".venv", "node_modules"}
                             or PurePosixPath(rel).name.casefold() != ".gitignore"):
            continue
        # Job records are compared separately, against what the launcher wrote.
        if rel == f"{installed.TEAM}/.jobs.lock" or RECORD.match(rel):
            continue
        try:
            item = local(root, rel)
        except installed.LinkedPath:
            continue
        if not item.is_file():
            continue
        files[rel] = fingerprint(item)
    return files


def changed_names(before: dict, after: dict) -> str:
    names = sorted(name for name in before.keys() | after.keys() if before.get(name) != after.get(name))
    return ", ".join(names[:5]) + (f" and {len(names) - 5} more" if len(names) > 5 else "")


def contains(owner: str, name: str) -> bool:
    return name.casefold() == owner.casefold() or name.casefold().startswith(owner.casefold() + "/")


def check_scope(root: Path, job: dict, before: dict, current: dict, started: int, records: dict) -> list[str]:
    allowed = [] if job["role"] in READ_ONLY else list(job["owned"])
    directory = root / installed.TEAM / job["task"] / "jobs" / job["job"]
    for path in listed(root / installed.TEAM, "*/jobs/*/running.json"):
        if path.parent == directory or any((path.parent / name).relative_to(root).as_posix() in records
                                           for name in ("running.json", "job.json", "exit.json")):
            continue
        end = path.parent / "exit.json"
        if present(end) and load(end).get("ended", 0) < started:
            continue
        record = load(path.parent / "job.json")
        if record["role"] not in READ_ONLY:
            allowed.extend(record["owned"])
    return sorted(name for name in before.keys() | current.keys()
                  if before.get(name) != current.get(name)
                  and (protected_setting(name) or not any(contains(owner, name) for owner in allowed)))


def overlaps(first: str, second: str) -> bool:
    left, right = first.casefold().split("/"), second.casefold().split("/")
    length = min(len(left), len(right))
    return left[:length] == right[:length]


def refuse_running(root: Path) -> None:
    active = running_jobs(root)
    if active:
        raise ValueError(f"Wait for {', '.join(active)} to return before updating. Retry the update when idle.")
    confirm_records(root)
    for path in local(root, installed.TEAM).glob("*/jobs/*/running.json"):
        if not (path.parent / "exit.json").exists():
            record = {"task": path.parents[2].name, "job": path.parent.name}
            raise ValueError(f"Wait for {record['task']}/{record['job']} to return before updating. {killed_hint(record)}")


def killed_hint(record: dict) -> str:
    task, name = record["task"], record["job"]
    return ('If it was killed, first confirm it has stopped. The owner can then save '
            '{"exit":1,"ended":0,"outside":null} as '
            f'{installed.TEAM}/{task}/jobs/{name}/exit.json. See docs/GUIDE.md in the Blueprint folder. '
            f'Run {finish_command(task, name)}')


def check_ownership(root: Path, job: dict) -> None:
    for directory in job_directories(root):
        path = directory / "job.json"
        if not present(path) and not any(present(directory / name) for name in (
                "running.json", "exit.json", *REVIEW_RECORDS)):
            continue
        with installed.job_context(root, path.parent):
            other = recorded(local(root, path.relative_to(root).as_posix()).parent)
        end = path.parent / "exit.json"
        # The launcher's own copy survives a job that edits its job.json.
        security = (load(end).get("security") if present(end) else None) or other["security"]
        if other["task"].casefold() == job["task"].casefold() and security != job["security"]:
            raise ValueError(f"Use the same security classification for the whole task. "
                             f"Check --security against {path.relative_to(root).as_posix()}.")
        if not present(path.parent / "running.json") or present(path.parent / "exit.json"):
            continue
        if any(overlaps(a, b) for a in job["owned"] for b in other["owned"]):
            raise ValueError(f"Wait for {other['task']}/{other['job']} to release overlapping paths. {killed_hint(other)}")


def recorded(directory: Path) -> dict:
    record = load(directory / "job.json")
    if (str(record["job"]).casefold() != directory.name.casefold()
            or str(record["task"]).casefold() != directory.parent.parent.name.casefold()):
        raise ValueError("Job and task IDs must match the recorded directory.")
    if record.get("role") not in installed.ROLES or record.get("security") not in ("yes", "no"):
        raise ValueError("Fix the recorded role and security classification.")
    if not isinstance(record.get("owned"), list) or not record["owned"] or not all(
            isinstance(path, str) and path for path in record["owned"]):
        raise ValueError("Missing or invalid owned paths in job.json.")
    check_security_tool(record)
    return record


def returned(directory: Path) -> dict:
    record = recorded(directory)
    started = present(directory / "running.json")
    if not started or not present(directory / "exit.json"):
        hint = f" {killed_hint(record)}" if started else " Repeat the original start command with --run."
        raise ValueError(f"Run {record['job']} and wait for it to return first.{hint}")
    outcome = load(directory / "exit.json")
    code = outcome.get("exit")
    if type(code) is not int or code != 0:
        raise JobFailed(f"Job {record['job']} failed with exit code {code}. Check report.json. "
                        "If the provider flagged the request, stop and tell the owner. Otherwise start a new job ID."
                        + completion_warning(directory.parents[4], outcome.get("records") or {}))
    if outcome.get("outside") is None:
        raise JobFailed(f"Missing job exit scope check in exit.json. {stop_advice(directory / 'exit.json')}")
    if outcome["outside"] != []:
        raise JobFailed("Changes outside owned paths during the job: " + ", ".join(outcome["outside"]) + ". "
                        + stop_advice(directory / "exit.json"))
    return record


def review_route(job: dict, target: dict) -> None:
    check_security_tool(job)
    if job["role"] == "verifier" and job["model"].casefold() == target["model"].casefold():
        raise ValueError("Use an independent reviewer with a different model from the builder.")
    if job["tool"] != target["tool"]:
        return
    # Same provider on both sides. The reviewer's own record must carry the reason and the ON setting saved at its start.
    out_of_usage = job["route"].get(REASON) == USAGE and job["route"].get("SINGLE-APP FALLBACK") == "on"
    secure = security_review(job["role"], job["security"])
    if job["route"]["ACTIVE ROUTE"] != "single-app" and not secure and not out_of_usage:
        raise ValueError(f"Use a different tool for blended review. Check --tool against {GUIDE} with the owner.")
    job["label"] = LABEL
    job["route"].setdefault(REASON, ONE_APP if job["route"]["ACTIVE ROUTE"] == "single-app"
                            else SECURITY_APP if secure else USAGE)


def review_target(root: Path, job: dict) -> None:
    if (job["role"] in REVIEWERS) != bool(job["review"]):
        raise ValueError("Only reviewers use --review. Name the job they will check.")
    if not job["review"]:
        return
    if job["review"].casefold() == job["job"].casefold():
        raise ValueError("Self-review refused. Use a different job ID.")
    directory = folder(root, job["task"], job["review"])
    if not directory.is_dir():
        raise ValueError(f"Set --review to a returned job ID in {directory.parent.relative_to(root).as_posix()}.")
    target = returned(directory)
    if target["role"] in REVIEWERS or target["owned"] != job["owned"]:
        raise ValueError(f"Review the original job and use its exact owned paths. Match --review and --own to "
                         f"{installed.TEAM}/{job['task']}/jobs/{job['review']}/job.json.")
    review_route(job, target)
    job["content"] = snapshot(root, job["owned"])
    job["prior_blockers"] = sorted(blockers(root, job["task"], job["review"], job["role"]))


def blockers(root: Path, task: str, target: str, role: str) -> set[str]:
    jobs = folder(root, task, target).parent
    blocked = set()
    for path in listed(jobs, "*/blocked.json"):
        record = recorded(path.parent)
        if str(record["review"]).casefold() == target.casefold() and record["role"] == role:
            blocked.add(record["job"])
    return blocked


def finish_command(task: str, job: str) -> str:
    return f"{launcher_command()} finish --task {task} --job {job}"


def earlier_blockers(root: Path, job: dict) -> set[str]:
    """Share overlapping findings without granting a new job credit for another job's reviews."""
    jobs = folder(root, job["task"], job["job"]).parent
    changed = changed_records(root)
    for path in listed(jobs, "*/exit.json"):
        # A review another job tampered with can never be finished, so nothing waits for it.
        if tainted(root, path.parent, changed) or any(present(path.parent / name) for name in REVIEW_RECORDS):
            continue
        with installed.job_context(root, path.parent):
            review = recorded(local(root, path.relative_to(root).as_posix()).parent)
            if review["role"] not in REVIEWERS:
                continue
            target = review["review"]
            if target == job["review"] or present(folder(root, job["task"], target) / "complete.json"):
                continue
            if not any(overlaps(a, b) for a in job["owned"] for b in review["owned"]):
                continue
            if not installed.ROLE_SKILLS.issubset(review["skills"]) and returned_without_failure(root, path.parent):
                continue
            name = review["job"]
        raise ValueError(f"Finish review {name} first. Run {finish_command(job['task'], name)}")
    pending = {}
    for path in listed(jobs, "*/blocked.json"):
        with installed.job_context(root, path.parent):
            review = recorded(local(root, path.relative_to(root).as_posix()).parent)
            target = review["review"]
            if target == job["review"] or present(folder(root, job["task"], target) / "complete.json"):
                continue
            if any(overlaps(a, b) for a in job["owned"] for b in review["owned"]):
                pending[review["job"]] = (target, review["role"])
    if not pending:
        return set()
    for path in listed(jobs, "*/review.json"):
        review = recorded(local(root, path.relative_to(root).as_posix()).parent)
        if not installed.ROLE_SKILLS.issubset(review["skills"]):
            continue
        cleared = {name for name in review["prior_blockers"]
                   if pending.get(name) == (review["review"], review["role"])}
        if cleared and review["content"] == snapshot(root, review["owned"]):
            check_recorded_review(root, path)
            for name in cleared:
                del pending[name]
    return set(pending)


def prepare(root: Path, args: argparse.Namespace, active: dict) -> dict:
    program("git", root)
    if args.role == "auditor" and "blueprint-audit" not in args.skill:
        args.skill = [*args.skill, "blueprint-audit"]
    roles = installed.team(root, local(root, installed.MANIFEST), args.skill, args.role)
    role_path, model, required = roles[args.tool, f"team-{args.role}"]
    check_security_tool(vars(args) | {"route": routing(root, None, "", "", "")})
    skills = sorted(required | set(args.skill))
    owned = sorted(set(args.own))
    protected = team_files(root)
    for name in owned:
        path = local(root, name)
        if path.exists() and not (path.is_file() or path.is_dir()):
            raise ValueError(f"Use a file or directory for ownership: {name}")
        parts = name.casefold().split("/")
        if (overlaps(name, f"{installed.TEAM}/{args.task}/jobs")
                or (overlaps(name, installed.TEAM) and (parts[3:4] == ["jobs"] or (path / "jobs").exists()))):
            raise ValueError("Keep job records outside owned paths. Narrow --own to application files.")
        if ".git" in parts:
            raise ValueError("Keep Git's own files outside owned paths. Narrow --own to application files.")
        if any(overlaps(name, item) for item in protected):
            raise ValueError(f"Keep team files outside owned paths. Narrow --own {name} to application files.")
    owned_entries(root, owned)
    brief = read_text(local(root, args.brief))
    job = dict(task=args.task, job=args.job, role=args.role, tool=args.tool, model=model,
               skills=skills, owned=owned, brief=args.brief,
               security=args.security, review=args.review)
    check_stops(root, args.task, active)
    check_ownership(root, job)
    job["route"] = routing(root, args.role, args.tool, model, args.security, args.fallback)
    if job["route"].get(REASON):
        job["label"] = LABEL
    if job["route"].get(REASON) == USAGE:
        print("Fallback in use: the other app is out of usage. Tell the owner now and switch back when it returns.")
    review_target(root, job)
    if job.get("label") and LABEL not in brief.lower():
        raise ValueError(f"Label the brief 'not cross-model'. Edit {args.brief}.")
    skill_paths = "\n".join(f"- {name}: .agents/skills/{name}/SKILL.md" for name in skills)
    prompt = (f"Task {args.task}, job {args.job}, role team-{args.role}\n"
              f"Read the routing lines in docs/team-work/README.md and these skills in full:\n{skill_paths}\n"
              f"Owned paths: {json.dumps(owned)}\n{LIMITS}\n"
              f"Security relevant: {args.security}. Review target: {args.review or 'none'}.\n"
              f"Role file {role_path.relative_to(root).as_posix()}:\n{read_text(role_path)}\n"
              f"Brief {args.brief}:\n{brief}\n"
              "Return a JSON report with skills (names), tests (command and integer exit), "
              "no_tests (written reason if tests is empty), verdict (pass or fail), blocking "
              "(open findings list), findings and doc/skill fixes. "
              f'Include "task":"{args.task}" and "job":"{args.job}". Return only the JSON object. '
              "Stop at the brief boundary.")
    if job.get("label"):
        prompt += ' Include "label":"not cross-model".'
    findings = set(job.get("prior_blockers", []))
    if job["role"] == "builder" or job["role"] in REVIEWERS:
        findings.update(earlier_blockers(root, job))
    for prior in sorted(findings):
        prompt += f"\nCheck and resolve findings in {installed.TEAM}/{job['task']}/jobs/{prior}/blocked.json."
    job["prompt"] = prompt
    try:
        job["command"] = command(args.tool, args.role, model, brief, root=root)
    except InvalidCheck as exc:
        raise ValueError(f"{exc} Correct the Check line in {args.brief}.") from None
    if active and args.run and grants_checks(job):
        raise ValueError(f"Wait for {', '.join(active)} to return before running a job with Check: commands.")
    return job


def start(root: Path, args: argparse.Namespace) -> None:
    with ExitStack() as run:
        launch(root, args, run)


def launch(root: Path, args: argparse.Namespace, run: ExitStack) -> None:
    with lock(root):
        with checked_records(root) as active:
            directory = folder(root, args.task, args.job)
            job = prepare(root, args, active)
        # Tool preflight can take time while another launcher is running.
        content = {}
        confirm_records(root, content, reset=args.run)
        record = directory / "job.json"
        if record in content:
            if directory / "running.json" in content or installed.read_json(record, content=content[record]) != job:
                raise ValueError("Job already started or preview changed. Use a new job ID.")
        else:
            save(record, job)
        print(job["prompt"])
        print("Command (argument list):", json.dumps(job["command"]), flush=True)
        if not args.run:
            return
        mode = "check" if grants_checks(job) else "run"
        path = run_folder(root) / f"{args.task}.{args.job}.{mode}.lock"
        path.parent.mkdir(parents=True, exist_ok=True)
        run.enter_context(lock(root, path))
        started = time.time_ns()
        before = snapshot(root)
        save(directory / "running.json", {"pid": os.getpid(), "started": started})
        with record_lock(root) as index:
            records_before = load(index)
            name = f"{args.task}/{args.job}"
            records_before["open"][name] = started
            save(index, records_before, replace=True)
            notes = check_notes(root) if mode == "check" else None
    result = checks = None
    try:
        result = subprocess.run(job["command"], input=job["prompt"].encode("utf-8"),
                                cwd=root, env=job_environment(job["tool"], report=True), stdout=subprocess.PIPE)
        if result.returncode == 0:
            # Before the scope snapshot, so files a check writes count against this job.
            checks = run_checks(root, job)
    finally:
        # Even a failed launch must record its scope result. Scan application files
        # first so a gate during that scan cannot go unnoticed at return.
        code = result.returncode if result is not None else None
        outside = failed = None
        records = {}
        # The record comparison and exit publication must run even if the
        # application snapshot raises. A partial return leaves its outside mark.
        current = None
        try:
            current = snapshot(root)
        finally:
            with record_lock(root) as index:
                try:
                    content = {}
                    with use_records(root, content):
                        records = record_changes(root, job, records_before, notes, content)
                        if current is not None:
                            stray = check_scope(root, job, before, current, started, records)
                            outside = sorted({*stray, *records})
                    if result is not None:
                        report = local(root, (directory / "report.json").relative_to(root).as_posix())
                        fenced = re.fullmatch(rb"\s*```json\s+(.*?)\s*```\s*", result.stdout, re.S | re.I)
                        saved = fenced[1] if fenced and code == 0 else result.stdout
                        publish(report, saved, replace=report.relative_to(root).as_posix() in records)
                        # A check the launcher could not finish or start fails the job.
                        failed = output_failed(saved) or (code == 0 and (
                            checks is None or any(check["exit"] != 0 for check in checks)))
                finally:
                    end = local(root, (directory / "exit.json").relative_to(root).as_posix())
                    save(end, {"exit": code, "ended": time.time_ns(), "outside": outside,
                               "failed": failed, "security": job["security"], "records": records,
                               "checks": checks}, replace=True)
                    if outside is not None and "outside notes/expected.json" not in records:
                        state = load(index)
                        del state["open"][name]
                        save(index, state, replace=True)
                    run.close()
    returned(directory)
    print(f"Job returned. To check the saved report, run {finish_command(job['task'], job['job'])}")


def report_failed(report: dict) -> bool:
    tests = report.get("tests")
    return bool(report.get("blocking")) or (
        "verdict" in report and str(report["verdict"]).strip().lower() != "pass") or (
        isinstance(tests, list) and any(isinstance(test, dict) and type(test.get("exit")) is int
                                        and test["exit"] != 0 for test in tests))


def output_failed(output: bytes) -> bool:
    """Read a failure even when the reply was not a clean JSON object."""
    text = output.decode("utf-8-sig", errors="replace")
    conflicts = []

    def pairs(items: list) -> dict:
        data = dict(items)
        conflicts.extend(key for key, value in items if data[key] != value)
        return data

    try:
        report = json.loads(text, object_pairs_hook=pairs)
        if isinstance(report, dict):
            return bool(conflicts) or report_failed(report)
    except (ValueError, RecursionError):
        pass
    verdicts = re.findall(r"""\bverdict\b["'*_\s]*(?:[:=]|\bis\b)["'*_\s]*(\w+)""", text, re.I)
    return any(value.lower() not in ("pass", "passed") for value in verdicts) or bool(
        re.search(r"""["']blocking["']\s*:\s*\[\s*[^\]\s]|["']exit["']\s*:\s*-?0*[1-9]""", text, re.I))


def validate_report(job: dict, report: dict) -> None:
    if report.get("task") != job["task"] or report.get("job") != job["job"]:
        raise ValueError(f'Give the report its own IDs: "task":"{job["task"]}","job":"{job["job"]}". '
                         "A report from another job does not count.")
    used = report.get("skills")
    if not isinstance(used, list) or not all(isinstance(name, str) for name in used):
        raise ValueError("List skills used in the report.")
    # Older job records may predate a skill required of every role.
    missing = (installed.ROLE_SKILLS | set(job["skills"])) - set(used)
    tests = report.get("tests")
    if not isinstance(tests, list):
        raise ValueError("Give a tests list with commands and exit codes.")
    reason = report.get("no_tests")
    if not tests and (not isinstance(reason, str) or not reason.strip()):
        raise ValueError("Explain why no tests apply in no_tests.")
    for test in tests:
        if not isinstance(test, dict) or not isinstance(test.get("command"), str) or not test["command"].strip() or type(test.get("exit")) is not int:
            raise ValueError("Give each test a command and integer exit code.")
        if test["exit"] != 0:
            raise ValueError("Fix failed tests and rerun them with exit code 0 before finishing.")
    if (job.get("label") or job["route"]["ACTIVE ROUTE"] == "single-app") and report.get("label") != LABEL:
        raise ValueError("Label the report 'not cross-model'.")
    if report.get("blocking") != [] or report.get("verdict") != "pass":
        raise ValueError("Missing pass verdict or unresolved blocking findings. Never invent a pass.")
    if missing:
        raise MissingSkills(f"Job {job['job']}: Report missing required skills: {sorted(missing)}.")


def check_recorded_review(root: Path, path: Path) -> None:
    try:
        validate_report(returned(path.parent), load(path))
    except ValueError as exc:
        reason = f"Invalid recorded review in {path.relative_to(root).as_posix()}. {exc}"
        raise damaged(root, path.parent, reason) from None


def legacy_report_passed(saved: Path) -> bool:
    try:
        report = load(saved)
    except ValueError:
        return False
    return report.get("verdict") == "pass" and report.get("blocking") == [] and not report_failed(report)


def returned_without_failure(root: Path, directory: Path) -> bool:
    """A failed or still-running legacy review must go through finish to account for blockers."""
    if not present(directory / "exit.json"):
        return False
    try:
        returned(directory)
    except JobFailed:
        return False
    saved = local(root, (directory / "report.json").relative_to(root).as_posix())
    return not load(directory / "exit.json").get("failed") and legacy_report_passed(saved)


def check_reviews(root: Path, job: dict) -> None:
    needed = {"verifier"}
    if job["security"] == "yes":
        needed.add("security-reviewer")
    jobs = folder(root, job["task"], job["job"]).parent
    unfinished = []
    legacy = []
    stale = []
    changed = changed_records(root)
    for path in listed(jobs, "*/job.json"):
        if tainted(root, path.parent, changed):
            continue
        review = load(local(root, path.relative_to(root).as_posix()))
        if (review.get("review") != job["job"] or not present(path.parent / "running.json")
                or any(present(path.parent / name) for name in REVIEW_RECORDS)):
            continue
        if not installed.ROLE_SKILLS.issubset(review["skills"]) and returned_without_failure(root, path.parent):
            legacy.append(review["job"])
            continue
        unfinished.append(path.parent.name)
    if unfinished:
        commands = "\n".join(finish_command(job["task"], name) for name in sorted(unfinished))
        raise ValueError(f"Finish every review that was started for this job first. Run:\n{commands}")
    current = snapshot(root, job["owned"])
    open_findings = {role: blockers(root, job["task"], job["job"], role) for role in REVIEWERS}
    for path in listed(jobs, "*/review.json"):
        if tainted(root, path.parent, changed):
            continue
        review = returned(path.parent)
        if review["review"].casefold() != job["job"].casefold():
            continue
        if review["job"].casefold() == job["job"].casefold() or review["role"] not in REVIEWERS:
            raise damaged(root, path.parent, f"Require a different reviewer or verifier job. No self-review. "
                                             f"Check {path.relative_to(root).as_posix()}.")
        if review["owned"] != job["owned"] or review["security"] != job["security"]:
            raise damaged(root, path.parent, f"Review scope or security classification differs from the job. "
                                             f"Check {path.relative_to(root).as_posix()}.")
        review_route(review, job)
        if review["content"] != current:
            stale.append(f"Changed since {review['job']}: {changed_names(review['content'], current)}.")
            continue
        if not installed.ROLE_SKILLS.issubset(review["skills"]):
            legacy.append(review["job"])
            continue
        check_recorded_review(root, path)
        open_findings[review["role"]].difference_update(review["prior_blockers"])
        needed.discard(review["role"])
    if any(open_findings.values()):
        outstanding = {role: sorted(names) for role, names in open_findings.items() if names}
        raise ValueError(f"Open blocking findings. Get a fresh review: {outstanding}. "
                         f"Resolve the listed blocked.json findings and run and finish each listed role "
                         f"with a new job ID and --review {job['job']}.")
    if needed:
        stale.extend(f"Review {name} predates the required skills. Start a fresh review of the same job."
                     for name in legacy)
        raise ValueError(" ".join([f"Missing or stale independent review. Run and finish: {sorted(needed)}. "
                                   f"Use new job IDs and --review {job['job']}.", *stale]))


def unusable_review(job: dict) -> str:
    task, name = job["task"], job["job"]
    path = f"{installed.TEAM}/{task}/failed-{name}.json"
    directory = f"{installed.TEAM}/{task}/jobs/{name}"
    report = {"task": task, "job": name, "verdict": "fail",
              "blocking": [f"report unusable; read report.json in {directory}"]}
    return (f"Save a FAIL report {json.dumps(report, separators=(',', ':'))} as {path}. "
            f"Run {finish_command(task, name)} --report {path}")


def read_report(root: Path, job: dict, saved: Path, supplied: str | None) -> dict:
    """A replacement may explain an existing pass, never manufacture a review."""
    reviewer = job["role"] in REVIEWERS
    task, name = job["task"], job["job"]
    command = finish_command(task, name)
    if supplied is not None:
        path = local(root, supplied)
        try:
            report = load(path)
            if (report.get("task"), report.get("job")) != (task, name):
                raise ValueError(f'Give the report its own IDs: "task":"{task}","job":"{name}".')
            if reviewer and report.get("verdict") == "fail":
                return report
            if not (reviewer and report_failed(report)):
                validate_report(job, report)
        except ValueError as exc:
            action = " Start a new job with the required skills if the original lacks them." if (
                isinstance(exc, MissingSkills) and not reviewer) else ""
            raise ValueError(f"{exc}{action} Fix --report file {supplied} or retry the saved report with {command}") from None
    try:
        try:
            original = load(saved)
        except ValueError:
            raise ValueError("The saved report.json is unusable. Keep the original unchanged.") from None
        validate_report(job, original)
    except MissingSkills as exc:
        if not reviewer:
            raise ValueError(f"{exc} Start a new job with the required skills.") from None
        if supplied is None:
            correction = f"{installed.TEAM}/{task}/corrected-{name}.json"
            raise ValueError(f"{exc} If the reviewer used those skills, copy report.json to {correction} "
                             f"and add only the omitted names. For a skill correction run {command} --report {correction}\n"
                             f"Otherwise record a failure. {unusable_review(job)}") from None
    except ValueError as exc:
        if not reviewer:
            raise ValueError(f"{exc} Check {saved.relative_to(root).as_posix()} and start a new job ID.") from None
        if supplied is not None:
            raise ValueError(f"Only a FAIL can replace an unusable saved review. A pass needs a fresh review. "
                             f"For recovery run {command}") from None
        raise ValueError(f"{exc} {unusable_review(job)}") from None
    if supplied is None:
        return original
    if reviewer and report_failed(report):
        return report
    if not adds_only_skills(original, report):
        raise ValueError("A replacement may only add omitted skill names. Every other field must match "
                         f"report.json. Fix --report file {supplied} or retry the saved report with {command}")
    return report


def adds_only_skills(original: dict, report: dict) -> bool:
    def rest(data: dict) -> str:
        return json.dumps({key: value for key, value in data.items() if key != "skills"}, sort_keys=True)

    return rest(original) == rest(report) and set(original.get("skills") or []) <= set(report["skills"])


def finish(root: Path, args: argparse.Namespace) -> None:
    with lock(root), checked_records(root) as active:
        directory = folder(root, args.task, args.job)
        installed.team(root, local(root, installed.MANIFEST))
        with installed.job_context(root, directory):
            reviewer = recorded(directory)["role"] in REVIEWERS
        changed = tainted(root, directory, changed_records(root))
        if any(present(directory / name) for name in ("complete.json", "review.json", "stale.json")):
            raise ValueError("Already recorded. Use a new job for further work.")
        if present(directory / "blocked.json"):
            raise ValueError(f"This review reported blockers. Start a fresh review. "
                             f"Resolve {directory.relative_to(root).as_posix()}/blocked.json first.")
        try:
            job = returned(directory)
        except JobFailed as exc:
            if not reviewer:
                raise
            save(directory / "blocked.json", {"verdict": "fail", "blocking": [f"{exc} See report.json if present."]})
            blocked = f"{directory.relative_to(root).as_posix()}/blocked.json"
            follow = (f"A later review must also resolve {blocked}." if stopped_by(directory)
                      else f"Start a fresh review after resolving {blocked}.")
            raise ValueError(f"Recorded as a failed review. {exc} {follow}") from None
        check_ownership(root, job)
        if changed:
            raise ValueError(f"Another job changed these records: {', '.join(changed)}. Nothing in them counts. "
                             "Start a new job ID after the owner's decision on that job.")
        saved = local(root, (directory / "report.json").relative_to(root).as_posix())
        blocked = (f"Open blocking findings or tests without exit code 0. Resolve "
                   f"{directory.relative_to(root).as_posix()}/blocked.json and get a fresh review.")
        legacy = reviewer and not installed.ROLE_SKILLS.issubset(job["skills"])
        if (load(directory / "exit.json").get("failed") or (legacy and not legacy_report_passed(saved))
                or (present(saved) and output_failed(record_bytes(saved)))):
            if not reviewer:
                raise ValueError("This job saved a failing report and a replacement cannot change that. "
                                 "Resolve its blocking findings and failed tests in a new job.")
            try:
                findings = load(saved)
            except ValueError:
                findings = {}
            if not findings or (legacy and not report_failed(findings)):
                findings = {"verdict": "fail", "blocking": ["Read the findings in report.json."]}
            save(directory / "blocked.json", findings)
            raise ValueError(blocked)
        if legacy:
            raise ValueError(f"Review {job['job']} predates the required skills. Start a fresh review of the same job.")
        report = read_report(root, job, saved, args.report)
        if not (reviewer and report_failed(report)):
            # Recording a failure is always safe. Nothing else passes a hard stop.
            check_stops(root, job["task"], active)
        if reviewer:
            if report_failed(report):
                save(directory / "blocked.json", report)
                raise ValueError(blocked)
            current = snapshot(root, job["owned"])
            if job["content"] != current:
                save(directory / "stale.json", report)
                raise ValueError(f"Stale review, now closed. Start a fresh review. Use a new job ID with "
                                 f"--review {job['review']} and the same owned paths after writes stop. "
                                 f"Changed: {changed_names(job['content'], current)}")
            confirm_records(root)
            save(directory / "review.json", report)
            print(f"Review recorded. After all reviews, run {finish_command(job['task'], job['review'])}")
        else:
            check_reviews(root, job)
            confirm_records(root)
            save(directory / "complete.json", report)
            print("Job complete. Apply the project closing rules.")


def init_warnings(root: Path, planned: dict[str, bytes]) -> None:
    memory = importlib.import_module("check-memory")
    for error in memory.check(root):
        if "CLAUDE.md" in planned and error.startswith("CLAUDE.md:"):
            continue
        if error.startswith(("CLAUDE.md:", "Invalid memory configuration")):
            print(f"WARNING: {error}. Review the project memory limits before dispatch.")
    # A preview can add CLAUDE.md under a project's existing, tighter limits.
    if "CLAUDE.md" in planned:
        try:
            limits, _ = memory.settings(root)
        except (OSError, ValueError, TypeError, AttributeError):
            pass  # The memory check already reported the invalid configuration.
        else:
            data = planned["CLAUDE.md"]
            for unit, value, cap in zip(("lines", "bytes"), (len(data.splitlines()), len(data)), limits["CLAUDE.md"]):
                if value > cap:
                    print(f"WARNING: CLAUDE.md: {value} {unit} exceeds {cap}. Review the project memory limits before dispatch.")
    ignore = planned.get(".gitignore")
    if ignore is None:
        ignore = local(root, ".gitignore").read_bytes()
    lines = ignore.decode("utf-8-sig").splitlines()
    entries = {line.rstrip().removeprefix("/") for line in lines}
    missing = [rule for rule in JOB_IGNORES if rule not in entries]
    if missing:
        if JOB_RECORDS in missing:
            print("WARNING: Job records may contain sensitive findings. Keep them private.")
        print("WARNING: Check .gitignore coverage and add any missing job rules.\n" + "\n".join(missing))


def blueprint_files(root: Path, action: str, extra: list[str] | None = None) -> dict[str, Path]:
    """Map only shipped files. Updates consider optional skills already in the manifest."""
    source = Path(__file__).resolve().parents[1]
    installed_package = (source / "hashes.json").exists()
    if not root.is_dir() or source.is_relative_to(root) or (installed_package and root.is_relative_to(source)):
        raise ValueError(f'Choose a separate project directory with {launcher_command()} {action} --root "PATH".')
    if not (source / "canonical/roles.json").is_file():
        raise ValueError(f'Reinstall the separate Blueprint package, then run {launcher_command()} {action} --root "{root}"')
    sync = importlib.import_module("sync-team")
    templates = sync.expected(source)
    if sync.check(source, templates):
        raise ValueError(f"Before installing, check the trusted Blueprint templates and reinstall. "
                         f"Restore a matching Blueprint release. {OWNER_STOP}")
    available = {Path(name).parent.name for name in templates if "/skills/" in name}
    skills = available if extra is None else DEFAULT_SKILLS | set(extra)
    unknown = skills - available
    if unknown:
        raise ValueError(f"Unknown Blueprint skills: {sorted(unknown)}. Remove unknown --skill options or choose "
                         f"from {sorted(available)}.")
    paths = {name: local(source, name) for name in (
        "AGENTS.md", "CLAUDE.md", "memory-limits.json", "docs/PROJECT-POLICY.md", "docs/MEMORY-POLICY.md", "docs/team-work/README.md")}
    # Fresh projects need one notice. Retire old, approved checker copies
    # through the same recoverable update mechanism, without deleting files.
    notices = LEGACY_SHIPPED if action == "update" else ("scripts/job.py",)
    paths.update({name: local(source, "scripts/project-stub.py") for name in notices})
    for name in templates:
        _, tool, sub, rest = name.split("/", 3)
        if sub == "skills" and rest.split("/")[0] not in skills:
            continue
        prefix = ".agents" if tool == "codex" and sub == "skills" else f".{tool}"
        paths[f"{prefix}/{sub}/{rest}"] = local(source, name)
    return paths


def init(root: Path, extra: list[str], preview: bool = False) -> None:
    """Install from the Blueprint package into a separate, approved target."""
    paths = blueprint_files(root, "init", extra)
    files = {
        ".gitignore": ("\n".join(JOB_IGNORES) + "\n").encode(),
        "docs/PROJECT-STATUS.md": b"# Project status\n\nSet project policy and the lead before the first job.\n",
        "docs/EXECUTION-CHECKLIST.md": b"# Active work\n",
        "docs/DECISIONS.md": b"# Project decisions\n",
        "docs/team-work/HANDOFF.md": HANDOFF_STUB,
        "docs/team-work/LESSONS.md": b"# Lessons\n\n## Queue\n",
    }
    files.update({name: source.read_bytes() for name, source in paths.items()})
    links = [f"- [{Path(name).stem}]({name[5:]})" for name in files if name.startswith("docs/")]
    files["docs/KNOWLEDGE-INDEX.md"] = (
        "# Project knowledge index\n\n" + "\n".join(links) +
        "\n\nSee the Blueprint folder for setup, job instructions and checks in `docs/`, "
        "templates in `docs/team-work/` and optional skills in `canonical/skills/`.\n").encode()
    manifest = local(root, installed.MANIFEST)
    existing = manifest.exists()
    if existing:
        before = hashlib.sha256(manifest.read_bytes()).hexdigest()
        data = installed.read_manifest(root, manifest)
        require_finished_update(root, data)
    targets = {name: local(root, name) for name in files}
    planned = {name: files[name] for name, path in targets.items() if not path.exists()}
    if preview and extra:
        print("Selected skills: " + ", ".join(sorted(set(extra))))
    created = "Would create" if preview else "Created"
    approved = {}
    for name, path in targets.items():
        if name not in planned:
            print(f"Existing, skipped: {name}")
            if preview and name == "AGENTS.md":
                print("Review AGENTS.md and merge any missing team rules by hand with owner approval.")
            if existing or not path.is_file() or path.read_bytes() != files[name]:
                continue
        else:
            if not preview:
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("xb") as handle:
                    handle.write(files[name])
            print(f"{created}: {name}")
        if name.startswith((".claude/", ".agents/", ".codex/", "scripts/")) or name in (
                "AGENTS.md", "CLAUDE.md", "docs/team-work/README.md", "docs/PROJECT-POLICY.md"):
            approved[name] = hashlib.sha256(files[name]).hexdigest()
    if existing and approved:
        data["files"].update(approved)
        data.setdefault("shipped", {}).update(approved)
        if not preview:
            replace_approved(root, installed.MANIFEST, before, json.dumps(data, indent=2, ensure_ascii=False).encode())
        print(f"{'Would record' if preview else 'Recorded'} created files in {installed.MANIFEST}.")
    elif existing:
        print(f"Existing, skipped: {installed.MANIFEST}")
    elif approved:
        if not preview:
            save(manifest, {"schema_version": 1, "files": approved, "shipped": approved})
        print(f"{created}: {installed.MANIFEST}")
    else:
        raise ValueError("Review the existing files and create team-manifest.json with approved hashes.")
    init_warnings(root, planned if preview else {})
    if preview:
        print("Preview only. Nothing was written.")
        return
    question = installed.model_question(root)
    if question:
        print(question)
    print("Review skipped files, set the lead and approve the final manifest before the first job. "
          "Put a real model in each role file before that role's first job. "
          "The model table must be complete only for launcher jobs.")


def replace_approved(root: Path, name: str, digest: str, content: bytes) -> None:
    """Stage beside the target, then recheck the approved bytes just before replacement."""
    path = local(root, name)
    handle = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    staged = Path(handle.name)
    try:
        with handle:
            handle.write(content)
        if hashlib.sha256(local(root, name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"File changed during update. Merge by hand: {name}. {OWNER_STOP}")
        staged.chmod(path.stat().st_mode)
        staged.replace(path)
    finally:
        staged.unlink(missing_ok=True)


def update_content(path: Path, name: str, source: Path, digest: str, shipped: str | None) -> tuple[bytes, str] | None:
    manual = f"Merge by hand: {name} from {source}"
    current = path.read_bytes() if path.is_file() else None
    if current is None or hashlib.sha256(current).hexdigest() != digest:
        print(f"{manual} (missing or changed since approval)")
        return None
    content = source.read_bytes()
    source_hash = hashlib.sha256(content).hexdigest()
    if name.startswith("docs/") or name in ("AGENTS.md", "CLAUDE.md", "memory-limits.json"):
        if current != content or (shipped and digest != shipped):
            print(f"{manual} (keep project instructions, policy and routing)")
        return None
    if "/agents/" in name:
        # Restore only the generated model field. All other bytes must match the original template.
        tool = "claude" if name.startswith(".claude/") else "codex"
        try:
            model, _ = installed.role_info(path, tool)
        except (ValueError, KeyError, TypeError):
            print(f"{manual} (check the existing role and model)")
            return None
        if not MODEL_ID.fullmatch(model):
            print(f"{manual} (check the existing model)")
            return None
        field = b"model: %s" if tool == "claude" else b'model = "%s"'
        selected = field % model.encode()
        placeholder = field % b"MODEL_ID_REQUIRED"
        current, count = re.subn(rb"(?m)^" + re.escape(selected) + rb"(?=\r?$)", placeholder, current)
        if count != 1:
            print(f"{manual} (check the existing model line)")
            return None
        content = content.replace(placeholder, selected, 1)
    original = hashlib.sha256(current).hexdigest()
    if shipped is None:
        if original not in (source_hash, LEGACY_SHIPPED.get(name)):
            print(f"{manual} (unknown shipped version)")
            return None
    elif original != shipped:
        print(f"{manual} (edited since shipment)")
        return None
    return content, source_hash


def recover_updates(root: Path, data: dict, sources: dict[str, Path], preview: bool) -> None:
    """Only a planned replacement, including its exact model, can finish an interrupted write."""
    for name, (expected, shipped) in data.pop("pending").items():
        if name not in sources or not name.startswith(("scripts/", ".claude/", ".agents/", ".codex/")):
            raise ValueError(f"Check the pending update against the original Blueprint: {name}. "
                             f"Preserve team-manifest.json and recover with the original release. {OWNER_STOP}")
        path = local(root, name)
        if path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == expected:
            data["files"][name] = expected
            data["shipped"][name] = shipped
            print(f"{'Would recover' if preview else 'Recovering'}: {name} and record hashes in {installed.MANIFEST}")


def require_finished_update(root: Path, data: dict) -> None:
    if "pending" in data:
        raise ValueError(f'To finish the interrupted update first, run {launcher_command()} update --root "{root}"')


def record_merges(root: Path, data: dict, sources: dict[str, Path], names: list[str], preview: bool) -> None:
    for name in dict.fromkeys(names):
        if name not in sources:
            raise ValueError(f"Choose a managed Blueprint file for this project: {name}. "
                             "Remove the invalid --record-merge option and retry with --preview.")
        path = local(root, name)
        if not path.is_file():
            raise ValueError(f"Restore the reviewed merge before recording it: {name}")
        data["files"][name] = hashlib.sha256(path.read_bytes()).hexdigest()
        data["shipped"][name] = hashlib.sha256(sources[name].read_bytes()).hexdigest()
        print(f"{'Would record' if preview else 'Recording'} approved merge: {name} in {installed.MANIFEST}")


def update_sources(root: Path, approved: dict) -> dict[str, Path]:
    """Keep local policy, retired checkers and optional skills out of automatic additions."""
    sources = blueprint_files(root, "update")
    # An intact five-role team can still opt into the Auditor later with init.
    core = {f".{tool}/agents/team-{role}{suffix}"
            for tool, suffix in (("claude", ".md"), ("codex", ".toml"))
            for role in installed.CORE_ROLES}
    auditor = {name for name in sources if Path(name).stem == "team-auditor" or "/skills/blueprint-audit/" in name}
    needed = core | {"scripts/job.py"} | {name for name in sources
                                         if "/skills/" in name and Path(name).parent.name in DEFAULT_SKILLS}
    if core <= approved.keys() and auditor.isdisjoint(approved):
        needed -= auditor
    else:
        needed.update(auditor)
    return {name: path for name, path in sources.items() if name in approved or name in needed}


def needs_record_guard(root: Path) -> bool:
    # A missing jobs tree alone proves nothing. A launcher may still hold an outside run lock.
    return run_folder(root).exists() or bool(record_snapshot(root, {}))


def update(root: Path, preview: bool, merges: list[str] | None = None) -> None:
    """Get approval for new roles and skills before creating even the project lock."""
    manifest = local(root, installed.MANIFEST)
    original = manifest.read_bytes() if manifest.is_file() else b""
    data = installed.read_manifest(root, manifest)
    sources = update_sources(root, data["files"])
    new_team_files = sorted(name for name in sources.keys() - data["files"].keys() if name != "scripts/job.py")
    team = local(root, installed.TEAM)
    if preview:
        if team.is_dir():
            print(f"Applying uses the project lock {team / '.jobs.lock'}.")
        if needs_record_guard(root):
            print(f"Applying writes this lock outside the project: {run_folder(root) / 'records.guard'}")
        else:
            print("Applying writes nothing outside the project while there are no job records or notes.")
    elif not merges and new_team_files:
        print("Unlisted roles and skills to review:", *new_team_files, sep="\n")
        print("Apply the reviewed update? Type yes to continue.", flush=True)
        if sys.stdin.readline().strip().lower() != "yes":
            raise ValueError(f'No approval. Review {launcher_command()} update --root "{root}" --preview '
                             'with the owner, then run without --preview and answer yes to apply.')
    with ExitStack() as stack:
        if not preview:
            if team.is_dir():
                stack.enter_context(lock(root))
            if needs_record_guard(root):
                refuse_running(root)
        apply_update(root, preview, merges, sources, data, original)


def apply_update(root: Path, preview: bool, merges: list[str] | None, sources: dict[str, Path],
                 data: dict, original: bytes) -> None:
    before = hashlib.sha256(original).hexdigest()
    approved = data["files"]
    shipped = data.setdefault("shipped", {})
    interrupted = "pending" in data
    if merges:
        require_finished_update(root, data)
        record_merges(root, data, sources, merges, preview)
        if not preview:
            replace_approved(root, installed.MANIFEST, before, json.dumps(data, indent=2, ensure_ascii=False).encode())
        return
    if interrupted:
        recover_updates(root, data, sources, preview)
    prior_shipped = shipped.copy()
    changes = {}
    additions = {}
    recorded = set()
    for name, source in sources.items():
        if name not in approved:
            path = local(root, name)
            content = source.read_bytes()
            if path.exists():
                if not path.is_file() or path.read_bytes() != content:
                    print(f"Merge by hand: {name} from {source} (unlisted project copy)")
                    continue
                action = "record matching file"
            else:
                additions[name] = content
                action = "create and record"
            print(f"{'Would' if preview else 'Will'} {action} in {installed.MANIFEST}: {name}")
            recorded.add(name)
            shipped[name] = hashlib.sha256(content).hexdigest()
            continue
        result = update_content(local(root, name), name, source, approved[name], shipped.get(name))
        if result is None:
            continue
        content, source_hash = result
        if hashlib.sha256(content).hexdigest() != approved[name]:
            changes[name] = content
            print(f"Would update: {name} and record hashes in {installed.MANIFEST}" if preview else f"Updating: {name}")
        elif name not in shipped:
            print(f"{'Would record' if preview else 'Recording'} shipped hash in {installed.MANIFEST}: {name}")
            recorded.add(name)
        shipped[name] = source_hash
    if preview or not (changes or recorded or interrupted):
        print("Preview only. No files changed." if preview else "No automatic changes.")
        return
    if changes:
        pending = {name: [hashlib.sha256(content).hexdigest(), shipped[name]] for name, content in changes.items()}
        checkpoint = json.dumps(data | {"shipped": prior_shipped, "pending": pending}, indent=2,
                                ensure_ascii=False).encode()
        replace_approved(root, installed.MANIFEST, before, checkpoint)
        before = hashlib.sha256(checkpoint).hexdigest()
        for index, (name, content) in enumerate(changes.items()):
            if hashlib.sha256(local(root, installed.MANIFEST).read_bytes()).hexdigest() != before:
                raise ValueError(f"Manifest changed during update. Check the installed files against "
                                 f"team-manifest.json before retrying. {OWNER_STOP}")
            try:
                replace_approved(root, name, approved[name], content)
            except ValueError:
                if index == 0:  # First precondition failed before any file was replaced.
                    replace_approved(root, installed.MANIFEST, before, original)
                raise
            approved[name] = pending[name][0]
    # Exclusive creation leaves a competing owner's file intact. After interruption,
    # the next update can recognize any exact copies left outside the manifest.
    for name, content in additions.items():
        path = local(root, name)
        path.parent.mkdir(parents=True, exist_ok=True)
        write_atomic(path, content, replace=False)
    for name in sorted(recorded - approved.keys()):
        approved[name] = shipped[name]
    payload = json.dumps(data, indent=2, ensure_ascii=False).encode()
    replace_approved(root, installed.MANIFEST, before, payload)
    print("Updated managed files and their hashes. Review manual merges and run the installed check.")


def main() -> int:
    parser = argparse.ArgumentParser(prog=launcher_command(), description=__doc__ + " Also: check-installed, check-memory.", allow_abbrev=False)
    actions = parser.add_subparsers(dest="action", required=True)
    setup = actions.add_parser("init", allow_abbrev=False)
    setup.add_argument("--root", type=Path, default=Path.cwd())
    setup.add_argument("--skill", action="append", default=[], type=identifier)
    setup.add_argument("--preview", action="store_true", help="List files to create and skip without writing.")
    refresh = actions.add_parser("update", allow_abbrev=False)
    refresh.add_argument("--root", type=Path, required=True)
    refresh.add_argument("--preview", action="store_true")
    refresh.add_argument("--record-merge", action="append", metavar="PATH",
                         help="Approve a reviewed hand merge and record its Blueprint version. Repeat for each file.")
    launch = actions.add_parser("start", allow_abbrev=False)
    close = actions.add_parser("finish", allow_abbrev=False)
    confirm = actions.add_parser("confirm-owner", allow_abbrev=False)
    confirm.add_argument("--sha256", required=True)
    for action in (launch, close, confirm):
        action.add_argument("--task", required=True, type=identifier)
        action.add_argument("--job", required=True, type=identifier)
    launch.add_argument("--role", choices=installed.ROLES, required=True)
    launch.add_argument("--tool", choices=["codex", "claude"], required=True)
    launch.add_argument("--skill", action="append", required=True, type=identifier)
    launch.add_argument("--own", action="append", required=True)
    launch.add_argument("--brief", required=True)
    launch.add_argument("--security", choices=["yes", "no"], required=True)
    launch.add_argument("--review", type=identifier)
    launch.add_argument("--fallback", choices=["usage"], help="the other app is out of usage")
    launch.add_argument("--run", action="store_true")
    close.add_argument("--report")
    args = parser.parse_args()
    try:
        if args.action == "update":
            update(args.root.resolve(), args.preview, args.record_merge)
            return 0
        if args.action == "init":
            init(args.root.resolve(), args.skill, args.preview)
            return 0
        outside_project("python", sys.executable, Path.cwd().resolve())
        action = {"start": start, "finish": finish, "confirm-owner": confirm_owner}[args.action]
        action(Path.cwd().resolve(), args)
    except ValueError as exc:
        print(f"STOP: {exc}", file=sys.stderr)
        return 1
    except (OSError, KeyError, TypeError, AttributeError, subprocess.SubprocessError) as exc:
        print(f"STOP: {exc}. {OWNER_STOP}", file=sys.stderr)
        return 1
    return 0
