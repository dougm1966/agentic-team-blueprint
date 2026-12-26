# Framework execution checklist

- [ ] ATB-003 — Obtain the Claude security recheck, a fresh verification and the owner's merge decision. The [security fixes](team-work/ATB-003/RESULT.md) on `job-start-and-finish-checks` are uncommitted.

- [ ] Review specification.
- [ ] Execute Python checks and regression fixtures; obtain independent review of hardening changes.
- [ ] Validate native Claude and Codex role loading and exact model availability.
- [ ] Test isolated read-only and bounded-write delegation, fresh independent review, handoffs and blocked permissions.
- [ ] Test new-project adoption and mandatory existing-project audit/migration against isolated legacy fixtures, including dirty work, conflicts and recovery.
- [ ] Validate memory check and lifecycle in adopted projects and native agent runtimes.

Historical tasks: see the knowledge index and individual task records. Do not append completed tasks here.

Each item requires authorized scope; do not automatically proceed. This is framework work, not the task queue for adopted projects.
