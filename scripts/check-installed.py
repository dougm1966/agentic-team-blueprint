#!/usr/bin/env python3
"""Check a trusted, owner-approved installed-file manifest without writing."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import sys

def check(root, manifest):
    root = root.resolve()
    data = json.loads(manifest.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or set(data) != {"schema_version", "files"} or type(data["schema_version"]) is not int or data["schema_version"] != 1 or not isinstance(data["files"], dict) or not data["files"]:
        raise ValueError("Invalid or empty manifest")
    if not root.is_dir():
        raise ValueError("Project root is not a directory")
    errors = []
    for name, digest in data["files"].items():
        rel = PurePosixPath(name)
        if rel.is_absolute() or not rel.parts or ".." in rel.parts or "\\" in name or ":" in name or rel.as_posix() != name or any(part.endswith((".", " ")) or re.search(r"[<>|?*\"\x00-\x1f]", part) or re.fullmatch(r"(?:CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³])(?:\\..*)?", part, re.I) for part in rel.parts):
            raise ValueError(f"Invalid relative path: {name}")
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError(f"Invalid digest: {name}")
        path = root.joinpath(*rel.parts)
        if any(p.is_symlink() or getattr(p, "is_junction", lambda: False)() for p in [path, *path.parents] if root in p.parents) or not path.resolve().is_relative_to(root):
            errors.append(f"Symlink: {name}")
        elif not path.is_file():
            errors.append(f"Missing: {name}")
        elif hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            errors.append(f"Drift: {name}")
    return errors

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args()
    try:
        errors = check(args.root, args.manifest)
    except (OSError, ValueError, TypeError, AttributeError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("PASS: listed installed files match the approved manifest.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
