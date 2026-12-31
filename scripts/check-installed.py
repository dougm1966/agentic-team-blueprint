#!/usr/bin/env python3
"""Check a trusted, owner-approved installed-file manifest without writing."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import sys
import tomllib

# A project may add the Auditor later. Until it does, the five core roles are a complete team.
CORE_ROLES = ("manager", "architect", "builder", "security-reviewer", "verifier")
ROLES = (*CORE_ROLES, "auditor")
ROLE_SKILLS = {"team-governance", "living-documentation"}
TEAM = "docs/team-work"
MANIFEST = "team-manifest.json"
TEAM_RULES = (
    "- The human owner approves scope, consequential actions and routing.",
    "- Investigate read-only first.",
    "- Preserve unrelated work.",
    "- Parallelize independent reads and isolated disjoint writes; one writer per application surface.",
    "- Do not create worktrees, branches, commits, pushes, deployments, destructive operations, migrations, "
    "credential changes, paid calls or live mutations without the applicable explicit authorization.",
    "- Builder implements bounded authorized changes; independent security/privacy reviewer and verifier "
    "start fresh, preferably in another model family/application.",
    "- A same-builder self-check is not independent verification.",
    "- Use the Builder row for ordinary builds. With --security yes, use the Security builder row and "
    "team-builder role, then a fresh, separate reviewer and verifier. All three use the security app named "
    'in the team guide, as do all security reviews. Label same-tool reviews "not cross-model" in the brief and report.',
    "- If a provider flags a request, stop, tell the owner, and never reword or resend it.",
    "- Every brief states outcome, exclusions, ownership, allowed checks, acceptance criteria and stop conditions.",
    "- No secrets or private customer data in prompts, Git or reports.",
)


GUIDE = f"{TEAM}/README.md"
UNCHOSEN = ("UNSET", "MODEL_ID_REQUIRED")
MODEL_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/-]*")
MODEL_QUESTION = "Which app (Codex or Claude) and exact model should each of these roles use"


def launcher_command() -> str:
    home = Path(os.environ.get("AGENTIC_TEAM_HOME") or Path.home() / ".agentic-team")
    return f'python -I -S -B "{home / "launcher/v1/job.py"}"'


def routing_rows(guide: str) -> list[tuple[str, list[str]]]:
    """Read the model table: each role name with its columns."""
    required = {*ROLES, "security builder"}
    rows = []
    for line in guide.splitlines():
        if line.startswith("|"):
            columns = [value.strip() for value in line.strip("|").split("|")]
            name = columns[0].lower().replace("security & privacy reviewer", "security-reviewer")
            if name in required:
                rows.append((name, columns))
    return rows


def codex_default() -> str | None:
    """Read only the model line above the first table of Codex's own settings. Secrets sit elsewhere."""
    path = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "config.toml"
    try:
        with path.open(encoding="utf-8-sig") as handle:
            for line in handle:
                if line.lstrip().startswith("["):
                    break
                found = re.match(r"""\s*model\s*=\s*(["'])(.*?)\1\s*(?:#.*)?$""", line)
                if found:
                    return found[2] if MODEL_ID.fullmatch(found[2]) else None
    except (OSError, UnicodeDecodeError):
        return None
    return None


