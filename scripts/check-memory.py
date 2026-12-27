#!/usr/bin/env python3
"""Read-only memory checks with owner-configurable limits. Python 3.11+."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

DEFAULTS = {
    "AGENTS.md": (100, 12000),
    "CLAUDE.md": (50, 4000),
    "docs/PROJECT-STATUS.md": (100, 10000),
    "docs/KNOWLEDGE-INDEX.md": (200, 20000),
    "docs/EXECUTION-CHECKLIST.md": (200, 20000),
    "docs/DECISIONS.md": (250, 25000),
    "docs/team-work/LESSONS.md": (150, 15000),
    "docs/team-work/HANDOFF.md": (100, 10000),
}
LIMITS = DEFAULTS
DONE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+\[[xX]\](?:\s|$)", re.M)
HISTORY = re.compile(r"^\s*#{1,6}\s+(?:completed tasks?|task log|task history|completion log|changelog|historical work|work completed|recent completions)\b", re.I | re.M)
DATED = re.compile(r"^\s*(?:#{1,6}\s+|[-*+]\s+)?\d{4}-\d{2}-\d{2}\b", re.M)
USER_PATH = re.compile(rb"(?<![\w./-])(?:[a-z]:[\\/]+users[\\/]+|/(?:home|users)/)[^\\/\s]+", re.I)

def git_program(root):
    """Never run a git program that sits inside the checked project."""
    found = shutil.which("git.exe" if os.name == "nt" else "git")
    if not found or any(Path(place).is_relative_to(root)
                        for place in (os.path.abspath(found), os.path.realpath(found))):
        raise OSError("Install Git outside the project.")
    return os.path.abspath(found)

def tracked_document_errors(root):
    if not (root / ".git").exists():
        return []
    try:
        names = subprocess.run([git_program(root), "-c", "core.fsmonitor=false", "ls-files", "-z", "--cached"], cwd=root,
                               capture_output=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return ["Cannot list tracked documents. Check Git access and retry."]
    errors = []
    for raw in names.split(b"\0"):
        name = os.fsdecode(raw)
        path = root / name
        if path.suffix.lower() not in {".md", ".mdx", ".txt", ".rst", ".log", ".adoc", ".markdown"}:
            continue
        try:
            if (any(p.is_symlink() or getattr(p, "is_junction", lambda: False)()
                    for p in (path, *path.parents) if root in p.parents)
                    or not path.resolve().is_relative_to(root)):
                errors.append(f"{name}: cannot scan a linked document")
                continue
            if not path.exists():
                continue  # Tracked deletion in the working tree.
            with path.open("rb") as document:
                for number, line in enumerate(document, 1):
                    if USER_PATH.search(line):
                        errors.append(f"{name}:{number}: replace the absolute user path with <repo>")
        except OSError:
            errors.append(f"{name}: cannot scan tracked document")
    return errors

def settings(root):
    path = root / "memory-limits.json"
    if path.is_symlink():
        raise ValueError("memory-limits.json must not be a symlink")
    if not path.exists():
        return DEFAULTS.copy(), 80
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or set(data) != {"warning_percent", "limits"} or not isinstance(data["limits"], dict):
        raise ValueError("Invalid memory settings fields")
    warning = data["warning_percent"]
    if type(warning) is not int or not 1 <= warning < 100:
        raise ValueError("warning_percent must be an integer from 1 to 99")
    limits = DEFAULTS.copy()
    for name, pair in data["limits"].items():
        if name not in DEFAULTS or not isinstance(pair, list) or len(pair) != 2:
            raise ValueError(f"Invalid limit: {name}")
        if any(type(x) is not int or x <= 0 for x in pair):
            raise ValueError(f"Limits must be positive integers: {name}")
        limits[name] = tuple(pair)
    return limits, warning

def inspect(root):
    root = root.resolve()
    errors, warnings = [], []
    try:
        limits, threshold = settings(root)
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        return [f"Invalid memory configuration: {exc}"], []
    for name, (line_cap, byte_cap) in limits.items():
        path = root / name
        try:
            if any(p.is_symlink() or getattr(p, "is_junction", lambda: False)() for p in [path, *path.parents] if root in p.parents) or not path.resolve().is_relative_to(root):
                raise ValueError("symlink in managed path")
            data = path.read_bytes()
            content = data.decode("utf-8")
        except (OSError, UnicodeError, ValueError) as exc:
            errors.append(f"{name}: cannot read required UTF-8 file: {exc}")
            continue
        if not content.strip():
            errors.append(f"{name}: required document is empty")
        for value, cap, unit in [(len(content.splitlines()), line_cap, "lines"), (len(data), byte_cap, "bytes")]:
            if value > cap:
                errors.append(f"{name}: {value} {unit} exceeds {cap}")
            elif value * 100 >= cap * threshold:
                warnings.append(f"{name}: {value}/{cap} {unit}; review capacity")
        if name.endswith("EXECUTION-CHECKLIST.md") and DONE.search(content):
            errors.append(f"{name}: completed checkbox; preserve task record then remove from active queue")
        if name.endswith("PROJECT-STATUS.md"):
            if HISTORY.search(content) or DONE.search(content):
                errors.append(f"{name}: possible task history; keep only current state")
            if len(DATED.findall(content)) >= 3:
                warnings.append(f"{name}: repeated dated entries; review for task-log growth")
    errors.extend(tracked_document_errors(root))
    return errors, warnings

def check(root):
    return inspect(root.resolve())[0]

def main(prog=None):
    parser = argparse.ArgumentParser(prog=prog, description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    errors, warnings = inspect(args.root.resolve())
    for item in warnings:
        print("WARNING:", item, file=sys.stderr)
    for item in errors:
        print("FAIL:", item, file=sys.stderr)
    if errors:
        return 1
    print("PASS: memory checks; review any capacity warnings.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
