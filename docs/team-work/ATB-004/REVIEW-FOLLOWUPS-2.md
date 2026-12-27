# Re-check of the follow-up fixes (Claude, 2026-12-27, commit 683fb28)

**Verdict: READY TO MERGE.** F-1, F-2 and F-3 meet their "Fixed when" lines; each code fix's test fails with that fix reverted (F-2's test fails in its shared setup assertion, so the behaviour was also proven separately with a planted `git.exe`). Planted `.gitignore` files in `tests/`, `lib/` and `.claude/skills/x/` still stop a job. Clean clone, linked worktree and Windows line-ending installs work. No regression found. Ran on Windows, Python 3.13.3, real Git, fake model program. Not done: full suite (lead's rerun: 250 tests OK), real pytest/mypy/ruff, real Claude or Codex jobs, sandbox limits, Python 3.11/3.12, macOS or Linux.

Known limit, unchanged by this commit and documented at docs/GUIDE.md:354-356: the scan does not look inside `.venv`, `venv`, `node_modules`, `vendor`, or files Git ignores inside tool cache folders; run `git status --ignored` before accepting work.

- **N-1 low (open)** `scripts/job.py:1063`: the exception covers `.venv` but not `venv`; Python 3.13 writes a `*` `.gitignore` into every new virtual environment, so a job that creates `venv/` outside its owned paths hard stops. Fails safe. Fix: add `"venv"` to the set. Fixed when a job creating `venv/.gitignore` returns `outside: []` and `vendor/package/.gitignore` still stops.
- **N-2 info** docs/EXECUTION-CHECKLIST.md:3, docs/team-work/HANDOFF.md and docs/PROJECT-STATUS.md:3 are out of date: all three should name 683fb28 as checked and cleared to merge.