def model_question(root: Path) -> str | None:
    """Say what to ask the owner while any role has no chosen model."""
    path = local(root, GUIDE)
    guide = path.read_text(encoding="utf-8-sig") if path.is_file() else ""
    rows = routing_rows(guide)
    roles = {name for name, _ in rows}
    required = {*CORE_ROLES, "security builder"}
    if any(local(root, name).is_file() for name in (".claude/agents/team-auditor.md",
                                                    ".codex/agents/team-auditor.toml")):
        required.add("auditor")
    complete = (required <= roles and len(roles) == len(rows) and all(
        len(columns) == 4 and columns[1].lower() in ("claude", "codex")
        and MODEL_ID.fullmatch(columns[2]) and columns[2].upper() not in UNCHOSEN
        for _, columns in rows))
    used = {(columns[1].lower(), "builder" if name == "security builder" else name)
            for name, columns in rows if len(columns) >= 2}
    unused = []
    names = {name for name, columns in rows
             if any(value.upper() in UNCHOSEN for value in columns[1:3])}
    for tool, suffix in (("claude", ".md"), ("codex", ".toml")):
        for role in ROLES:
            file = local(root, f".{tool}/agents/team-{role}{suffix}")
            if file.is_file() and role_info(file, tool)[0] in UNCHOSEN:
                if complete and (tool, role) not in used:
                    unused.append(f"{tool.capitalize()} team-{role}")
                else:
                    names.add(role)
    note = "Placeholder roles not used by the model table: " + ", ".join(unused) + "." if unused else ""
    if not names:
        return note or None
    default = codex_default()
    suggestion = (f"Suggested answer for Codex, its own configured default: {default}." if default
                  else "Codex's default model could not be read, so ask for it plainly.")
    return ((note + "\n" if note else "") +
            f"OPEN: model not chosen yet: ask the owner. Ask: \"{MODEL_QUESTION}: {', '.join(sorted(names))}?\" "
            f"{suggestion} For Claude, ask plainly. Its settings file can hold secrets and is not opened. "
            f"Record each answer in the model table in {GUIDE} and the matching role file, then record approved "
            "edits with update --record-merge. Launcher jobs stay blocked until then. With the launcher off, the owner names the app and model in each brief meanwhile.")


class LinkedPath(ValueError):
    """A link is never an acceptable managed path."""


def identifier(value: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}", value):
        raise ValueError(f"Use a simple task, job, role or skill name: {value}")
    return value


def local(root: Path, name: str) -> Path:
    rel = PurePosixPath(name)
    if (rel.is_absolute() or not rel.parts or ".." in rel.parts or "\\" in name
            or ":" in name or rel.as_posix() != name):
        raise ValueError(f"Use a project-relative path with forward slashes: {name}")
    for part in rel.parts:
        if (part.endswith((".", " ")) or re.search(r'[<>|?*"\x00-\x1f]', part)
                or re.fullmatch(r"(?:CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³])(?:\..*)?", part, re.I)):
            raise ValueError(f"Invalid project path: {name}. Use a valid file name without reserved characters or device names.")
    path = root / rel
    for parent in (path, *path.parents):
        if parent == root:
            break
        if parent.is_symlink() or (os.name == "nt" and parent.exists()
                                   and parent.lstat().st_file_attributes & 0x400):
            raise LinkedPath(f"Linked path: {name}. Choose an ordinary project file or directory instead.")
    if not path.resolve().is_relative_to(root):
        raise ValueError(f"Path outside project: {name}. Choose a file inside the project.")
    # Windows short names (GIT~1) reach a folder under another name and get around ownership checks.
    full = path.resolve().relative_to(root).as_posix()
    if full.casefold() != name.casefold():
        raise ValueError(f"Use the full name of this path, {full}, instead of {name}.")
    return path


def linked(entry) -> bool:
    """Accept a Path or a directory entry."""
    return entry.is_symlink() or (os.name == "nt" and bool(
        entry.stat(follow_symlinks=False).st_file_attributes & 0x400))


def walk(root: Path, name: str):
    """List everything below a folder with forward-slash names. Never enter a link."""
    folders = [name]
    while folders:
        folder = folders.pop()
        with os.scandir(root / folder) as entries:
            for entry in entries:
                rel, link = f"{folder}/{entry.name}", linked(entry)
                yield rel, entry, link
                if not link and entry.is_dir(follow_symlinks=False):
                    folders.append(rel)


def environment_file(name: str) -> bool:
    basename = PurePosixPath(name).name.casefold()
    return basename == ".env" or basename.startswith(".env.")


def read_text(path: Path) -> str:
    if environment_file(path.name):
        raise ValueError("Use a project document, never an environment file.")
    if not path.is_file():
        raise ValueError(f"Missing file: {path}. Restore the approved file before retrying.")
    content = path.read_text(encoding="utf-8")
    if not content.strip():
        raise ValueError(f"Empty file: {path}. Restore the approved contents before retrying.")
    return content


