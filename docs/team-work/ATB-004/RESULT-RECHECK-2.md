# ATB-004 | Missing job records

Received 2026-12-27, Codex builder: the Claude lead's record-integrity assignment, [second recheck](REVIEW-RECHECK-2.md), [earlier builder result](RESULT-RECHECK.md), and the reviewer's local `probe.py` and `restore.py`.

Started clean on `job-start-and-finish-checks` at `87e603b6ece64aa86c82a49344a526257ee049e4`. The owner assigned Claude to lead and separate Claude reviewers to check. These are uncommitted Builder changes and self-tests. No security review, native model run, network call, commit or push.

## Findings and reproduction

Windows, Python 3.12.8, standard library, local Git and the existing fake model CLI. Python, Git and Windows system folders were on the test PATH. The test process used the worktree for temporary fixtures. The reviewer scripts were read and ported into the suite. They were not executed against a real project.

Ran the first 15 cases before changing the launcher. The 14 negative cases failed and idle archiving worked. Then replayed all 19 final negative cases in `ExpectedRecords` using the two original scripts loaded into the test process from `git show HEAD:scripts/job.py` and `git show HEAD:scripts/check-installed.py`. All 19 failed assertions, with zero test errors. No checkout or reset was used. The table gives line numbers in `scripts/job.py` and `tests/test_job_records.py` unless otherwise noted.

| Finding | Implementation | Test and proof |
|---|---|---|
| N1, D1 | 424–481, 589–630, 778–861, 1228–1289 | 401. The old launcher dispatched T1/new with a stopped job missing. The new one refuses before tool preflight, creates no job and records the missing paths on T2/b. |
| N1, D2 and E2 | 804–861, 1020, 1161, 1235 | 413, 417. Previously a classified task dispatched an ordinary Codex job. Both permanent and temporary removal now refuse it. The restored folder still appears in the returning job's record of changes. |
| N1, D3 and E3 | 636–660, 804–861, 1102, 1377, 1503 | 433, 437, 441. The old launcher printed “Job complete” after a failed review disappeared, including one created after T2/b started. All now refuse finish, write no completion and report the loss even after restoration. |
| N1, timing and warnings | 456–481, 753–776, 1256–1289 | 448, 459. A gate during the application scope scan initially escaped the return check. The final comparison now follows that scan and holds the outside lock through exit publication. A simulated older completion is named as T1/build at return and on the next blocked start. |
| N2, D4 | 415–449, 632–660, 1253–1255 | 469 and 251. The original Check job planted notes and returned clean. New notes now trigger a stop and are preserved under inactive names. Even after an owner decision, a later writer cannot use them to pass a review. |
| N3, D5 | 507–556, 978, 1377, 1503–1568 and `scripts/check-installed.py:171` | 487, 562, 573. The old launcher completed with a temporary review, a temporarily absent blocker or temporarily changed review bytes. The new decision uses the checked listing and bytes. It still sees the blocker, ignores the added review and never writes a completion. |

## What else can disappear from a check

- A renamed parent or changed task spelling can move every record out of a search. Tests at 502 and 506 restore the name after the refused command. The original spelling stays in the outside list.
- A link or Windows junction can replace a real directory. Test 521 used a real Windows junction. The old scope scan stopped with an unrelated path error. The new scan skips the link, names the missing originals and saves the incident.
- Emptying and restoring a file can conceal the edit. Tests 531 and 542 cover an empty file seen by a gate and a rewrite undone before any other command. The launcher compares exact bytes, file identity and timestamps.
- Moving a file or job folder away and back between commands left the file timestamps unchanged on Windows. Tests 552 and 557 failed before the directory timestamp check. Unexplained changes to a reserved job directory now identify the records that might have moved.
- If the outside list itself is lost, the launcher refuses to learn a replacement from a running job. The advice test at `tests/test_refusal_advice.py:597` follows the recovery through the next idle launch.

## Checks

- Overlap and path reservations, a genuine owner decision, killed-launcher recovery and idle archiving are covered at 349, 317, 332 and 590. The archive test also covers the previous shared notes location. The existing busy-lock and failed-launch tests still check exit publication.
- The line-tracing refusal guard is at `tests/test_refusal_advice.py:317`. Its integrity cases at 558–619 exercise a missing record, a lost list, unexpected outside notes and owner recovery. Two earlier cases now follow the hard stop after putting a file back. The earlier Check-job test checks both the immediate refusal and the continuing stop after preserving the unconfirmed folder.
- Repeated E2 and E3 in temporary fake projects with the original folder timestamp also restored after the gate refused. Checked the saved observation and asserted zero differences between the expected and current snapshots. Both returning launchers still reported the missing records.
- Also ran D1 and D2 with T2/b already running when the fake CLI created the T1 stop or classification. Moved T1/build aside, attempted a start and put it back. Both attempts stopped before preflight. Each fixture saw only the original two launches and T2/b recorded the missing T1 exit. The suite covers the same ordering for D3 at 441.
- During development the first full run found a duplicate-spelling fixture that replaced every directory scan with a list. The new integrity scan runs first and needs real directory entries. That run also compared trace lines from different code revisions as work continued. The second run had already loaded the old fixture and missed just the spelling refusal. The mock now applies only to the spelling check at 491–514. The isolated case and final full run passed.
- `python -B scripts/sync-team.py --check` passed for 24 templates. `python -B scripts/check-memory.py` and `git -c core.whitespace=cr-at-eol diff --check` passed. Checked 67 local document links and both help tables. Git warned it could not read an optional user ignore file. A diagnostic with an invalid `NUL` exclude path failed. Normal repository status and diff checks worked.
- Final `python -B -m unittest discover -s tests` exited 0 in 606.061 seconds on unchanged code and tests. Of 227 tests, 226 passed and one skipped, up from 206 passes and one skip. All 20 new tests and the guard covering all 171 refusal sites passed. Native Claude discovery skipped because the real CLI was deliberately absent from PATH.

## Installed projects and remaining limits

Upgrade the launcher and companion JSON reader together while idle. Back up the old records and notes. Notes now live in a project-specific folder. Old notes in the shared folder cannot validate work. The owner should archive old job folders outside the project, carry open findings forward and repeat work needing new evidence. Use one outside location for all launchers. The next run from idle resets the list. See [upgrade steps](../../ADOPTION.md#update-an-installed-project) and [job instructions](../../GUIDE.md#start-and-finish-a-job).

The list records observations, not a continuous filesystem history. Comparisons cannot reconstruct deleted evidence, assign blame among overlapping processes or prove that nothing changed between scans. A change undone without an observable trace can escape detection. Directory timestamps can identify several possible files. A process with the same rights can affect the launcher in the project, outside notes or locks. A killed launcher cannot finish comparing, and its children can outlive it. The macOS and Linux lock deletion risk is untested. Native models, host permissions, other operating systems and live adoption were not tested.

The [knowledge index](../../KNOWLEDGE-INDEX.md) already points to the guide, adoption steps and task records. No policy, role, skill, routing setting or template source changed. The Claude lead must acknowledge receipt and obtain separate review and verification before closing the checklist item.

## Doc/skill fixes found

The guide needed the three limits at lines 356–358, plus the outside list and note recovery instructions. Adoption needed the paired update and legacy archive steps. No skill change was needed.
