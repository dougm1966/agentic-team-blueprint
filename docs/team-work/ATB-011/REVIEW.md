# ATB-011 independent review

2026-12-31. One fresh Claude session that did not build the work reviewed it and changed nothing. The builder and test writer were Codex sessions.

## First look: CHANGES NEEDED, one fault

- Full suite in one process: 290 tests, OK, 1 skipped. Template sync and memory check pass. The skill is 113 lines.
- Main proof by hand, following only the skill: an older Codex-only installation built from the 0.1.0 release, with the Claude files, two skills, two roles and `scripts/job.py` removed. Preview listed 16 creations, 5 updates and 3 hand merges and wrote nothing. Apply did exactly that. Installed check and memory check PASS. Hand-typed hashes or manifest edits: none. An owner-edited copy was left byte-identical and listed for a hand merge. Nothing was written under the user account.
- The four revised tests did not get weaker. The typed yes cannot hang or pass silently: empty input, "no" and "y" all stop with a plain message; only "yes" applies; the preview never prompts.
- Skipping the outside guard file when there are no job records is safe: the project lock is still held for the whole apply and launcher actions take it first.
- Checks A1 to A12 pass.
- Fault: `init` on a project with a manifest recorded every file it created, including living documents a fresh setup leaves unlisted, so a later edit to one failed the installed check with no way to record it but a hand-typed hash.

## Second look, after a one-line fix by the lead: PASS

The lead removed the extra condition as a small change. By hand: a recreated living document is not recorded and can be edited freely; removed role and skill files are recreated and recorded; the main proof repeated cleanly. Two skill sentences and one decisions sentence were reworded as the reviewer asked.

## Full suite after the fix

Two runs by the lead: the first, while the reviewer was also using the computer, had one failure in a launcher records test (`test_checked_blocker_still_counts_between_scans`), which this change does not touch; that test's file passed alone straight after. The second run, with nothing else running: 290 tests, OK, 1 skipped. The cause of the one failure is not known.

## Notes, not fixed

- A closed input stream on apply ends with a Python traceback, not a plain message. Nothing is changed.
- Replacing listed files and creating a missing `scripts/job.py` apply without the typed yes, as before.
- `init` recreates a listed file that is missing on disk and records the shipped hash; the adoption guide says to restore such a file from backup.
- Hand-hash wording remains outside the update path, for example for model choices during first setup.

## Not checked

A second process holding a lock during an update; the launcher-on path; role loading in a fresh app session; any system but Windows.