def unique_keys(pairs: list) -> dict:
    """A repeated key would let the last value silently replace an earlier one."""
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("Repeated key")
    return data


def read_json(path: Path, *, content: bytes | None = None) -> dict:
    if environment_file(path.name):
        raise ValueError("Use a JSON document, never an environment file.")
    try:
        raw = path.read_bytes() if content is None else content
        data = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_keys)
        if not isinstance(data, dict):
            raise ValueError
        return data
    except (ValueError, OSError, RecursionError):
        raise ValueError(f"Restore {path.name} as a valid UTF-8 JSON object with each key once and try again.") from None


def check_project_rules(root: Path) -> None:
    path = local(root, "AGENTS.md")
    lines = path.read_text(encoding="utf-8-sig").splitlines() if path.is_file() else []
    missing = [rule for rule in TEAM_RULES if rule not in lines]
    if missing:
        raise ValueError("Add these missing team rules to the project's AGENTS.md, keeping its own instructions. "
                         "Then review and approve its hash in team-manifest.json.\n" + "\n".join(missing))


def read_manifest(root: Path, manifest: Path) -> dict:
    if not manifest.exists():
        raise ValueError(f"Missing {manifest.name}. Run {launcher_command()} init --root \"{root}\". "
                         "Review skipped files and add their owner-approved SHA-256 hashes to files in team-manifest.json.")
    data = read_json(manifest)
    if (set(data) - {"shipped", "pending"} != {"schema_version", "files"} or type(data["schema_version"]) is not int
            or data["schema_version"] != 1 or not isinstance(data["files"], dict) or not data["files"]):
        raise ValueError(f"Restore the approved version 1 file list in {manifest.name}.")
    for name, digest in data["files"].items():
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError(f"Restore the approved file hashes in {manifest.name}.")
        try:
            local(root, name)
        except ValueError:
            raise ValueError(f"Fix the project-relative paths in {manifest.name}.") from None
    shipped = data.get("shipped", {})
    if not isinstance(shipped, dict) or any(
            name not in data["files"] or not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest)
            for name, digest in shipped.items()):
        raise ValueError(f"Restore the shipped file hashes in {manifest.name} from a trusted Blueprint copy.")
    pending = data.get("pending", {})
    if not isinstance(pending, dict) or any(
            name not in data["files"] or not isinstance(pair, list) or len(pair) != 2
            or any(not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value) for value in pair)
            for name, pair in pending.items()):
        raise ValueError(f"Restore the pending update hashes in {manifest.name} from a trusted copy.")
    return data


def manifest_files(root: Path, manifest: Path) -> dict:
    data = read_manifest(root, manifest)
    if "pending" in data:
        raise ValueError(f'Interrupted update. Before dispatch, run {launcher_command()} update --root "{root}" '
                         "from the project root.")
    return data["files"]


def check(root, manifest):
    root = root.resolve()
    if not root.is_dir():
        raise ValueError("Project root is not a directory. Set --root to an existing project directory.")
    errors = []
    for name, digest in manifest_files(root, manifest).items():
        path = local(root, name)
        if environment_file(name):
            errors.append(f"Keep environment files out of the manifest: {name}")
        elif not path.is_file():
            errors.append(f"Missing: {name}")
        elif hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            errors.append(f"Drift: {name}")
    return errors


