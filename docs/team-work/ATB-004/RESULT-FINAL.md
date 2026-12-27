# ATB-004 final Builder result

Received 2026-12-27, Codex Builder: the Claude lead's final assignment, [review](REVIEW-FINAL.md) and owner decision to merge with documented limits after this round.

Branch `job-start-and-finish-checks` started clean at `2cafaa41666dc2a48ac17b70e1d735e432c3801d`. Claude's review covers through `12de474`. The changes below are uncommitted Builder work. No further review was requested. No security review, model job, network call, real profile installation, commit, push or merge was performed.

## Findings and evidence

Each new test failed before its own fix and passed afterward. See [selected failure output](evidence/before-fix.txt). Run each from the Blueprint root with `python -B -m unittest discover -s tests -k FILTER -v`, substituting the filter in the table.

| Item | Source | Test or document check |
|---|---|---|
| L-1 | `scripts/job.py:965,1040–1054`, `scripts/check-memory.py:40`, `scripts/sync-team.py:121–130`, `docs/GUIDE.md:305` | `test_l1_git`, `tests/test_jobs.py:1072`. The temporary monitor ran before the fix. Now it leaves no marker, the exit lists config, hooks and the local exclude file, and a second start is blocked. The memory check also leaves no marker. |
| L-2 | `scripts/job.py:974,1057–1058`, `docs/GUIDE.md:352–354` | `test_l2_new`, `tests/test_jobs.py:1095`. A new self-ignoring file, a changed one in an ignored folder and one inside a dependency now appear in the stop. Other ignored output stays omitted. |
| L-3 | `scripts/job.py:786–789,821–828,872–882`, `docs/GUIDE.md:366` | `test_l3_confirm`, `tests/test_job_records.py:447`. The command repeats the affected list. A missing failed review and a changed blocker with a matching note both prevent confirmation. Restoring the original permits confirmation and the blocker still counts. |
| L-4 | `scripts/sync-team.py:121–130`, `docs/GUIDE.md:304` | `test_l4_install`, `tests/test_launcher.py:62`. Dirty Git source stops before creating a destination. The test simulates clean Git output in the temporary interpreter only. There is no installer override. See the real Git check below. |
| L-5 | `docs/GUIDE.md:302`, `docs/ADOPTION.md:4,47`, `docs/team-work/BRIEF-TEMPLATE.md:21` | Document check. Windows instructions require PowerShell and explain the Command Prompt risk. No Command Prompt experiment. |
| L-6 | `docs/GUIDE.md:373–391`, `docs/ADOPTION.md:43–45` | Document check of the owner-approved new-path procedure. `tests/test_job_records.py:336,686,727,741` cover interruption, missing evidence, exact confirmation and idle archiving. No real recovery or history reset. |
| L-7 | `docs/GUIDE.md:309,342`, `docs/team-work/BRIEF-TEMPLATE.md:21` | Document check of the explicit account-rights limit. `tests/test_jobs.py:747` and `tests/test_job_records.py:273` cover Claude arguments and running granted checks alone with fake tools. Host enforcement remains unverified. |

The L-3 recovery fixtures at `tests/test_job_records.py:109` and `tests/test_refusal_advice.py:588` now restore the original before confirmation. They still check that tampered evidence earns no credit and fresh work can proceed. The check distinguishes expected originals from unexpected additions that must be preserved separately.

## Local verification

Windows, Python 3.12.8, Git 2.50.1.windows.1. Tests ran from `<repo>` with Python, Git and Windows system folders on PATH. Fake model calls, temporary project and ledger folders, and `ATB_TEST_USER_TEMP` set to the system temporary folder kept the real installation out of tests.

- `python -B -m unittest discover -s tests` exited 0 in 680.598 seconds. **247 passed, 1 skipped, 0 failed** out of 248. The baseline was 243 passed and 1 skipped. Native Claude discovery skipped because the real CLI was off PATH. The refusal guard covered all 178 sites in the two checked sources.
- The six focused tests of upgrade order, missing-skill recovery, handoff text, help tables and template parity passed after the documentation edits. The full suite had already loaded the earlier version of the order test.
- A final focused run against the updated documents and templates repeated all four regressions, the temporary installation and upgrade, upgrade order, missing-skill repair, help tables and native discovery. Eight passed and the same native check skipped.
- A separate local fixture used the existing HEAD objects in a disposable Git directory. The edited installer ran against clean release bytes, printed the full ID above and copied an identical launcher. An untracked file, an edited launcher and a staged edit each stopped installation before creating the destination. The temporary directory was gone after the check.
- `python -I -S -B scripts/sync-team.py --write` updated the manager and team-governance templates for both tools from `canonical/roles.json:13` and `canonical/skills/team-governance/SKILL.md:13–14`. `python -I -S -B scripts/sync-team.py --check` passed for 24 templates. See also `templates/README.md:5` and `docs/team-work/REPORT-TEMPLATE.md:13`.
- `python -I -S -B scripts/check-memory.py` and `git -c core.fsmonitor=false -c core.whitespace=cr-at-eol diff --check` exited 0. Local checks covered document links, the requested guide wording, both generated adapters and Python 3.11 syntax. Python 3.11 itself was not run. Git intermittently warned that an optional user ignore file was unreadable. The Git commands succeeded.

## Installed-project upgrade

Use PowerShell on Windows. See [the numbered procedure and exact commands](../../ADOPTION.md#update-an-installed-project). `tests/test_jobs.py:1363,1378` check order and the missing-skill repair. `tests/test_launcher.py:194` exercises the installed commands in a disposable project.

1. Finish each review before its job using a trusted outside launcher. Stop shared launchers and leftover processes. Resolve open runs and hard stops with the owner. Back up the project, manifest, launcher and notes together. With approval move legacy `docs/team-work/*/jobs` folders lacking launcher notes outside the project. Carry forward unresolved findings.
2. From the approved clean Blueprint run `scripts/sync-team.py --check` then `--install-launcher` with `python -I -S -B`. Match the printed commit. From the project root use the outside launcher for `update --root . --preview`. If `living-documentation` is missing, with approval run the printed `init`, check both copies, put their approved SHA-256 hashes under `files` in `team-manifest.json` and preview again.
3. Review replacements and manual merges with the owner. Preserve customizations. Retire old project launcher and checker entry points using the reviewed refusal notice. Update saved commands, project instructions and automation.
4. Apply `update --root .` with the outside launcher. Preview and record approved hand merges with `--record-merge`. Run outside `check-installed --root . --manifest team-manifest.json` and `check-memory`. Review the results and obtain owner approval before committing the updated files and manifest together or resuming jobs.

## Limits and transfer

Host permissions must prevent writes to Git metadata, the outside launcher and its notes. Only the three named Git locations under the root are compared. Other Git settings, separate Git directories, ignored content, changes undone between checks and programs with the user's rights remain limits. A clean checkout cannot prove approval or prevent concurrent edits. Lost evidence cannot be recreated. Keep the old history blocked and use the [fresh-start procedure](../../GUIDE.md#owner-approved-fresh-start) only with owner approval.

No live upgrade, native model or sandbox check, macOS or Linux run. The [knowledge index](../../KNOWLEDGE-INDEX.md) already points to the same canonical locations. The [status](../../PROJECT-STATUS.md), [handoff](../HANDOFF.md) and [checklist](../../EXECUTION-CHECKLIST.md) carry the next action. Claude lead receipt is pending.
