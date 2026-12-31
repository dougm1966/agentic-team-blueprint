# ATB-011 — Builder result

Received 2026-12-31, Codex builder: `docs/team-work/ATB-011/BRIEF.md` and the test writer’s acceptance tests.

**Implementation complete. Release remains blocked by two conflicting existing tests.**

Branch `main` at `a0ba819c3d39b31b1862e5c4c334ea8b66a056b8`. Windows, PowerShell, Python 3.13.3. Offline with a scratch `AGENTIC_TEAM_HOME`.

## Changes by fault

| Fault | Result |
|---|---|
| 1 | Updates create missing team files, record identical copies and preserve edited copies for hand merging. `init` records newly created files in existing manifests. |
| 2 | Preview discloses lock locations and overrides. Applying avoids outside writes when there are no job records or outside records folder. |
| 3 | Model checks identify unused placeholders by role and app, including both builder rows. |
| 4 | Architect wording clarifies the security app requirement. Regenerated both templates without changing permissions. |
| 5 | Skill and adoption guide require fresh sessions to verify role loading. |
| 6 | Invalid `ACTIVE ROUTE` values fail the installed check. |
| 7 | Skill proposes missing `.gitignore` lines and requires separate approval before adding them. |

## Acceptance results

| Check | Result |
|---|---|
| A1 | PASS — released installation updated successfully. |
| A2 | PASS — all 17 missing files created and recorded automatically. |
| A3 | PASS — owner-edited file preserved byte-for-byte. |
| A4 | PASS — preview wrote nothing. Outside-write disclosure verified. |
| A5 | PASS — existing manifest updated by `init`. |
| A6–A8 | PASS — unused roles, required placeholders and route validation. |
| A9 | PASS — interrupted update recovery and invalid manifest refusals. |
| A10 | PASS — skill reviewed, exactly 113 lines. |
| A11 | PASS — templates synchronized, permissions unchanged. |
| A12 | **FAIL** at the time of this report: two existing tests encoded the old update rule. The test writer then revised them with the lead's approval, and the full suite passed (290 tests, 1 skipped), confirmed by the independent review. |

## Commands and verification

| Command or check | Result |
|---|---|
| Git repository, origin, branch, revision, worktrees and working-tree inspection | PASS |
| `python -I -S -B scripts/sync-team.py --write` | PASS — two architect templates changed |
| `python -I -S -B scripts/sync-team.py --check` | PASS — 30 templates |
| `python -B scripts/check-memory.py --root .` | PASS |
| `python -B -m unittest discover -s tests` | **290 tests, 287 passed, 2 failed, 1 skipped** |
| `git -c core.whitespace=cr-at-eol diff --check` | PASS |
| Scratch checks for matching copies, declined approval, edited copies, optional skills, guard override and approved hand merges | PASS |
| Before-and-after hashes of the three test-writer files | Identical |

The full suite ran **once in one process**, taking 779.627 seconds. Both model programs were removed from `PATH`. Native Claude discovery was skipped.

## Conflicting existing tests

1. `tests/test_jobs.py:1557` — `test_upgrade_guide_orders_review_job_update_and_checks` requires instructions to run `init` and manually add hashes.
2. `tests/test_setup.py:242` — `test_five_role_release_upgrades_and_then_adds_the_auditor` requires an outside `records.guard` file even without job records or outside notes.

Both remain untouched. The lead-approved revised approval test passed.

## Doc/skill fixes found

- `docs/DECISIONS.md` still describes the outside guard as unconditional.
- `docs/ONBOARDING.md` retains older model-check guidance.
- Both are outside the allowed write list.
- Fixture B also lacks root-level `CLAUDE.md`, which the memory check requires. The guide now explains how to restore it through separately approved `init` without entering hashes.

Fourteen authorized files changed, including the permitted refusal-advice test. Final documentation adjustments were followed by successful synchronization and memory checks.

No ATB-010 changes, network access, commits, pushes or launcher installation. Local `main` remains 19 commits ahead of the recorded `origin/main`.

**Next:** The lead reconciles the two conflicting tests, obtains fresh Claude review and repeats the real update after approval. Independent review and real-project verification remain pending.

