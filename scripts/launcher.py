"""Trusted per-user entry point. Never add a project or helper folder to sys.path."""
import sys

if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
    sys.exit('STOP: Use python -I -S -B "' + __file__ + '" with the same arguments.')

import hashlib
import json
import os
from pathlib import Path
import types


def verified_files(base):
    """Read source bytes once. Neither the import machinery nor a bytecode cache chooses them."""
    home = Path(os.environ.get("AGENTIC_TEAM_HOME") or Path.home() / ".agentic-team")
    project = Path.cwd().resolve()
    if (not home.is_absolute() or base != home / "launcher/v1" or base.resolve() != base
            or base.is_relative_to(project) or project.is_relative_to(base)
            or any((folder / "team-manifest.json").exists() for folder in (base, *base.parents))
            or any(Path(p).resolve().is_relative_to(project) for p in [sys.executable, *sys.path])):
        raise ValueError("Use an outside Python and the installed launcher from the project root.")
    manifest = base / "hashes.json"
    if manifest.resolve() != manifest or manifest.stat().st_nlink != 1:
        raise ValueError("Linked launcher manifest")
    hashes = json.loads(manifest.read_bytes())
    scripts = ("check-installed", "check-memory", "sync-team", "job")
    required = {"job.py", "scripts/project-stub.py", *(f"scripts/{name}.py" for name in scripts)}
    if not isinstance(hashes, dict) or not required.issubset(hashes):
        raise ValueError("Incomplete launcher manifest")
    files = {}
    for name, expected in hashes.items():
        path = base / name
        if (not path.is_relative_to(base) or path.resolve() != path or not path.is_file()
                or path.stat().st_nlink != 1):
            raise ValueError(f"Missing or linked launcher file: {name}")
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError(f"Launcher hash mismatch: {name}")
        files[name] = data
    return {name: files[f"scripts/{name}.py"] for name in scripts}


def main():
    base = Path(__file__).absolute().parent
    try:
        files = verified_files(base)
    except (OSError, ValueError, RecursionError) as exc:
        sys.exit(f"STOP: {exc}. Reinstall from the trusted Blueprint before retrying.")
    for name, data in files.items():
        module = types.ModuleType(name)
        module.__file__ = str(base / "scripts" / (name + ".py"))
        sys.modules[name] = module
        exec(compile(data, module.__file__, "exec"), vars(module))
    if sys.argv[1:2] in (["check-installed"], ["check-memory"]):
        check = sys.argv.pop(1)
        if check == "check-memory" and "--root" not in sys.argv[1:]:
            sys.argv.extend(["--root", str(Path.cwd())])
        return sys.modules[check].main(prog=sys.modules["check-installed"].launcher_command() + " " + check)
    return sys.modules["job"].main()


if __name__ == "__main__":
    sys.exit(main())