def role_info(path: Path, tool: str) -> tuple[str, set[str]]:
    text = read_text(path)
    if tool == "codex":
        try:
            data = tomllib.loads(text)
            body = data["developer_instructions"]
            name, model = data["name"], data["model"]
            if not isinstance(body, str):
                raise TypeError
        except (ValueError, KeyError, TypeError, RecursionError):
            raise ValueError(f"Restore the approved TOML role with name, model and developer_instructions in {path}") from None
        skills = data.get("skills", [])
        if not isinstance(skills, list):
            raise ValueError(f"Expected a skills list in {path}")
        for line in re.findall(r"^Required skills: (.+)$", body, re.M):
            skills.extend(line.replace(",", " ").split())
    else:
        if not text.startswith("---\n") or "\n---\n" not in text[4:]:
            raise ValueError(f"Fix Claude role header: {path}")
        header, body = text[4:].split("\n---\n", 1)
        name = re.findall(r"^name: (.+)$", header, re.M)
        model = re.findall(r"^model: (.+)$", header, re.M)
        if len(name) != 1 or len(model) != 1:
            raise ValueError(f"Set one name and model in {path}")
        name, model = name[0], model[0]
        skills = []
        declarations = re.findall(r"^skills:([^\n]*)", header, re.M)
        if len(declarations) > 1 or any(value.strip() for value in declarations):
            raise ValueError(f"Use one block list for skills in {path}")
        if declarations:
            block = header.split("\nskills:", 1)[-1].splitlines()[1:]
            for line in block:
                if not line.startswith((" ", "\t")):
                    break
                if not line.strip().startswith("- "):
                    raise ValueError(f"Fix skills list in {path}")
                skills.append(line.strip()[2:])
            if not skills:
                raise ValueError(f"List the required skills in {path}")
    if name != path.stem or not body.strip() or not isinstance(model, str) or not model.strip():
        raise ValueError(f"Fix role name, model or instructions in {path}")
    return model, {identifier(skill) for skill in skills}


def extra_agent_name(path: Path, tool: str) -> str:
    """Find the name an unlisted agent loads under. Refuse a name that cannot be read plainly."""
    unclear = ValueError(f"Give this project agent one plain name line so it can be checked: {path}")
    text = path.read_bytes().decode("utf-8-sig", errors="replace")
    if tool == "codex":
        try:
            name = tomllib.loads(text).get("name", path.stem)
        except (ValueError, RecursionError):
            if any(f"team-{role}" in text.casefold() for role in ROLES):
                raise unclear from None
            return path.stem
        if not isinstance(name, str):
            raise unclear
        return name.strip()
    header = re.match(r"\s*---[^\n]*\n(.*?)(?:\n---|\Z)", text.replace("\r\n", "\n"), re.S)
    if not header:
        return path.stem
    names = re.findall(r"""^["']?name["']?[ \t]*:(.*)$""", header[1], re.M)
    if not names and not re.search(r"""\bname["']?\s*:""", header[1]):
        return path.stem
    plain = re.fullmatch(r"""\s*(["']?)([\w .-]+?)\1\s*(?:\s#.*)?""", names[0]) if len(names) == 1 else None
    if not plain:
        raise unclear
    return plain[2].strip()


def check_extra_agents(root: Path, tool: str, suffix: str, names: set[str]) -> None:
    """Search subfolders too. Both apps identify an agent by the name inside its file."""
    folder = f".{tool}/agents"
    if not local(root, folder).is_dir():
        return
    expected = {f"{folder}/{name}{suffix}" for name in names}
    for rel, entry, link in sorted(walk(root, folder), key=lambda item: item[0]):
        if link:
            raise LinkedPath(f"Replace this linked agent path with project files so it can be checked: {rel}")
        if rel in expected or not rel.casefold().endswith(suffix) or not entry.is_file(follow_symlinks=False):
            continue
        if environment_file(rel):
            continue
        name = extra_agent_name(root / rel, tool)
        if name.casefold() in {value.casefold() for value in names}:
            raise ValueError(f"Rename or remove {rel}. It repeats the team role name {name}.")
        print(f"Note: extra project agent {rel} is outside the manifest.")


@contextmanager
def job_context(root: Path, directory: Path):
    """Identify the job folder when a saved record cannot be used."""
    try:
        yield
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        name = directory.relative_to(root).as_posix()
        raise ValueError(f"Check {name}: {exc} Restore the original {name}/job.json from a trusted copy. "
                         "If unavailable, hard stop. No job in this project starts until the record is readable. "
                         "The owner must decide how to recover it.") from exc


