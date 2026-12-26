#!/usr/bin/env python3
"""Set up or update an approved project, or run and check a job from its root."""
import argparse
from contextlib import contextmanager
import hashlib
import importlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tempfile
import time

installed = importlib.import_module("check-installed")

local = installed.local
read_text = installed.read_text
identifier = installed.identifier
REVIEWERS = {"verifier", "security-reviewer"}
READ_ONLY = REVIEWERS | {"architect"}
LIMITS = ("No push, deploy, install, commit or network. Delete only explicitly approved owned files. "
          "Never commit, even as builder. If a provider flags a request, stop, tell the owner, "
          "and never reword or resend it.")
FEATURES = ("plugins", "apps", "browser_use", "computer_use", "remote_plugin")
LABEL = "not cross-model"
DEFAULT_SKILLS = {"team-governance", "engineering-quality", "security-privacy-review", "independent-verification"}
DEPENDENCIES = {".venv", "venv", "node_modules", "vendor"}
JOB_RECORDS = "docs/team-work/*/jobs/"
JOB_IGNORES = ("docs/team-work/.jobs.lock", JOB_RECORDS, "__pycache__/", "*.pyc")
MODEL_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/-]*")
# Exact copies from 5e2809a, the last init release without shipped hashes.
LEGACY_SHIPPED = {
    "scripts/job.py": "3329111284488c453d585280c1285ff2b75731c54ef6a14a7928adf23530403f",
    "scripts/check-installed.py": "8740dc200f946e9e2f9dbcdd6f742bc5a009c99127cf4698e3247fd61ca76aec",
}


def security_review(role: str, security: str) -> bool:
    return role == "security-reviewer" or (role == "verifier" and security == "yes")


def check_security_tool(job: dict) -> None:
    if job["role"] == "builder" and job["security"] == "yes" and job["tool"] != "claude":
        raise ValueError("Use Claude and the Security builder row for --security yes.")
    if security_review(job["role"], job["security"]) and job["tool"] != "claude":
        raise ValueError("Use Claude for security reviews and security verification.")


def routing(root: Path, role: str, tool: str, model: str, security: str) -> dict:
    guide = read_text(local(root, f"{installed.TEAM}/README.md"))
    settings = {}
    for key in ("ACTIVE LEAD", "ACTIVE ROUTE", "SINGLE-APP FALLBACK"):
        values = re.findall(rf"^{key}: (.+)$", guide, re.M)
        if len(values) != 1:
            raise ValueError(f"Set one {key} in the team guide.")
        settings[key] = values[0].strip().lower()
    lead, route, fallback = settings.values()
    if lead not in ("codex", "claude") or route not in ("single-app", "blended"):
        raise ValueError("Set an approved lead and single-app or blended route. UNSET blocks dispatch.")
    if fallback not in ("on", "off"):
        raise ValueError("Set SINGLE-APP FALLBACK to ON or OFF.")
    required = {*installed.ROLES, "security builder"}
    rows = {}
    for line in guide.splitlines():
        if not line.startswith("|"):
            continue
        columns = [value.strip() for value in line.strip("|").split("|")]
        name = columns[0].lower().replace("security & privacy reviewer", "security-reviewer")
        if name in required:
            if name in rows or len(columns) != 4:
                raise ValueError(f"Fix the routing row for {name}.")
            rows[name] = (columns[1].lower(), columns[2])
    if set(rows) != required or any(
            app not in ("codex", "claude") or not MODEL_ID.fullmatch(value)
            or value.upper() in ("UNSET", "MODEL_ID_REQUIRED") for app, value in rows.values()):
        raise ValueError("Set the approved tool and exact model for every row, including Security builder, in the team guide.")
    if rows["security-reviewer"][0] != "claude":
        raise ValueError("Set the security reviewer to Claude in the team guide.")
    if rows["security builder"][0] != "claude":
        raise ValueError("Set Security builder to Claude in the team guide.")
    if security == "yes" and rows["verifier"][0] != "claude":
        raise ValueError("Set the verifier to Claude for --security yes.")
    selected = "security builder" if role == "builder" and security == "yes" else role
    if rows["manager"][0] != lead or rows[selected] != (tool, model):
        raise ValueError(f"Match the approved lead, tool and model for {selected}.")
    for name, (app, _) in rows.items():
        if name == "security builder" or security_review(name, security):
            continue
        if route == "single-app" and app != lead:
            raise ValueError("Use the lead tool for single-app roles except Claude security work.")
        if route == "blended" and name in REVIEWERS and app == rows["builder"][0]:
            raise ValueError("Use the other tool for blended reviews. Get approval for single-app first.")
    return settings


