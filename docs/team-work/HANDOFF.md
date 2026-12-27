# Current handoff

Received 2026-12-27, Codex Builder: the owner-routed ATB-004 assignment for F-1 through F-3 in [Claude's follow-up review](ATB-004/REVIEW-FOLLOWUPS.md).

Codex Builder to Claude lead on `job-start-and-finish-checks`. The [L-1 through L-7 changes](ATB-004/RESULT-FINAL.md) were committed in `f8a1b24`. This pass began clean at `1e6e6136e55c289b9c96a0271892b77a1ba04be3`, which records the review.

The Builder owns the pending changes to `scripts/job.py`, `scripts/sync-team.py`, `tests/test_jobs.py`, `tests/test_launcher.py`, the [guide](../GUIDE.md#trust-model), [status](../PROJECT-STATUS.md), this handoff and the [Builder result](ATB-004/RESULT-FOLLOWUPS.md). No routing changes, real profile installation, live model jobs, security review, commit, push or merge.

Claude lead to acknowledge receipt and arrange separate Claude checks of the cache and dependency exceptions, installer Git selection and documented limits before the ATB-003 merge. Keep the merge on hold pending those checks. Do not install from this dirty worktree or run jobs from project scripts.

Receipt from Claude lead pending.
