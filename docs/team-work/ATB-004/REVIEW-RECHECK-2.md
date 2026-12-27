# Second re-check of the fixes (Claude, 2026-12-27, eb4f272..ca9974b)

**Verdict: CHANGES NEEDED.** R1 to R6 are met as written (R4's limit is stated honestly in docs/GUIDE.md). Legitimate use is not broken: two separate jobs at once, a genuine owner decision, killed-launcher recovery; a project with older records stops until the owner archives old job folders (docs/ADOPTION.md says so). Ran: both earlier probe scripts, new probes, tests/test_job_records.py (50 passed). Not checked: real Claude or Codex jobs, real sandbox limits, macOS or Linux.

## High
- **N1** `scripts/job.py:649-680`: `confirm_records` loops only over records that are present, so a record that is missing is never noticed. Gates that then see nothing: `check_stops` 623, `check_ownership` 840, `blockers` 922, `check_reviews` 1192. Reproduced with the fake CLI while an ordinary job on another task was running: (D1) the running job moves a stopped task's job folder away and a new job on that task launches and completes with no owner decision; (D2) it moves a `security: yes` job folder away and `start --security no --tool codex --run` launches on that task; (D3) it moves a failed review record away and `finish` writes `complete.json`; (E2, E3) if the folder is put back before the job ends, the job returns clean and nothing records what happened. Fix: keep a per-project list of expected record paths outside the project, in `run_folder`. When a job launches and nothing else is running, reset the list to the records present (keeps idle owner archiving working). `publish` adds each new record. While any job is active, `confirm_records` refuses if a listed record is missing. Fixed when D1, D2 and D3, including records created after the running job began, are refused with no launch and no `complete.json`; two separate jobs still overlap; idle archiving still works.

## Low
- **N2** `job.py:491-508`, `:665`: a job granted `Check:` commands can write outside notes for a record that a later job then creates (D4). Fix: store notes per project and refuse new ones that appear during a Check job, or state the limit in docs/GUIDE.md.
- **N3** `job.py:1321`, `:1382-1383`: a record present only between the two `confirm_records` calls in `finish` is accepted (D5, forced timing). Fix: make the decision from the same bytes that were checked, or refuse to record a pass while any other job is active; or document the limit.
- Guide gaps: docs/GUIDE.md does not say that comparisons cannot reconstruct deleted evidence, nor that the launcher itself lives in the project (a job able to edit `scripts/job.py` could affect the next command run while it is still running). On macOS and Linux a process with the user's rights may be able to delete the lock file (not tested): state it.

Probe scripts and outputs: the reviewer's scratch folder `bp-recheck2` (probe.py, probe2.out, restore.py).

## Until fixed
Run one job at a time. Do not start or finish anything while another job is running.
