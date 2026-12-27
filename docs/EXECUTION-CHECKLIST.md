# Framework execution checklist

- [ ] ATB-004 — Claude lead to acknowledge the [Builder handoff](team-work/HANDOFF.md) and obtain separate fresh Claude review and verification of [the outside launcher and open runs](team-work/ATB-004/RESULT-RECHECK-3.md) against [H1, H2, M1 and L1](team-work/ATB-004/REVIEW-RECHECK-3.md). Record results before closing or seeking the ATB-003 merge decision.
- [ ] ATB-003 — Obtain the owner's merge decision for `job-start-and-finish-checks`. The [security fixes](team-work/ATB-003/RESULT.md) passed their recheck. Follow-ups: count any reviewer reply without a clear verdict as failed; cover more secret variable names; refuse unlisted Codex agents that change access; let a bug fix record its failing test from before the fix.

- [ ] Review specification.
- [ ] Execute Python checks and regression fixtures; obtain independent review of hardening changes.
- [ ] Validate native Claude and Codex role loading and exact model availability.
- [ ] Test isolated read-only and bounded-write delegation, fresh independent review, handoffs and blocked permissions.
- [ ] Test new-project adoption and mandatory existing-project audit/migration against isolated legacy fixtures, including dirty work, conflicts and recovery.
- [ ] Validate memory check and lifecycle in adopted projects and native agent runtimes.

Historical tasks: see the knowledge index and individual task records. Do not append completed tasks here.

Each item requires authorized scope; do not automatically proceed. This is framework work, not the task queue for adopted projects.
