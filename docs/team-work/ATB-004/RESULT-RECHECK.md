# ATB-004 | Concurrent job records

Received 2026-12-27, Codex builder: the Claude lead's R1–R6 assignment, [recheck](REVIEW-RECHECK.md), [earlier result](RESULT-FULL.md) and two local probe files.

Branch `job-start-and-finish-checks` started clean at `1d25d6d4a97a83811e5aa6fb82b1cf6e1e960cf3`. Changes are uncommitted. The owner assigned Claude to lead and separate Claude reviewers to check. This is builder evidence only. No review was performed here.

## Findings and proof

Implementation references are in `scripts/job.py`. Test references are in `tests/test_job_records.py`, class `ConcurrentRecords`.

| Finding | Implementation | Tests and observed result |
|---|---|---|
| R1 | 360–412, 623–678, 982, 1044–1103, 1321, 1378–1384 | S1a/S1b at 210/213 stopped both normal and killed exits while the other launcher held its lock. S2/S2a at 233/236 and S7 at 281 stopped before tool preflight. No new job or completion was created. The two-thread check at 347 allowed separate tasks and refused both overlapping paths. |
| R2 | 518–523, 649–678 | S5 at 239 refused a fabricated review after a killed exit. At 330 an interrupted exit write released the lock. After the owner saved the exact killed record, finish recorded a failed review and passed the blocker forward. |
| R3 | 409–411, 491–504, 651–655, 1039, 1066–1069 | S3 at 251 counted every changed record despite matching notes. At 267 start and finish waited until the job with granted commands returned. The advice cases also tested the reverse launch order. |
| R4 | 563–678, 1054, 1321, 1378–1384, 1656–1658 | At 308 an unnoted review stopped idle start and finish. At 315 a hand-saved decision alone failed. The owner could confirm only while idle, and an edit invalidated the old hash. At 363 the stop named T1/build after a change to its review. Warnings include potentially affected completions across the affected task so the owner can check them. |
| R5 | 760–764, 989–1001 | S8 at 295 refused the manifest, team guide, scripts folder, launcher, AGENTS.md and a case variant. Owning src worked. |
| R6 | 385–395, 414–420 | S4 at 302 refused the project root and a child as the notes folder. No child folder or job was created. |

The [guide](../../GUIDE.md#start-and-finish-a-job) and [upgrade notes](../../ADOPTION.md#update-an-installed-project) include the recovery steps. The two help tables match the cases in `tests/test_refusal_advice.py`. Its line-tracing guard starts at 316. See the decision, stop, integrity and ownership cases at 358, 510, 552 and 789. The cases exercise the printed commands, invalid confirmation, lock contention, recovery, nonzero exits and warnings about completed jobs.

## Builder checks

Windows, Python 3.12.8, standard library, local Git and the existing fake CLI. The test process used a PATH containing Python, Git and Windows system paths, with neither model CLI discoverable. Its temporary folders were under the worktree.

- Replayed all 13 negative tests against `git show HEAD:scripts/job.py` loaded in memory. All failed as expected, with 19 failed assertions counting subtests. The old launcher printed “Job complete” for S1a, S1b and S5, dispatched jobs for S2, S2a and S7 and accepted the S3 notes and S8 previews. S4 failed to refuse the ledger setting at entry.
- The two positive behaviors existed before this change. In separate in-memory copies, removing the killed-record exception failed the recovery test and treating ordinary jobs as exclusive failed the overlap test. No source checkout or reset was used.
- A separate Windows process ran the fake verifier and waited while another task returned. It then exited abruptly with `os._exit(23)` before writing an exit. The parent observed the lock release, followed the killed-record instructions and verified that the next job received the blocker.
- Existing legacy and malformed-record fixtures now use launcher-noted bytes so they still exercise the original validation. Hand edits have their own earlier refusal checks. The protected-settings test now owns the individual paths because the entire .codex folder includes team files.
- The first full run found one advice fixture that moved a file outside the test job's ownership. Moving the fixture evidence to its declared path fixed the scope failure. The corrected advice cases passed individually.
- Final `python -B -m unittest discover -s tests` exited 0 in 587.134 seconds. Of 207 tests (192 before), 206 passed, including all 15 new tests and the refusal-advice guard. The existing native Claude discovery test skipped because the model CLIs were deliberately absent from PATH. No failures or errors.
- `python -B scripts/sync-team.py --check` passed for 24 templates. `python -B scripts/check-memory.py` initially flagged the personal home path on line 3 of the existing recheck report. Replacing that prefix with `<user-home>` left the findings and probe names unchanged. The memory check then passed.
- Local document links resolved. `git -c core.whitespace=cr-at-eol diff --check` passed with the guide's existing Windows line endings preserved.

## Installed projects and limits

Use the same notes folder outside the project for every launcher. Back it up with the records. Unnoted legacy records can block even idle work. Restore trusted originals or preserve old evidence separately under owner direction and carry unresolved findings forward. Never manufacture matching notes. A new job preview on the stopped task prints the separate `confirm-owner` command after the owner saves a decision. Jobs with granted shell checks run alone. Use narrower application paths for ownership.

The lock covers the launcher lifetime. It cannot stop a leftover process or distinguish the owner from another process with the same rights. A process with access to both files and notes can change both. The comparisons cannot reconstruct deleted evidence or prove what happened between snapshots. A hand-saved killed exit without a launcher note requires idle checks, so other launches can have to wait even after the interrupted job has been handled. Real model CLIs, sandbox behavior, other operating systems and adoption into a live project were not tested.

The knowledge index still points to the same guide and task directories. No role, skill or template source changed. The Claude lead should acknowledge the handoff and record separate review and verification before closing ATB-004.

Doc/skill fixes found: the guide and upgrade notes needed the new idle confirmation, record recovery, ownership, concurrency and leftover-process guidance. No skill change was needed.
