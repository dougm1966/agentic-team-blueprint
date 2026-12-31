# ATB-011 tests — updating an older installation

Status: PROPOSED. Starts when the lead session hands it to a worker.

Worker role / tool / model: team-builder acting as test writer, Codex, the model the lead session names. Fresh session.

Goal: write the failing tests for checks A1 to A9 in `docs/team-work/ATB-011/BRIEF.md`, before any implementation.

Read: that brief, `tests/test_setup.py` (the `Upgrade` class builds a project from an earlier release with `git archive`), `tests/test_installed.py`, `scripts/setup.py`, `scripts/check-installed.py`, and `init`, `update` and `apply_update` in `scripts/job.py`.

Allowed writes: `tests/test_setup.py`, `tests/test_installed.py` and `docs/team-work/ATB-011/evidence/before-fix.txt` only. Do not edit `scripts/`.

Commands: `python -B -m unittest discover -s tests -p test_setup.py` and `-p test_installed.py`.

Do:
1. Build fixtures A and B inside the tests as the brief describes. For B, remove the files on the lead's list from both the project and the manifest; if the list has not been supplied, stop and ask for it.
2. Add one test per check. The update tests must not write to `team-manifest.json` themselves at any point; assert that.
3. Run them. Save the failing output to `evidence/before-fix.txt`. Checks that guard behaviour which must not change may already pass; say which.
4. Return as text: the test names and which check each covers. Do not commit.

Stop and report instead of guessing if a check cannot be tested as written, or if an existing test would have to change.