def codex_servers(flags: list[str]) -> dict:
    result = subprocess.run(["codex", *flags, "mcp", "list", "--json"],
                            capture_output=True, check=True, timeout=30)
    try:
        rows = json.loads(result.stdout)
    except ValueError:
        raise ValueError("Check that codex mcp list returns valid JSON before running.") from None
    if not isinstance(rows, list):
        raise ValueError("Expected a JSON list from codex mcp list.")
    servers = {}
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("name"), str):
            raise ValueError("Check the Codex MCP server names and enabled flags.")
        name = row["name"]
        if not name.strip() or name in servers or type(row.get("enabled")) is not bool:
            raise ValueError("Check the Codex MCP server names and enabled flags.")
        servers[name] = row["enabled"]
    return servers


def check_features(flags: list[str]) -> None:
    result = subprocess.run(["codex", *flags, "features", "list"],
                            capture_output=True, check=True, timeout=30)
    for feature in FEATURES:
        rows = [line.split() for line in result.stdout.decode().splitlines()
                if line.split()[:1] == [feature]]
        if len(rows) != 1 or rows[0][-1] != "false":
            raise ValueError(f"Verify Codex {feature} is disabled before running.")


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
            raise ValueError(f"Unsupported Check: {line}. Name one test, lint, type or read-only Git check per line.")
        for token in (match["args"] or match["paths"] or "").split():
            path = PurePosixPath(token)
            if token.startswith("-") or not path.parts:
                continue
            try:
                local(root, path.as_posix())
            except ValueError as exc:
                raise ValueError(f"Invalid Check: {exc}") from None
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


def command(tool: str, role: str, model: str, brief: str = "", *, root: Path | None = None) -> list[str]:
    # Validate named checks before any tool preflight, even when the role gets no Bash grants.
    declared = claude_checks(brief, root)
    if tool == "claude":
        check_claude_settings(root or Path.cwd().resolve())
        checks = declared if role in ("builder", "verifier") else []
        tools = "Read,Grep,Glob" + (",Edit,Write" if role not in READ_ONLY else "")
        denied = ("docker", "docker-compose", "git commit", "git add", "git rm", "git mv", "git restore",
                  "git checkout", "git switch", "git branch", "git tag", "git worktree", "git config",
                  "git merge", "git rebase", "git revert", "git cherry-pick", "git apply", "git update-ref",
                  "git push", "git reset", "git clean", "git stash", "rm", "rmdir", "del", "mv",
                  "npm publish", "pnpm publish", "yarn publish", "npm uninstall", "pnpm remove", "yarn remove",
                  "npm install", "npm i", "npm ci", "pnpm install", "pnpm add", "yarn install", "yarn add",
                  "pip install", "python -m pip install", "curl", "wget", "ssh", "scp", "git fetch", "git pull", "git clone")
        deny_flags = ["--disallowedTools", *(f"Bash({name}:*)" for name in denied)] if checks else []
        return ["claude", "--print", "--setting-sources", "user,project", "--agent", f"team-{role}", "--model", model,
                "--tools", tools + (",Bash" if checks else ""),
                "--allowedTools", tools, *checks, *deny_flags,
                "--permission-mode", "dontAsk", "--strict-mcp-config",
                "--mcp-config", '{"mcpServers":{}}']
    sandbox = "read-only" if role in READ_ONLY else "workspace-write"
    flags = ["--ask-for-approval", "never", "--sandbox", sandbox,
             "-c", "sandbox_workspace_write.network_access=false",
             "-c", "plugins={}", "-c", "apps={}"]
    for feature in FEATURES:
        flags.extend(["--disable", feature])
    configured = codex_servers(flags)
    print("Configured Codex MCP servers:", json.dumps(configured))
    for name in configured:
        key = name if re.fullmatch(r"[a-zA-Z0-9_-]+", name) else json.dumps(name, ensure_ascii=False)
        flags.extend(["-c", f"mcp_servers.{key}.enabled=false"])
    effective = codex_servers(flags)
    enabled = [name for name, active in effective.items() if active]
    if enabled:
        raise ValueError(f"Disable these Codex MCP servers before running: {enabled}")
    check_features(flags)
    return ["codex", *flags, "exec", "--model", model, "-"]


