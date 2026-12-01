#!/usr/bin/env python3
"""Read-only document lifecycle checks. Python 3.8+, standard library only."""
import argparse
from pathlib import Path
import re
import sys

LIMITS = {
    "AGENTS.md": (50, 6000),
    "CLAUDE.md": (50, 4000),
    "docs/PROJECT-STATUS.md": (100, 10000),
    "docs/KNOWLEDGE-INDEX.md": (100, 10000),
    "docs/EXECUTION-CHECKLIST.md": (150, 15000),
    "docs/DECISIONS.md": (150, 15000),
    "docs/team-work/LESSONS.md": (100, 10000),
    "docs/team-work/HANDOFF.md": (80, 8000),
}
DONE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+\[[xX]\]\s", re.M)
HISTORY = re.compile(r"^\s*#{1,6}\s+(?:completed tasks?|task log|task history|completion log|changelog|historical work)\b", re.I | re.M)

def check(root):
    problems = []
    for name, (line_cap, byte_cap) in LIMITS.items():
        path = root / name
        try:
            data = path.read_bytes()
            content = data.decode("utf-8")
        except (OSError, UnicodeError) as exc:
            problems.append(f"{name}: cannot read required UTF-8 file: {exc}")
            continue
        lines = len(content.splitlines())
        if lines > line_cap:
            problems.append(f"{name}: {lines} lines exceeds {line_cap}")
        if len(data) > byte_cap:
            problems.append(f"{name}: {len(data)} bytes exceeds {byte_cap}")
        if name.endswith("EXECUTION-CHECKLIST.md") and DONE.search(content):
            problems.append(f"{name}: completed checkbox; preserve task record then remove from active queue")
        if name.endswith("PROJECT-STATUS.md") and (HISTORY.search(content) or DONE.search(content)):
            problems.append(f"{name}: possible task history; keep only current state")
    return problems

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    problems = check(args.root)
    if problems:
        for problem in problems:
            print(problem, file=sys.stderr)
        return 1
    print("PASS: required memory documents, size limits and basic lifecycle checks.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
