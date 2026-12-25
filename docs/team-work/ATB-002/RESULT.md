# ATB-002: small tasks rule and task closing order

Status: owner-approved wording applied on branch small-task-fast-lane, based on d7e5a02. Not committed when this was written.

- AGENTS.md: small tasks rule (fast lane) with one fresh checker; work that always goes to the full team; handover when a small task grows; order for closing every task.
- canonical/roles.json: manager, builder and verifier instructions. Templates regenerated with scripts/sync-team.py.
- Brief template: proof that a bug existed before the fix, and the documents to update.
- Related wording updated in README.md, docs/GUIDE.md, docs/BLUEPRINT.md, docs/GOAL-PROMPT.md, docs/INSTALLED-CHECK.md, docs/DECISIONS.md and docs/PROJECT-STATUS.md.

Checks: sync check, memory check and 27 unit tests passed on Python 3.13. Fresh agents of the same app reviewed the drafts (not cross-model); their findings on contradictions and closing order were fixed. The final review, which covered the full change, found no blockers; only this record was corrected after it.

Not verified: whether Claude Code or Codex follows these rules in real use. The limits for a small task are a judgment.
