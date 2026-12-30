# ATB-008 tests — acceptance tests for `init --preview`

Status: PROPOSED. Starts when the lead session hands it to a worker.

Worker role / tool / model: team-builder acting as test writer, Codex, the model the lead session names. Fresh session.

Goal: write the failing tests for acceptance checks A1 to A5 in `docs/team-work/ATB-008/BRIEF.md`, before any implementation.

Read: `docs/team-work/ATB-008/BRIEF.md`, `tests/test_setup.py`, `scripts/setup.py`, and `init`, `init_warnings` and `update` in `scripts/job.py`.

Allowed writes: `tests/test_setup.py` and `docs/team-work/ATB-008/evidence/before-fix.txt` only. Do not edit `scripts/`.

Commands: `python -B -m unittest discover -s tests -p test_setup.py`.

Do:
1. Add one test per check A1 to A5, using the existing `Project` helpers in `tests/test_setup.py` and a temporary `AGENTIC_TEAM_HOME`.
2. Run them. They must fail because `--preview` does not exist yet. Save the failing output to `evidence/before-fix.txt`.
3. Return as text: the test names and which check each covers. Do not commit.

Stop and report instead of guessing if a check cannot be tested as written.
