# ATB-010 tests — acceptance tests for the optional test gate

Status: ON HOLD. Starts when the lead session hands it to a worker.

Worker role / tool / model: team-builder acting as test writer, Codex, the model the lead session names. Fresh session.

Goal: write the failing tests for checks A1 to A5 and B1 to B9 in `docs/team-work/ATB-010/BRIEF.md`, before any implementation.

Read: that brief, `docs/team-work/ATB-010/DESIGN.md`, `tests/test_setup.py`, `scripts/setup.py`, and `init`, `blueprint_files`, `init_warnings` and `apply_update` in `scripts/job.py`.

Allowed writes: `tests/test_setup.py` and `docs/team-work/ATB-010/evidence/before-fix.txt` only. Do not edit `scripts/`.

Commands: `python -B -m unittest discover -s tests -p test_setup.py`.

Do:
1. Add one test per check, reusing the `Project` helpers in `tests/test_setup.py` and a temporary `AGENTIC_TEAM_HOME`. Build each practice project inside the test; use no network.
2. Check the generated workflow by reading it as text and with a small structural check written in the test (the standard library has no YAML reader; add no package).
3. Run them. Tests that need the new option must fail because it does not exist yet. Save the output to `evidence/before-fix.txt`. A1 and B9 guard behaviour that must not change, so they may already pass; say so.
4. Return as text: the test names and which check each covers. Do not commit.

Stop and report instead of guessing if a check cannot be tested as written.
