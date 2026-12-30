#!/usr/bin/env python3
"""Canonical template generator and drift check; Python 3.11+."""
import argparse
import hashlib
import os
import tempfile
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[1]
ROLES = {"manager", "architect", "builder", "security-reviewer", "verifier", "auditor"}
# Restricted Claude tool lists; unlisted roles inherit all tools. Skill lets a role load skills per job.
CLAUDE_TOOLS = {"auditor": "Read, Grep, Glob, Skill", "architect": "Read, Grep, Glob, Skill", "security-reviewer": "Read, Grep, Glob, Skill",
                "verifier": "Read, Grep, Glob, Bash, Skill"}
# Every role requires these skills. Claude preloads full copies in this order.
PRELOADED = ("team-governance", "living-documentation")
REQUIRED_SKILLS = {"blueprint-audit", "engineering-quality", "existing-project-audit", "independent-verification", "living-documentation", "repository-care", "security-privacy-review", "team-governance", "ui-accessibility-review"}

def safe_path(root, path):
    for p in [path, *path.parents]:
        if root in p.parents and (p.is_symlink() or getattr(p, "is_junction", lambda: False)()):
            raise ValueError(f"Linked managed path: {p.relative_to(root)}")
    if not path.resolve().is_relative_to(root.resolve()):
        raise ValueError("Managed path escapes root")
    return path

def claude(role, item):
    desc = item["description"]
    if not re.fullmatch(r"[a-z-]+ for an authorized engineering task\.", desc):
        raise ValueError("Invalid Claude description")
    body = "\n".join("- " + line for line in item["instructions"])
    tools = f"tools: {CLAUDE_TOOLS[role]}\n" if role in CLAUDE_TOOLS else ""
    skills = "".join(f"  - {name}\n" for name in PRELOADED)
    return (f"---\nname: team-{role}\ndescription: {desc}\nmodel: MODEL_ID_REQUIRED\n{tools}"
            f"skills:\n{skills}---\n\n{body}\n")

def pointer(name, data):
    text = data.decode("utf-8").replace("\r\n", "\n")
    if not text.startswith("---\n") or "\n---\n" not in text[4:]:
        raise ValueError(f"Skill needs a YAML header: {name}")
    header = text[:text.index("\n---\n", 4) + 5]
    body = (f"Pointer. Read `.agents/skills/{name}/SKILL.md` from the project root in full and follow it. "
            "Resolve relative paths in that file from its own folder.")
    return f"{header}\n{body}\n".encode("utf-8")

def codex(role, item):
    body = f"Required skills: {', '.join(PRELOADED)}\n" + "\n".join(item["instructions"])
    values = {"name": "team-" + role, "description": item["description"],
              "model": "MODEL_ID_REQUIRED", "developer_instructions": body}
    if role == "auditor":
        values["sandbox_mode"] = "read-only"
    text = "".join(f"{k} = {json.dumps(v, ensure_ascii=False)}\n" for k, v in values.items())
    if tomllib.loads(text) != values:
        raise ValueError("TOML round-trip failed")
    return text

# Register future native adapters here after testing their supported formats.
ADAPTERS = {"claude": (".md", claude), "codex": (".toml", codex)}

def expected(root):
    root = root.resolve()
    data = json.loads(safe_path(root, root / "canonical/roles.json").read_text(encoding="utf-8"))
    if not isinstance(data, dict) or type(data.get("schema_version")) is not int or data["schema_version"] != 1 or not isinstance(data.get("roles"), dict) or set(data["roles"]) != ROLES:
        raise ValueError("Invalid role schema")
    result = {}
    skills = sorted(safe_path(root, root / "canonical/skills").glob("*/SKILL.md"))
    missing = REQUIRED_SKILLS - {p.parent.name for p in skills}
    if missing:
        raise ValueError(f"Missing canonical skills: {sorted(missing)}")
    for p in skills:
        safe_path(root, p)
        if not p.is_file() or not p.read_text(encoding="utf-8").strip():
            raise ValueError(f"Invalid skill: {p.parent.name}")
    for platform, (suffix, render) in ADAPTERS.items():
        for role, item in data["roles"].items():
            if not isinstance(item, dict) or set(item) != {"description", "instructions"} or not item["instructions"] or not isinstance(item["instructions"], list):
                raise ValueError(f"Invalid role: {role}")
            if not isinstance(item["description"], str):
                raise ValueError(f"Invalid description: {role}")
            if any(not isinstance(x, str) or not x.strip() or "\n" in x or "\r" in x for x in item["instructions"]):
                raise ValueError(f"Invalid instructions: {role}")
            result[f"templates/{platform}/agents/team-{role}{suffix}"] = render(role, item).encode("utf-8")
        for p in skills:
            name, data_bytes = p.parent.name, p.read_bytes()
            if platform == "claude" and name not in PRELOADED:
                data_bytes = pointer(name, data_bytes)
            result[f"templates/{platform}/skills/{name}/SKILL.md"] = data_bytes
    return result

