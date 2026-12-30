# Loops

A loop is work the team repeats the same way each time: something starts it, one role owns it, a gate decides whether it passed, and a stop condition says when to stop and ask the owner.

This page is an index. It lists the loops the Blueprint already has and points to the file that owns each rule. It adds no rules. If this page and the owning file differ, the owning file is right.

Every loop answers six questions, and the file that owns it states all six:

1. **Trigger:** what starts it.
2. **Owner:** the one role accountable.
3. **Steps:** what happens, in order.
4. **Gate:** what must pass, and who checks it. The checker is not the one who did the work.
5. **Record:** what is written down, and where.
6. **Stop:** when it stops and asks the owner.

The table shows four of the six for quick reference.

| Loop | Trigger | Owner | Gate | Stop condition | Owning file |
|---|---|---|---|---|---|
| Full-team task | An authorized task that is not a small task | Manager | A separate, fresh reviewer or verifier passes the work | A required gate cannot be met, or the same check fails three times for the same cause: stop and ask the owner | AGENTS.md |
| Small task (fast lane) | A task that meets every small-task condition | Active lead | One fresh checker passes it | Any condition is unclear or stops being true: stop and hand the work to the team | AGENTS.md, "Small tasks (fast lane)" |
| Architect advice | A new module or service, a public interface or data model change, outside software, a reversed decision, or two failed reviews | Manager asks, architect advises | The architect is asked before building | None of its own; the task's stop conditions apply | AGENTS.md |
| Bug fix | A reported bug | Builder | The new test failed before the fix and passes after | None of its own; the task's stop conditions apply | canonical/skills/engineering-quality/SKILL.md, docs/team-work/BRIEF-TEMPLATE.md |
| Closing | Work on a task is finished | Lead | Documents updated, fresh check passed, checklist entry recorded and removed | A document or check is missing: the task is not done | AGENTS.md |
| Merge and push report | Closing | Lead | Unmerged and unpushed work is reported; a merge is recommended only at a good stopping point | The owner decides | AGENTS.md |
| Learning | Every task | Lead collects, an approved writer places, someone else checks | Each fix sits in the one file that owns the rule and has been checked | Owner items and rule changes stay open until the owner approves | canonical/skills/living-documentation/SKILL.md, "Learning loop" |
| Handoff | A lead or worker hands work on | Sender and receiver | The receiver confirms in writing what it received | No confirmation: the handoff is not done | docs/team-work/README.md |
| Provider refusal | An app's provider flags a request | Whoever sent it | None | Always: stop, tell the owner, never reword or resend | AGENTS.md |
| Existing-project audit | Adopting into an existing or uncertain project | Lead, read-only | The owner approves the migration report | No approval: change nothing | docs/EXISTING-PROJECT-AUDIT.md |
| Usage audit | The owner asks, or the owner's schedule | Auditor | One evidence report for owner and lead together, on a different provider's app from the lead | Missing authority, unclear evidence boundary or the same provider as the lead without the owner's fallback | [Auditor brief](team-work/AUDITOR-BRIEF.md) |
| Repository care | Closing, when the skill is installed | Lead | A report with recommendations | Deleting, changing visibility or rewriting history needs the owner's yes each time | canonical/skills/repository-care/SKILL.md |

These loops are written rules. The launcher enforces parts of the full-team task loop for jobs it starts; see "Start and finish a job" in docs/GUIDE.md.
