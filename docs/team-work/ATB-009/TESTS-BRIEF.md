# ATB-009 tests — the open-models message on a one-app project

Status: DRAFT, on hold. Starts when the lead session hands it to a worker.

Worker role / tool / model: team-builder acting as test writer, Codex, the model the lead session names. Fresh session.

Goal: write the failing tests for checks A1 to A3 in `docs/team-work/ATB-009/BRIEF.md`, before any implementation.

Read: that brief, `tests/test_installed.py`, `tests/test_setup.py`, and `model_question`, `routing_rows` and `role_info` in `scripts/check-installed.py`.

Allowed writes: `tests/test_installed.py` and `docs/team-work/ATB-009/evidence/before-fix.txt` only. Do not edit `scripts/`.

Commands: `python -B -m unittest discover -s tests -p test_installed.py`.

Do:
1. Add one test per check A1 to A3, reusing the helpers already in the test files.
2. Run them. A1 must fail today. Save the output to `evidence/before-fix.txt`. A2 and A3 guard behaviour that must not change, so they may already pass; say so.
3. Return as text: the test names and which check each covers. Do not commit.

Stop and report instead of guessing if a check cannot be tested as written.