def normalized(data):
    return data.replace(b'\r\n', b'\n')

def check(root, files):
    root = root.resolve()
    errors = []
    for rel, data in files.items():
        p = root / rel
        safe_path(root, p)
        if not p.is_file() or normalized(p.read_bytes()) != normalized(data):
            errors.append(f"Missing or drifted: {rel}")
    for platform in ADAPTERS:
        for sub in ("agents", "skills"):
            for p in safe_path(root, root / "templates" / platform / sub).rglob("*"):
                safe_path(root, p)
                if p.is_file() and p.relative_to(root).as_posix() not in files:
                    errors.append(f"Unexpected template: {p.relative_to(root)}")
    return errors

def git_program(root):
    """Never run a git program that sits inside the checked project."""
    found = shutil.which("git.exe" if os.name == "nt" else "git")
    if not found or any(Path(place).is_relative_to(root)
                        for place in (os.path.abspath(found), os.path.realpath(found))):
        raise OSError("Install Git outside the project.")
    return os.path.abspath(found)

def install_launcher(root, templates):
    """Install only an approved, idle Blueprint release. Publish its hashes last."""
    home = Path(os.environ.get("AGENTIC_TEAM_HOME") or Path.home() / ".agentic-team")
    target = home / "launcher/v1"
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        raise ValueError("Install with python -I -S -B scripts/sync-team.py --install-launcher")
    if (not home.is_absolute() or target.resolve() != target or target.is_relative_to(root)
            or root.is_relative_to(target) or root != ROOT
            or any((folder / "team-manifest.json").exists() for folder in (target, *target.parents))):
        raise ValueError("Install from the trusted Blueprint into a separate, absolute, unlinked user folder.")
    git = [git_program(root), "-c", "core.fsmonitor=false"]
    status = subprocess.run([*git, "status", "--porcelain", "--untracked-files=all"], cwd=root, capture_output=True)
    if status.returncode:
        raise ValueError("Cannot check Blueprint Git status. Use a reviewed Git checkout.")
    if status.stdout:
        raise ValueError("Blueprint has uncommitted changes. Install from a clean, reviewed commit.")
    revision = subprocess.run([*git, "rev-parse", "--verify", "HEAD"], cwd=root, capture_output=True)
    if revision.returncode:
        raise ValueError("Cannot identify the Blueprint commit. Install from a reviewed Git checkout.")
    print(f"Installing Blueprint commit {revision.stdout.decode().strip()}")
    names = ["AGENTS.md", "CLAUDE.md", "memory-limits.json", "docs/PROJECT-POLICY.md",
             "docs/MEMORY-POLICY.md", "docs/team-work/README.md", "canonical/roles.json",
             "scripts/job.py", "scripts/check-installed.py", "scripts/check-memory.py",
             "scripts/sync-team.py", "scripts/project-stub.py", *templates,
             *(f"canonical/skills/{name}/SKILL.md" for name in REQUIRED_SKILLS)]
    files = {name: safe_path(root, root / name).read_bytes() for name in names}
    files["job.py"] = safe_path(root, root / "scripts/launcher.py").read_bytes()
    hashes = {name: hashlib.sha256(data).hexdigest() for name, data in files.items()}
    files["hashes.json"] = json.dumps(hashes, indent=2, sort_keys=True).encode()
    target.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        path = safe_path(target, target / name)
        if path.resolve() != path:
            raise ValueError(f"Use an unlinked launcher folder: {path}")
        path.parent.mkdir(parents=True, exist_ok=True)
        handle = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
        staged = Path(handle.name)
        try:
            with handle:
                handle.write(content)
            staged.replace(path)
        finally:
            staged.unlink(missing_ok=True)
        if path.read_bytes() != content:
            raise ValueError(f"Installed copy differs from the Blueprint: {name}. Reinstall before use.")
    print(f'Installed and verified. From the project root run python -I -S -B "{target / "job.py"}" --help')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="Check for template drift without writing (default).")
    mode.add_argument("--install-launcher", action="store_true")
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    try:
        files = expected(root)
        if args.preview:
            for item in check(root, files):
                print(item)
            print("Preview only; no files changed.")
            return 0
        if args.write:
            for rel in files:
                p = root / rel
                safe_path(root, p)
                if p.exists() and not p.is_file():
                    raise ValueError(f"Not a regular file: {rel}")
            unexpected = [item for item in check(root, files) if item.startswith("Unexpected")]
            if unexpected:
                raise ValueError("; ".join(unexpected))
            for rel, data in files.items():
                p = root / rel
                if p.is_file() and normalized(p.read_bytes()) == normalized(data):
                    continue
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(data)
        errors = check(root, files)
        if not errors and args.install_launcher:
            install_launcher(root, files)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"PASS: {len(files)} templates match canonical sources.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
