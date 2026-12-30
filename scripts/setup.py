#!/usr/bin/env python3
"""Set up, update or check a project straight from the Blueprint folder. No launcher needed.

This entry point never starts a job. Starting jobs with access limits is what the optional
launcher is for; see docs/GUIDE.md.
"""
import importlib
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ACTIONS = ("init", "update", "check-installed", "check-memory")


def main() -> int:
    action = sys.argv[1] if len(sys.argv) > 1 else ""
    if action not in ACTIONS:
        print(f"STOP: Use one of: {', '.join(ACTIONS)}. To start jobs, turn the launcher on; see docs/GUIDE.md.",
              file=sys.stderr)
        return 1
    if any((folder / "team-manifest.json").exists() for folder in (HERE, *HERE.parents)):
        print("STOP: Run setup from a separate Blueprint folder, not from inside a project.", file=sys.stderr)
        return 1
    if action in ("init", "update"):
        state = subprocess.run(["git", "-C", str(HERE.parent), "status", "--porcelain"], capture_output=True, text=True)
        if state.returncode or state.stdout.strip():
            print("WARNING: This Blueprint folder is not a clean Git commit. Set up from a clean, reviewed commit.")
    sys.path.insert(0, str(HERE))
    installed = importlib.import_module("check-installed")
    command = f'python -I -S -B "{Path(__file__).resolve()}"'
    installed.launcher_command = lambda: command
    if action in ("check-installed", "check-memory"):
        del sys.argv[1]
        if action == "check-memory" and "--root" not in sys.argv[1:]:
            sys.argv.extend(["--root", str(Path.cwd())])
        return importlib.import_module(action).main(prog=f"{command} {action}")
    job = importlib.import_module("job")
    job.launcher_command = installed.launcher_command
    return job.main()


if __name__ == "__main__":
    sys.exit(main())
