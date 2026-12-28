# ATB-003 | Job checks and updates

Work is on the branch `job-start-and-finish-checks`, based on `7273475`. The owner reported that independent verification passed on 2026-12-26, before the security fixes below.

The first follow-up restricts shared Claude settings, journals updates, records reviewed merges and checks tracked documents for personal paths. Builder checks passed all 107 tests, 24 templates and the memory check. See [evidence](evidence/). No external installation or real model job.

A separate Claude security review then found ten problems. The builder's fixes cover Codex on security work, Codex project settings, unchecked owned files, unfinished reviews, swapped reports, repeated role names, programs inside the project, environment variables, Claude file rules and commit references. The [before](evidence/before-security-fixes.txt) and [after](evidence/builder-checks.txt) checks are saved.

The recheck passed on 2026-12-26. Open items are the owner's merge decision and the four follow-ups in the checklist.

The owner approved the merge on 2026-12-28. The branch is in `main` at `85954bb` and pushed to GitHub. The four follow-ups stay in the checklist.
