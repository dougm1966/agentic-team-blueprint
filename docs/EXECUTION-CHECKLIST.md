# Framework execution checklist

- [ ] ATB-003 — Claude lead to acknowledge the [handoff](team-work/HANDOFF.md) and coordinate the owner-decided merge of `job-start-and-finish-checks` with [documented limits](team-work/ATB-004/REVIEW-FINAL.md). No further review round. Separate follow-ups from the [earlier fixes](team-work/ATB-003/RESULT.md) remain outside this merge task. Count unclear reviewer verdicts as failures, cover more secret variable names, refuse unlisted Codex agents that change access and allow a bug fix to record its earlier failing test.

- [ ] Review specification.
- [ ] Execute Python checks and regression fixtures; obtain independent review of hardening changes.
- [ ] Validate native Claude and Codex role loading and exact model availability.
- [ ] Test isolated read-only and bounded-write delegation, fresh independent review, handoffs and blocked permissions.
- [ ] Test new-project adoption and mandatory existing-project audit/migration against isolated legacy fixtures, including dirty work, conflicts and recovery.
- [ ] Validate memory check and lifecycle in adopted projects and native agent runtimes.

Historical tasks: see the knowledge index and individual task records. Do not append completed tasks here.

Each item requires authorized scope; do not automatically proceed. This is framework work, not the task queue for adopted projects.