@contextmanager
def lock(root: Path):
    """Serialize ownership checks and reservations across tasks, without deleting locks."""
    path = local(root, f"{installed.TEAM}/.jobs.lock")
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
                if time.monotonic() >= deadline:
                    raise ValueError("Try again after the other job releases the lock.") from None
                time.sleep(0.05)
        yield


def save(path: Path, data: dict) -> None:
    with path.open("x", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, ensure_ascii=False)


load = installed.read_json


def folder(root: Path, task: str, job: str) -> Path:
    return local(root, f"{installed.TEAM}/{identifier(task)}/jobs/{identifier(job)}")


def protected_setting(name: str) -> bool:
    return installed.environment_file(name) or bool(
        re.search(r"(?:^|/)\.claude/settings[^/]*\.json$", name, re.I))


def snapshot_names(root: Path, paths: list[str] | None) -> set[str]:
    excludes = [f"--exclude={name}/" for name in DEPENDENCIES]
    result = subprocess.run(["git", "--literal-pathspecs", "ls-files", "-z", "--cached", "--others",
                             "--exclude-standard", *excludes, "--", *(paths or ())],
                            cwd=root, stdout=subprocess.PIPE, check=True)
    names = set(os.fsdecode(result.stdout).split("\0"))
    # Include sensitive settings even when the whole parent is ignored. Git lists names only.
    settings = subprocess.run(["git", "ls-files", "-z", "--others", *excludes, "--",
                               ":(glob,icase)**/.env", ":(glob,icase)**/.env.*",
                               ":(glob,icase)**/.claude/settings*.json"],
                              cwd=root, stdout=subprocess.PIPE, check=True)
    names.update(name for name in os.fsdecode(settings.stdout).split("\0")
                 if not paths or any(contains(owner, name) for owner in paths))
    return names


def snapshot(root: Path, paths: list[str] | None = None) -> dict:
    """Hash Git's working files, scoped to literal owned paths during review."""
    files = {name: "missing" for name in paths or () if not local(root, name).exists()}
    for rel in snapshot_names(root, paths):
        if not rel or rel.endswith("/") or DEPENDENCIES.intersection(rel.split("/")[:-1]):
            continue
        if rel == f"{installed.TEAM}/.jobs.lock" or re.fullmatch(
                rf"{installed.TEAM}/[^/]+/jobs/[^/]+/(job|running|exit|report|blocked|review|complete)\.json", rel):
            continue
        try:
            item = local(root, rel)
        except installed.LinkedPath:
            continue
        if not item.is_file():
            continue
        if installed.environment_file(rel):
            files[rel] = item.stat().st_mtime_ns
        else:
            with item.open("rb") as handle:
                files[rel] = hashlib.file_digest(handle, "sha256").hexdigest()
    return files


def contains(owner: str, name: str) -> bool:
    return name.casefold() == owner.casefold() or name.casefold().startswith(owner.casefold() + "/")


