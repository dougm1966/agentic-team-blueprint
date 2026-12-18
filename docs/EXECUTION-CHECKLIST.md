# Framework execution checklist

- [ ] Review specification.
- [ ] Execute Python checks and regression fixtures; obtain independent review of hardening changes.
- [ ] Validate native Claude and Codex role loading and exact model availability; Grok is mobile-only in the pilot and requires separate approval and validation before local integration.
- [ ] Use the portable synthetic pilot plus actual native permission evidence to test read-only and bounded-write delegation, fresh independent review, handoffs and blocked permissions.
- [ ] Test new-project adoption and mandatory existing-project audit/migration against isolated legacy fixtures, including dirty work, conflicts and recovery.
- [ ] Decide whether to implement optional installer/validation automation.
- [ ] Validate memory check and lifecycle in adopted projects and native agent runtimes.

Historical tasks: see the knowledge index and individual task records. Do not append completed tasks here.

Each item requires authorized scope; do not automatically proceed. This is framework work, not the task queue for adopted projects.
