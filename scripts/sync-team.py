#!/usr/bin/env python3
"""Canonical template generator and drift check; Python 3.11+."""
import argparse
import json
from pathlib import Path
import re
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[1]
ROLES = {"manager", "architect", "builder", "security-reviewer", "verifier"}

def claude(role, item):
    desc = item["description"]
    if not re.fullmatch(r"[a-z-]+ for an authorized engineering task\.", desc):
        raise ValueError("Invalid Claude description")
    body = "\n".join("- " + line for line in item["instructions"])
    return (f"---\nname: team-{role}\ndescription: {desc}\nmodel: MODEL_ID_REQUIRED\n"
            f"skills:\n  - team-governance\n---\n\n{body}\n")

def codex(role, item):
    body = "\n".join(item["instructions"])
    values = {"name": "team-" + role, "description": item["description"],
              "model": "MODEL_ID_REQUIRED", "developer_instructions": body}
    text = "".join(f"{k} = {json.dumps(v, ensure_ascii=False)}\n" for k, v in values.items())
    if tomllib.loads(text) != values:
        raise ValueError("TOML round-trip failed")
    return text

# Register future native adapters here after testing their supported formats.
ADAPTERS = {"claude": (".md", claude), "codex": (".toml", codex)}

def expected(root):
    data = json.loads((root / "canonical/roles.json").read_text(encoding="utf-8"))
    if data["schema_version"] != 1 or set(data["roles"]) != ROLES:
        raise ValueError("Invalid role schema")
    result = {}
    skills = sorted((root / "canonical/skills").glob("*/SKILL.md"))
    if not any(p.parent.name == "team-governance" for p in skills):
        raise ValueError("Missing governance skill")
    for platform, (suffix, render) in ADAPTERS.items():
        for role, item in data["roles"].items():
            if set(item) != {"description", "instructions"} or not item["instructions"] or not isinstance(item["instructions"], list):
                raise ValueError(f"Invalid role: {role}")
            if any(not isinstance(x, str) or not x.strip() or "\n" in x or "\r" in x for x in item["instructions"]):
                raise ValueError(f"Invalid instructions: {role}")
            result[f"templates/{platform}/agents/team-{role}{suffix}"] = render(role, item).encode("utf-8")
        for p in skills:
            result[f"templates/{platform}/skills/{p.parent.name}/SKILL.md"] = p.read_bytes()
    return result

def normalized(data):
    return data.replace(b'\r\n', b'\n')

def check(root, files):
    errors = []
    for rel, data in files.items():
        p = root / rel
        if any(q.is_symlink() for q in [p, *p.parents] if root in q.parents):
            errors.append(f"Symlink in managed path: {rel}")
        elif not p.is_file() or normalized(p.read_bytes()) != normalized(data):
            errors.append(f"Missing or drifted: {rel}")
    for platform in ADAPTERS:
        for sub in ("agents", "skills"):
            for p in (root / "templates" / platform / sub).rglob("*"):
                if p.is_file() and p.relative_to(root).as_posix() not in files:
                    errors.append(f"Unexpected template: {p.relative_to(root)}")
    return errors

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    mode = parser.add_mutually_exclusive_group()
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
                if any(q.is_symlink() for q in [p, *p.parents] if root in q.parents):
                    raise ValueError(f"Symlink in managed path: {rel}")
            for rel, data in files.items():
                p = root / rel
                if p.is_file() and normalized(p.read_bytes()) == normalized(data):
                    continue
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(data)
        errors = check(root, files)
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