def check_scope(root: Path, job: dict, before: dict, started: int) -> list[str]:
    current = snapshot(root)
    allowed = [] if job["role"] in READ_ONLY else list(job["owned"])
    directory = folder(root, job["task"], job["job"])
    for path in local(root, installed.TEAM).glob("*/jobs/*/running.json"):
        if path.parent == directory:
            continue
        local(root, path.relative_to(root).as_posix())
        end = path.parent / "exit.json"
        if end.exists() and load(end).get("ended", 0) < started:
            continue
        record = load(local(root, (path.parent / "job.json").relative_to(root).as_posix()))
        if record["role"] not in READ_ONLY:
            allowed.extend(record["owned"])
    return sorted(name for name in before.keys() | current.keys()
                  if before.get(name) != current.get(name)
                  and (protected_setting(name) or not any(contains(owner, name) for owner in allowed)))


def overlaps(first: str, second: str) -> bool:
    left, right = first.casefold().split("/"), second.casefold().split("/")
    length = min(len(left), len(right))
    return left[:length] == right[:length]


def check_ownership(root: Path, job: dict) -> None:
    for path in local(root, installed.TEAM).glob("*/jobs/*/job.json"):
        other = load(local(root, path.relative_to(root).as_posix()))
        if other["task"] == job["task"] and other["security"] != job["security"]:
            raise ValueError("Use the same security classification for the whole task.")
        if not (path.parent / "running.json").exists() or (path.parent / "exit.json").exists():
            continue
        if any(overlaps(a, b) for a in job["owned"] for b in other["owned"]):
            raise ValueError(f"Wait for {other['task']}/{other['job']} to release overlapping paths.")


def returned(directory: Path) -> dict:
    record = load(directory / "job.json")
    if record["job"] != directory.name or record["task"] != directory.parent.parent.name:
        raise ValueError("Job and task IDs must match the recorded directory.")
    if not (directory / "running.json").is_file() or not (directory / "exit.json").is_file():
        raise ValueError(f"Run {record['job']} and wait for it to return first.")
    outcome = load(directory / "exit.json")
    code = outcome.get("exit")
    if type(code) is not int or code != 0:
        raise ValueError(f"Job {record['job']} failed with exit code {code}. Check the output and start a new job.")
    if outcome.get("outside") is None:
        raise ValueError("Missing job exit scope check. Start a new job.")
    if outcome["outside"] != []:
        raise ValueError("Changes outside owned paths during the job: " + ", ".join(outcome["outside"]))
    if record["role"] not in installed.ROLES or record["security"] not in ("yes", "no"):
        raise ValueError("Fix the recorded role and security classification.")
    check_security_tool(record)
    return record


def review_route(job: dict, target: dict) -> None:
    check_security_tool(job)
    if job["tool"] != target["tool"]:
        return
    if job["route"]["ACTIVE ROUTE"] != "single-app" and not security_review(job["role"], job["security"]):
        raise ValueError("Use a different tool for blended review.")
    job["label"] = LABEL


def review_target(root: Path, job: dict) -> None:
    if (job["role"] in REVIEWERS) != bool(job["review"]):
        raise ValueError("Only reviewers use --review. Name the job they will check.")
    if not job["review"]:
        return
    if job["review"].casefold() == job["job"].casefold():
        raise ValueError("Self-review refused. Use a different job ID.")
    target = returned(folder(root, job["task"], job["review"]))
    if target["role"] in REVIEWERS or target["owned"] != job["owned"]:
        raise ValueError("Review the original job and use its exact owned paths.")
    review_route(job, target)
    job["content"] = snapshot(root, job["owned"])
    job["prior_blockers"] = sorted(blockers(root, job["task"], job["review"], job["role"]))


def blockers(root: Path, task: str, target: str, role: str) -> set[str]:
    jobs = folder(root, task, target).parent
    blocked = set()
    for path in jobs.glob("*/blocked.json"):
        record = returned(path.parent)
        if record["review"] == target and record["role"] == role:
            blocked.add(record["job"])
    return blocked


