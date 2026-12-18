# Team operating guide — single routing authority

ACTIVE LEAD: UNSET
ACTIVE ROUTE: UNSET
SINGLE-APP FALLBACK: ON

- Only owner changes these.
- Choose Claude, Codex or approved adapter as lead.
- Routes: blended (cross-app delegation), single-app (explicitly accepted limitation) or approved custom route.
- UNSET blocks work dispatch.
- Only these lines are the current setting. Handoff notes are history and do not set the lead.
- To switch, the owner says "Switch lead to Claude" or "Switch lead to Codex". The agent changes that line, replaces HANDOFF.md and reports it.

## When one application is not available

- With `SINGLE-APP FALLBACK: ON`, the available application builds and checks. This works in both directions.
- Reviewer and verifier still start fresh sessions. The builder never certifies its own work.
- The lead writes "not cross-model" in the brief and the report, and does not wait.
- If the lead application itself is not available, the owner tells the other application to switch the lead.
- Set `OFF` to hold the work instead. The owner changes this line.

## Model mapping (complete before execution)

| Role | Tool/application | Exact supported model | Reason |
|---|---|---|---|
| Manager | UNSET | UNSET | coordination/synthesis |
| Architect | UNSET | UNSET | difficult decisions |
| Builder | UNSET | UNSET | economical bounded implementation |
| Security & Privacy Reviewer | UNSET | UNSET | independent reviewer |
| Verifier | UNSET | UNSET | independent acceptance |

- One lead; cross-app review follows builder, not lead.
- Reviewer and verifier start fresh and do not edit application code.
- If the other application is unavailable, follow the single-app fallback setting. Never fall back silently.
- Same builder never certifies own work.
- Escalate hard questions to architect.

- Manager follows the bounded startup and retrieval rules in [Memory policy](../MEMORY-POLICY.md); workers read brief and named files plus routing headers.
- Give each assignment exact model, tool, paths, limits, permissions, criteria, stop.
- No extra coordinator or overlapping live writers.
- Manager records evidence attribution.
- Do not claim invoked model identity if unavailable.

- Handoff: stop or finish outstanding workers, record task, branch/revision, dirty paths, ownership, evidence, blockers, next action.
- Owner switches lead; incoming manager verifies baseline and records transfer before writing.
- Outgoing lead may read only unless newly assigned.

- Task records: docs/team-work/<task-id>/BRIEF.md, RESULT.md, REVIEW.md, VERIFICATION.md, evidence/ as needed.
- Maintain one queue.
- Lessons in LESSONS.md; major policy/routing changes need approval.
- No automatic next task.

## Completion gate

- Apply the mandatory [memory lifecycle](../MEMORY-POLICY.md) before reporting completion or handing off.
- Preserve task evidence, remove completed queue entries, replace status and handoff snapshots, consolidate lessons, and run the read-only memory check.
- Do not claim completion if the check fails or cannot run. Report the blocker.

## Synchronization gate

- Follow [Synchronization](../SYNCHRONIZATION.md) for all team configuration changes. Verify canonical and generated copies, then check installed configurations. Report native compatibility separately.

## Existing-project adoption gate

- During initial discovery, the available assistant acts as read-only onboarding coordinator, not an activated Blueprint manager. Do not dispatch an unconfigured team.
- Follow [the mandatory audit](../EXISTING-PROJECT-AUDIT.md) and its report template; require owner-approved migration scope before modifications.
- Retain specialized project capabilities as bounded extensions when justified; keep shared policy and adapters synchronized.

## Installed permissions and configuration gate

Follow [installed checks](../INSTALLED-CHECK.md) before dispatch and when managed files change. Verify actual host restrictions; role prompts alone do not establish permissions. Keep the approved manifest under owner control. Stop if an expected boundary cannot be established.

## Optional third-host pilot (Grok)

The owner may approve Grok as an additional host after the platform-specific
checks in [platform compatibility](../PLATFORM-COMPATIBILITY.md). Until then,
it is not a route or fallback. The original two-host fallback rules remain
unchanged. Use the same canonical roles and task artifacts. If manually
transferring a sanitized brief, record the exact approved scope, host, observed
model when available, result and independent evidence. No external transfer of
secrets or sensitive data, new connected services, API expenditure or automatic
lead change. The owner must explicitly approve a route change.
