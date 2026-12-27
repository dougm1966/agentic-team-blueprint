# Re-check of the fixes (Claude, 2026-12-27, 4f7abc2..eb4f272)

**Verdict: CHANGES NEEDED.** H1, H2 and M1 hold when jobs run one after another. All three still fail while ANOTHER job is running, from one root cause: the launcher trusts files a running job can write. M2, M3, M4, L1 to L4 are fixed. The three owner-approved additions weaken no gate. Ran: suite 192 passed; sync and memory checks; the earlier attack scripts; ten new probe groups (scripts: C:\Users\dougm\AppData\Local\Temp\claude\s\810020818481\scratchpad\bp-recheck\recheck.py and more2.py). Not checked: real Claude or Codex jobs, real sandbox limits, macOS or Linux, truly simultaneous processes.

## High
- **R1** `scripts/job.py:572-588` (`confirm_records`), `:907-908` (`prepare`), `:535-546` (`decided`), `:755`. Cause 1: `confirm_records` treats a job as returned as soon as an `exit.json` exists, and the running job can write its own. Cause 2: `start` never calls `confirm_records`. Reproduced with the fake CLI: (S1a, S1b) a running job writes a review record for another job plus its own `exit.json`, and `finish` on that other job prints "Job complete" and writes `complete.json`; (S2, S2a) a running job writes `owner.json` for a stopped task and a new job on that task launches and completes; (S7) a running job changes `security` to `no` in another task's `job.json` and `exit.json`, and `start --security no --tool codex --run` launches on a security task. Fix: (1) decide "still running" from something a job cannot write: the launcher holds an operating-system lock for the whole run on a per-job file in the notes folder, reusing the code in `lock()`; (2) call `confirm_records` in `prepare()` before `check_stops` and `check_ownership`, as well as in `finish`; (3) honour a hand-saved `owner.json` only when no job is running. Do not simply treat an un-noted `exit.json` as still running (the owner's hand-saved "killed" record would block forever). Fixed when tests for S1a, S1b, S2, S2a and S7 are refused with no launch and no `complete.json`, and a genuine owner decision and killed-launcher record still work once nothing is running.

## Medium
- **R2** `job.py:470-474`, `:572-577`: records written by a job whose launcher was killed are trusted once the owner saves the printed killed record (S5). Fix: while a task holds a killed record, `finish` accepts only launcher-noted records in that task, except the owner's own `owner.json` and killed `exit.json`.
- **R3** `job.py:382-388`, `:470-472`: a Claude job granted `Check:` commands runs code with the user's own rights and can write launcher notes (S3). Fix: in `record_changes`, accept no notes for a job that was granted `Check:` commands, and make `start` and `finish` wait while such a job runs.
- **R4** a process left running after a job returns can edit records (read, not run). Fix: when no job is running, `start` and `finish` accept only noted records; owner decisions need a separate confirmation step. Ending the whole process tree on return (a Windows job object) is the full fix for Check jobs; otherwise document the limit.
- **R5** `job.py:892-901`: `--own` accepts `team-manifest.json`, `docs/team-work/README.md`, `scripts`, `scripts/job.py`, `AGENTS.md` (S8). Fix: refuse any `--own` that overlaps `team_files(root)`; `src` still works.

## Low
- **R6** `AGENTIC_TEAM_LEDGER` may point inside the project (`job.py:386`). Refuse a notes folder inside the project root.

## Until fixed
Run one job at a time, and do not start or finish anything while a job is running.