def prepare(root: Path, args: argparse.Namespace) -> dict:
    roles = installed.team(root, local(root, installed.MANIFEST), args.skill)
    role_path, model, required = roles[args.tool, f"team-{args.role}"]
    check_security_tool(vars(args))
    skills = sorted(required | set(args.skill))
    owned = sorted(set(args.own))
    for name in owned:
        path = local(root, name)
        if path.exists() and not (path.is_file() or path.is_dir()):
            raise ValueError(f"Use a file or directory for ownership: {name}")
        if overlaps(name, f"{installed.TEAM}/{args.task}/jobs"):
            raise ValueError("Keep job records outside owned paths.")
    brief = read_text(local(root, args.brief))
    job = dict(task=args.task, job=args.job, role=args.role, tool=args.tool, model=model,
               skills=skills, owned=owned, brief=args.brief,
               security=args.security, review=args.review)
    check_ownership(root, job)
    job["route"] = routing(root, args.role, args.tool, model, args.security)
    if job["route"]["ACTIVE ROUTE"] == "single-app":
        job["label"] = LABEL
    review_target(root, job)
    if job.get("label") and LABEL not in brief.lower():
        raise ValueError("Label the brief 'not cross-model'.")
    skill_paths = "\n".join(f"- {name}: .agents/skills/{name}/SKILL.md" for name in skills)
    prompt = (f"Task {args.task}, job {args.job}, role team-{args.role}\n"
              f"Read the routing lines in docs/team-work/README.md and these skills in full:\n{skill_paths}\n"
              f"Owned paths: {json.dumps(owned)}\n{LIMITS}\n"
              f"Security relevant: {args.security}. Review target: {args.review or 'none'}.\n"
              f"Role file {role_path.relative_to(root).as_posix()}:\n{read_text(role_path)}\n"
              f"Brief {args.brief}:\n{brief}\n"
              "Return a JSON report with skills (names), tests (command and integer exit), "
              "no_tests (written reason if tests is empty), verdict (pass or fail), blocking "
              "(open findings list), findings and doc/skill fixes. Return only the JSON object. "
              "Stop at the brief boundary.")
    if job.get("label"):
        prompt += ' Include "label":"not cross-model".'
    for prior in job.get("prior_blockers", []):
        prompt += f"\nCheck and resolve findings in {installed.TEAM}/{job['task']}/jobs/{prior}/blocked.json."
    job["prompt"] = prompt
    job["command"] = command(args.tool, args.role, model, brief, root=root)
    return job


def start(root: Path, args: argparse.Namespace) -> None:
    directory = folder(root, args.task, args.job)
    with lock(root):
        job = prepare(root, args)
        record = directory / "job.json"
        if record.exists():
            if (directory / "running.json").exists() or load(record) != job:
                raise ValueError("Job already started or preview changed. Use a new job ID.")
        else:
            directory.mkdir(parents=True, exist_ok=True)
            save(record, job)
        print(job["prompt"])
        print("Command (argument list):", json.dumps(job["command"]), flush=True)
        if not args.run:
            return
        started = time.time_ns()
        before = snapshot(root)
        save(directory / "running.json", {"pid": os.getpid(), "started": started})
    code = None
    outside = None
    try:
        result = subprocess.run(job["command"], input=job["prompt"].encode("utf-8"),
                                cwd=root, stdout=subprocess.PIPE)
        code = result.returncode
        with local(root, (directory / "report.json").relative_to(root).as_posix()).open("xb") as report:
            fenced = re.fullmatch(rb"\s*```json\s+(.*?)\s*```\s*", result.stdout, re.S | re.I)
            report.write(fenced[1] if fenced and code == 0 else result.stdout)
        outside = check_scope(root, job, before, started)
    finally:
        # This job is the only writer of its exit record, even if another job holds the lock.
        save(directory / "exit.json", {"exit": code, "ended": time.time_ns(), "outside": outside})
    returned(directory)
    print("Job returned. Run finish to check the saved report.")


def validate_report(job: dict, report: dict) -> None:
    used = report.get("skills")
    if not isinstance(used, list) or not all(isinstance(name, str) for name in used):
        raise ValueError("List skills used in the report.")
    missing = set(job["skills"]) - set(used)
    if missing:
        raise ValueError(f"Report missing required skills: {sorted(missing)}")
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
        raise ValueError("Resolve blocking findings and require verdict pass with blocking [].")


