# Framework execution checklist

- [ ] Owner decision: publish local `main` as the next version. Hold until ATB-011 passes: the first update of a real project found faults in the update path.
- [ ] [ATB-011](team-work/ATB-011/BRIEF.md) — Update an older installation with no hand-typed hashes, and six smaller faults from the first real update. Brief written; not started.
- [ ] [ATB-010](team-work/ATB-010/BRIEF.md) — An optional automatic test gate for projects that use the Blueprint. Authorized; design first.
- [ ] [ATB-007](team-work/ATB-007/RESULT.md) — Pass the independent recheck, then the owner decides on the push.
- [ ] ATB-003 follow-ups — Count unclear reviewer verdicts as failures, cover more secret variable names, refuse unlisted Codex agents that change access and allow a bug fix to record its earlier failing test. See the [earlier fixes](team-work/ATB-003/RESULT.md).
- [ ] ATB-004 [N-1](team-work/ATB-004/REVIEW-FOLLOWUPS-2.md) (low, next change) — Extend the `.venv` exception in `scripts/job.py` to `venv`. A job creating `venv/.gitignore` outside its owned paths should return `outside: []`, while `vendor/package/.gitignore` must still stop the job.

- [ ] Review specification.
- [ ] Execute Python checks and regression fixtures; obtain independent review of hardening changes.
- [ ] Validate native Claude and Codex role loading and exact model availability.
- [ ] Test isolated read-only and bounded-write delegation, fresh independent review, handoffs and blocked permissions.
- [ ] Test new-project adoption and mandatory existing-project audit/migration against isolated legacy fixtures, including dirty work, conflicts and recovery.
- [ ] Validate memory check and lifecycle in adopted projects and native agent runtimes.

Historical tasks: see the knowledge index and individual task records. Do not append completed tasks here.

Each item requires authorized scope; do not automatically proceed. This is framework work, not the task queue for adopted projects.
