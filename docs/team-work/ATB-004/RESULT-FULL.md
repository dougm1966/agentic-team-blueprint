# ATB-004 | Fixes for the whole-branch security review

Builder result for [the review](REVIEW-FULL.md), on branch `job-start-and-finish-checks` from revision `4f7abc2`. Nothing is committed. A same-builder check is not independent verification: a fresh Claude security reviewer and verifier still have to check this work (not cross-model).

## Findings

| ID | Fix | Where | Tests in `tests/test_job_records.py` |
|---|---|---|---|
| H1 | Every file in every job folder is hashed before launch and compared on return, before the job's own records are trusted. Only writes noted by a launcher outside the project are accepted. Ignored approvals are always compared. | `scripts/job.py` `publish`, `record_changes`, `confirm_records`, `team_files` | `LauncherRecords` |
| H2 | A second spelling of a task or job ID is refused in `folder`, before anything is written. IDs were already limited to English letters, digits, `-` and `_`. | `scripts/job.py` `check_spelling` | `IdentifierCase` |
| M1 | A hard stop holds until the owner saves `owner.json`, which names the hash of the record it answers. | `scripts/job.py` `check_stops`, `decided`, `stop_advice`, `damaged` | `HardStop` |
| M2 | A path that resolves to a different name is refused. | `scripts/check-installed.py` `local` | `ShortNames` |
| M3 | A passing replacement may only add omitted skill names. | `scripts/job.py` `read_report`, `adds_only_skills` | `Corrections` |
| M4 | The guard sees every raise, exit call, error print and non-zero return, and never accepts one sharing a line. Exit, stale, ownership and extra-agent rows compare exact text. | `tests/test_refusal_advice.py` `refuses`, `source_sites` | `test_guard_sees_every_way_to_refuse` |
| L1 | Both JSON readers reject repeated keys. A conflicting reply counts as failed. | `check-installed.py` `unique_keys`, `job.py` `output_failed` | `RepeatedKeys` |
| L2 | The reviewer rule now applies to builders too. | `scripts/job.py` `read_report` | `Corrections` |
| L3 | Records are written to a temporary file, then renamed without overwriting. | `scripts/job.py` `publish` | `AtomicSave` |
| L4 | `update` takes the job lock and refuses while a job has no exit record. | `scripts/job.py` `update`, `refuse_running` | `UpdateWaits` |

## Additions approved by the owner (2026-12-27, relayed by the lead)

1. **No write access, no edits.** The `living-documentation` skill (canonical source and both tool copies) says such roles report which documents need updating and what each should say.
2. **Written receipt.** `AGENTS.md`, the team guide, `docs/GUIDE.md` and the handoff that `init` creates say a handoff is not done until the receiver adds a dated line: `Received YYYY-MM-DD, <role>: <what was received>`. The launcher does not enforce it. It cannot tell which free-text note is a handoff, who received it or whether the line is true, so any dated line would pass.
3. **Model question at onboarding.** Added to onboarding, the audit steps and the audit skill. The installed check and `init` print it while a role has no model. `UNSET` still blocks dispatch. The exact wording:

> OPEN: model not chosen yet: ask the owner. Ask: "Which app (Codex or Claude) and exact model should each of these roles use: <roles>?" Suggested answer for Codex, its own configured default: <model>. For Claude, ask plainly. Its settings file can hold secrets and is not opened. Record each answer in the model table in docs/team-work/README.md and the model line of each role file, then approve the new hashes in team-manifest.json. Jobs stay blocked until then.

Without a readable Codex default, the second sentence is "Codex's default model could not be read, so ask for it plainly."

This repository has no `team-manifest.json` of its own. `init` and `update` compute installed hashes.

## Proof

- Full suite: 192 tests passed (156 before). `sync-team.py --check` passed for 24 templates. `check-memory.py` passed.
- Each fix was undone in a scratch copy and its test failed: record comparison, ignored approvals, running-job check, folder case and links, tampered pending review, H2, M1, M2, M3, L2, both L1 readers, L3 and L4.
- M4: eight scratch changes to the scripts each failed the advice test. They were a one-line raise, `sys.exit`, an error print with `return 1`, and reworded exit, stale, ownership, extra-agent and hard-stop advice.
- The first L2 test passed without its fix. It was tightened and then failed as it should.
- Existing tests changed because the old behaviour is now refused: two that rewrote evidence through `--report`, one that expects the new lock file, and the advice rows for new wording.
- No real Claude or Codex job ran. No network use.

## What an installed project will notice

- Old returned jobs with changes outside their paths, or no scope result, now block new jobs on their task until the owner saves `owner.json`.
- A second spelling of an ID and Windows short names in `--own` are refused.
- `--report` can only add skill names to a passing report.
- Records and manifests with repeated JSON keys are refused.
- The launcher writes notes to `.agentic-team/records` in the user folder. The folder is never trimmed.
- Editing project files by hand while a job runs already failed that job. It now also holds the task for an owner decision.
- While one job runs, finishing needs records noted by a launcher. Older records, and any saved by hand, wait until it returns.
- A job that changes records while others are running can get those other jobs stopped too.
- `update` can create `docs/team-work/.jobs.lock`.
- `AGENTS.md` and the team guide need the new receipt lines merged by hand.

## Limits and uncertainties

- A process left running after a job returns can still edit records. So can a job allowed to run `Check:` commands, which can write to the notes folder. Records of a killed launcher are not compared.
- New files hidden by Git ignore rules outside owned paths are still not seen. An owner can still let a job own the manifest or team guide with `--own`.
- A record changed by another job stays unusable until restored. Deleted findings are not rebuilt. The owner decision covers this by hand.
- A damaged `job.json` still blocks every task, with no `owner.json` way past. The old advice to use a new task ID was false and was removed.
- "Hard stop" messages from setup, update and tool preflight refuse while their cause remains. They are not saved as a stop.
- The Codex default is read from the user's own settings, which the audit steps otherwise treat as needing permission. Only the model line is used.
- macOS, Linux and truly simultaneous launches were not exercised. The real Windows short-name test ran here and skips where short names are off.
- The tests for the three additions were not run with the addition removed.
- `scripts/job.py` is now about 1,570 lines. Splitting it was outside this task.

Doc/skill fixes found: None beyond the changes above.