def check_reviews(root: Path, job: dict) -> None:
    needed = {"verifier"}
    if job["security"] == "yes":
        needed.add("security-reviewer")
    current = snapshot(root, job["owned"])
    jobs = folder(root, job["task"], job["job"]).parent
    open_findings = {role: blockers(root, job["task"], job["job"], role) for role in REVIEWERS}
    for path in jobs.glob("*/review.json"):
        review = returned(path.parent)
        if review["review"] != job["job"]:
            continue
        if review["job"].casefold() == job["job"].casefold() or review["role"] not in REVIEWERS:
            raise ValueError("Require a different reviewer or verifier job. No self-review.")
        if review["owned"] != job["owned"] or review["security"] != job["security"]:
            raise ValueError("Review scope or security classification differs from the job.")
        review_route(review, job)
        if review["content"] != current:
            continue
        validate_report(review, load(path))
        open_findings[review["role"]].difference_update(review["prior_blockers"])
        needed.discard(review["role"])
    if any(open_findings.values()):
        raise ValueError(f"Open blocking findings. Get a fresh review: {open_findings}")
    if needed:
        raise ValueError(f"Missing or stale independent review. Run and finish: {sorted(needed)}")


def finish(root: Path, args: argparse.Namespace) -> None:
    directory = folder(root, args.task, args.job)
    with lock(root):
        installed.team(root, local(root, installed.MANIFEST))
        job = returned(directory)
        if (directory / "complete.json").exists() or (directory / "review.json").exists():
            raise ValueError("Already recorded. Use a new job for further work.")
        check_ownership(root, job)
        report_path = args.report or (directory / "report.json").relative_to(root).as_posix()
        report = load(local(root, report_path))
        if (directory / "blocked.json").exists():
            raise ValueError("This review reported blockers. Start a fresh review.")
        if job["role"] in REVIEWERS and (report.get("blocking") or report.get("verdict") == "fail"):
            save(directory / "blocked.json", report)
            raise ValueError("Open blocking findings. Repair the work and get a fresh review.")
        validate_report(job, report)
        if job["role"] in REVIEWERS:
            if job["content"] != snapshot(root, job["owned"]):
                raise ValueError("Stale review. Start a fresh review of the changed files.")
            save(directory / "review.json", report)
            print("Review recorded. Finish the reviewed job separately.")
        else:
            check_reviews(root, job)
            save(directory / "complete.json", report)
            print("Job complete. Apply the project closing rules.")


def init_warnings(root: Path) -> None:
    memory = importlib.import_module("check-memory")
    for error in memory.check(root):
        if error.startswith(("CLAUDE.md:", "Invalid memory configuration")):
            print(f"WARNING: {error}. Review the project memory limits before dispatch.")
    lines = local(root, ".gitignore").read_text(encoding="utf-8-sig").splitlines()
    entries = {line.rstrip().removeprefix("/") for line in lines}
    missing = [rule for rule in JOB_IGNORES if rule not in entries]
    if missing:
        if JOB_RECORDS in missing:
            print("WARNING: Job records may contain sensitive findings. Keep them private.")
        print("WARNING: Check .gitignore coverage and add any missing job rules.\n" + "\n".join(missing))


def blueprint_files(root: Path, action: str, extra: list[str] | None = None) -> dict[str, Path]:
    """Map only shipped files. Updates consider optional skills already in the manifest."""
    source = Path(__file__).resolve().parents[1]
    if not root.is_dir() or root == source:
        raise ValueError(f"Choose a separate project directory with {action} --root.")
    if not (source / "canonical/roles.json").is_file():
        raise ValueError(f"Run {action} from the separate Blueprint package.")
    sync = importlib.import_module("sync-team")
    templates = sync.expected(source)
    if sync.check(source, templates):
        raise ValueError("Check the Blueprint templates with scripts/sync-team.py before installing.")
    available = {Path(name).parent.name for name in templates if "/skills/" in name}
    skills = available if extra is None else DEFAULT_SKILLS | set(extra)
    unknown = skills - available
    if unknown:
        raise ValueError(f"Unknown Blueprint skills: {sorted(unknown)}")
    paths = {name: local(source, name) for name in (
        "AGENTS.md", "CLAUDE.md", "memory-limits.json", "scripts/job.py", "scripts/check-installed.py",
        "scripts/check-memory.py", "docs/PROJECT-POLICY.md", "docs/MEMORY-POLICY.md", "docs/team-work/README.md")}
    for name in templates:
        _, tool, sub, rest = name.split("/", 3)
        if sub == "skills" and rest.split("/")[0] not in skills:
            continue
        prefix = ".agents" if tool == "codex" and sub == "skills" else f".{tool}"
        paths[f"{prefix}/{sub}/{rest}"] = local(source, name)
    return paths