def team(root: Path, manifest: Path, requested: list[str] = (), role: str = "") -> dict:
    """Check the approved baseline, paired roles and all declared skills."""
    root = root.resolve()
    approved = manifest_files(root, manifest)
    check_project_rules(root)
    if "AGENTS.md" not in approved:
        raise ValueError("Review AGENTS.md and add its approved SHA-256 hash to team-manifest.json.")
    errors = check(root, manifest)
    if errors:
        raise ValueError("Restore or review the approved copies: " + ", ".join(errors) +
                         ". Restore missing or changed files from the approved backup, or, for an edit the owner approved, "
                         f"record the file's new hash in {MANIFEST}. "
                         "Remove environment file entries from team-manifest.json with owner approval.")
    roles = {}
    skills = set(requested)
    for tool, suffix in (("claude", ".md"), ("codex", ".toml")):
        names = {f"team-{name}" for name in (*CORE_ROLES, *([role] if role else []))}
        names.update(Path(rel).stem for rel in approved
                     if Path(rel).parent == Path(f".{tool}/agents") and rel.endswith(suffix))
        check_extra_agents(root, tool, suffix, names)
        for name in sorted(names):
            rel = f".{tool}/agents/{identifier(name)}{suffix}"
            path = local(root, rel)
            if not path.is_file() or rel not in approved:
                raise ValueError(f"Install and approve the {tool} role: {rel}")
            try:
                model, required = role_info(path, tool)
            except ValueError as exc:
                raise ValueError(f"{exc}. Restore the approved role in {rel} and verify its hash in {MANIFEST}.") from None
            missing = ROLE_SKILLS - required
            if missing:
                raise ValueError(f"Missing required skills in {rel}: {sorted(missing)}. "
                                 f'Run {launcher_command()} update --root "{root}" '
                                 "--preview. With owner approval, apply the update without --preview. "
                                 "For manual merges add the missing skills to the role and use update --record-merge "
                                 "after approval. See docs/ADOPTION.md in the Blueprint folder.")
            roles[tool, name] = (path, model, required)
            skills.update(required)
    for tool, name in roles:
        other = "codex" if tool == "claude" else "claude"
        if (other, name) not in roles:
            suffix = ".toml" if other == "codex" else ".md"
            raise ValueError(f"Install the matching {other} role for {name} in .{other}/agents/{name}{suffix} "
                             "and add its approved hash to team-manifest.json.")
    records = local(root, TEAM)
    for record in records.glob("*/jobs/*/job.json"):
        with job_context(root, record.parent):
            data = read_json(local(root, record.relative_to(root).as_posix()))
            if not isinstance(data.get("skills"), list) or not data["skills"]:
                raise ValueError("List required skills in job.json")
            skills.update(data["skills"])
    for skill in sorted(skills):
        for folder in (".agents", ".claude"):
            rel = f"{folder}/skills/{identifier(skill)}/SKILL.md"
            if rel not in approved or not local(root, rel).is_file():
                raise ValueError(f"Install and approve skill {skill}: {rel}. Check --skill. For a valid skill "
                                 "preview the update for missing default skills or use init --skill for an optional skill. "
                                 "Review both copies. See docs/ADOPTION.md in the Blueprint folder.")
            read_text(local(root, rel))
    return roles

def main(prog=None):
    parser = argparse.ArgumentParser(prog=prog, description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--skill", action="append", default=[])
    args = parser.parse_args()
    try:
        team(args.root, args.manifest, args.skill)
        guide = read_text(local(args.root.resolve(), GUIDE))
        routes = re.findall(r"^ACTIVE ROUTE:(.*)$", guide, re.M)
        if len(routes) != 1 or routes[0].strip() not in ("blended", "single-app", "UNSET"):
            raise ValueError(f"Set one ACTIVE ROUTE in {GUIDE} to blended, single-app or UNSET.")
    except (OSError, ValueError, TypeError, AttributeError, KeyError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print("PASS: project team rules, approved files, paired roles and declared skills.")
    question = model_question(args.root.resolve())
    if question:
        print(question)
    return 0

if __name__ == "__main__":
    sys.exit(main())