def init(root: Path, extra: list[str]) -> None:
    """Install from the Blueprint package into a separate, approved target."""
    paths = blueprint_files(root, "init", extra)
    files = {
        ".gitignore": ("\n".join(JOB_IGNORES) + "\n").encode(),
        "docs/PROJECT-STATUS.md": b"# Project status\n\nSet project policy, models and routing before dispatch.\n",
        "docs/EXECUTION-CHECKLIST.md": b"# Active work\n",
        "docs/DECISIONS.md": b"# Project decisions\n",
        "docs/team-work/HANDOFF.md": b"# Current handoff\n\nNo jobs started.\n",
        "docs/team-work/LESSONS.md": b"# Lessons\n\n## Queue\n",
    }
    files.update({name: source.read_bytes() for name, source in paths.items()})
    links = [f"- [{Path(name).stem}]({name[5:]})" for name in files if name.startswith("docs/")]
    files["docs/KNOWLEDGE-INDEX.md"] = (
        "# Project knowledge index\n\n" + "\n".join(links) +
        "\n\nSee the Blueprint folder for setup, job instructions and checks in `docs/`, "
        "templates in `docs/team-work/` and optional skills in `canonical/skills/`.\n").encode()
    manifest = local(root, installed.MANIFEST)
    targets = {name: local(root, name) for name in files}
    approved = {}
    for name, path in targets.items():
        if path.exists():
            print(f"Existing, skipped: {name}")
            if manifest.exists() or not path.is_file() or path.read_bytes() != files[name]:
                continue
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as handle:
                handle.write(files[name])
        if name.startswith((".claude/", ".agents/", ".codex/", "scripts/")) or name in (
                "AGENTS.md", "CLAUDE.md", "docs/team-work/README.md", "docs/PROJECT-POLICY.md"):
            approved[name] = hashlib.sha256(files[name]).hexdigest()
    if manifest.exists():
        print(f"Existing, skipped: {installed.MANIFEST}")
    elif approved:
        save(manifest, {"schema_version": 1, "files": approved, "shipped": approved})
    else:
        raise ValueError("Review the existing files and create team-manifest.json with approved hashes.")
    init_warnings(root)
    print("Review skipped files, set models and routing, and approve the final manifest before dispatch.")


def replace_approved(root: Path, name: str, digest: str, content: bytes) -> None:
    """Stage beside the target, then recheck the approved bytes just before replacement."""
    path = local(root, name)
    handle = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    staged = Path(handle.name)
    try:
        with handle:
            handle.write(content)
        if hashlib.sha256(local(root, name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"File changed during update. Merge by hand: {name}")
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
            raise ValueError(f"Check the pending update against the original Blueprint: {name}")
        path = local(root, name)
        if path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == expected:
            data["files"][name] = expected
            data["shipped"][name] = shipped
            print(f"{'Would recover' if preview else 'Recovering'}: {name}")


def record_merges(root: Path, data: dict, sources: dict[str, Path], names: list[str], preview: bool) -> None:
    for name in dict.fromkeys(names):
        if name not in sources or name not in data["files"]:
            raise ValueError(f"Choose a managed Blueprint file already listed in the manifest: {name}")
        path = local(root, name)
        if not path.is_file():
            raise ValueError(f"Restore the reviewed merge before recording it: {name}")
        data["files"][name] = hashlib.sha256(path.read_bytes()).hexdigest()
        data["shipped"][name] = hashlib.sha256(sources[name].read_bytes()).hexdigest()
        print(f"{'Would record' if preview else 'Recording'} approved merge: {name}")


def update(root: Path, preview: bool, merges: list[str] | None = None) -> None:
    sources = blueprint_files(root, "update")
    manifest = local(root, installed.MANIFEST)
    original = manifest.read_bytes() if manifest.is_file() else b""
    before = hashlib.sha256(original).hexdigest()
    data = installed.read_manifest(root, manifest)
    approved = data["files"]
    shipped = data.setdefault("shipped", {})
    interrupted = "pending" in data
    if merges:
        if interrupted:
            raise ValueError("Rerun update without --record-merge to finish the interrupted update first.")
        record_merges(root, data, sources, merges, preview)
        if not preview:
            replace_approved(root, installed.MANIFEST, before, json.dumps(data, indent=2, ensure_ascii=False).encode())
        return
    if interrupted:
        recover_updates(root, data, sources, preview)
    prior_shipped = shipped.copy()
    changes = {}
    recorded = []
    for name, source in sources.items():
        if name not in approved:
            continue
        result = update_content(local(root, name), name, source, approved[name], shipped.get(name))
        if result is None:
            continue
        content, source_hash = result
        if hashlib.sha256(content).hexdigest() != approved[name]:
            changes[name] = content
            print(f"Would update: {name}" if preview else f"Updating: {name}")
        elif name not in shipped:
            recorded.append(name)
        shipped[name] = source_hash
    if recorded:
        print(f"{'Would record' if preview else 'Recording'} shipped hashes for {len(recorded)} matching files.")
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
                raise ValueError("Manifest changed during update. Check the installed files before retrying.")
            try:
                replace_approved(root, name, approved[name], content)
            except ValueError:
                if index == 0:  # First precondition failed before any file was replaced.
                    replace_approved(root, installed.MANIFEST, before, original)
                raise
            approved[name] = pending[name][0]
    payload = json.dumps(data, indent=2, ensure_ascii=False).encode()
    replace_approved(root, installed.MANIFEST, before, payload)
    print("Updated managed files and their hashes. Review manual merges and run the installed check.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    actions = parser.add_subparsers(dest="action", required=True)
    setup = actions.add_parser("init", allow_abbrev=False)
    setup.add_argument("--root", type=Path, default=Path.cwd())
    setup.add_argument("--skill", action="append", default=[], type=identifier)
    refresh = actions.add_parser("update", allow_abbrev=False)
    refresh.add_argument("--root", type=Path, required=True)
    refresh.add_argument("--preview", action="store_true")
    refresh.add_argument("--record-merge", action="append", metavar="PATH",
                         help="Approve a reviewed hand merge and record its Blueprint version. Repeat for each file.")
    launch = actions.add_parser("start", allow_abbrev=False)
    close = actions.add_parser("finish", allow_abbrev=False)
    for action in (launch, close):
        action.add_argument("--task", required=True, type=identifier)
        action.add_argument("--job", required=True, type=identifier)
    launch.add_argument("--role", choices=installed.ROLES, required=True)
    launch.add_argument("--tool", choices=["codex", "claude"], required=True)
    launch.add_argument("--skill", action="append", required=True, type=identifier)
    launch.add_argument("--own", action="append", required=True)
    launch.add_argument("--brief", required=True)
    launch.add_argument("--security", choices=["yes", "no"], required=True)
    launch.add_argument("--review", type=identifier)
    launch.add_argument("--run", action="store_true")
    close.add_argument("--report")
    args = parser.parse_args()
    try:
        if args.action == "update":
            update(args.root.resolve(), args.preview, args.record_merge)
            return 0
        if args.action == "init":
            init(args.root.resolve(), args.skill)
            return 0
        action = start if args.action == "start" else finish
        action(Path.cwd().resolve(), args)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.SubprocessError) as exc:
        print(f"STOP: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
