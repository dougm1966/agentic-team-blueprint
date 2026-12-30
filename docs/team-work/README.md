# Team operating guide — single routing authority

ACTIVE LEAD: UNSET
ACTIVE ROUTE: UNSET
SINGLE-APP FALLBACK: OFF
SECURITY APP: Claude
LAUNCHER: OFF

- Only owner changes these.
- Choose Claude, Codex or approved adapter as lead.
- Routes are blended or single-app. Blended is the standard: the verifier runs on the other provider's app from the builder, and the Auditor on the other provider's app from the lead. Single-app needs `SINGLE-APP FALLBACK: ON`. The security app rule applies to both.
- SECURITY APP is the one app that does all security work and every security review. It ships as Claude because Codex has flagged security reviews. The owner may name another supported app (Claude or Codex).
- LAUNCHER is OFF unless the owner turns it ON. OFF: the lead hands each helper a written brief directly, starts it in a fresh session and checks the result and the changed files against the brief. ON: every delegated job goes through the installed launcher, which limits access and checks the result. Launcher steps in any team document apply only when ON.
- Never guess an UNSET setting. Ask the owner for the lead once and record it. With the launcher OFF, model rows may stay UNSET: the lead uses the models its app offers, runs the verifier on the other provider's app from the builder (same provider only under the fallback or security app rule below), and names the app and model each helper used in the result. With the launcher ON, UNSET rows stop its jobs.
- Use the Builder row for ordinary builds. With --security yes, use the Security builder row and team-builder role, then a fresh, separate reviewer and verifier. All three use the security app named in the team guide, as do all security reviews. Label same-tool reviews "not cross-model" in the brief and report.
- If a provider flags a request, stop, tell the owner, and never reword or resend it.
- Only these lines are the current setting. Handoff notes are history and do not set the lead.
- To switch, the owner says "Switch lead to Claude" or "Switch lead to Codex". The agent changes that line, replaces HANDOFF.md and reports it.

## When one application is not available

- The fallback ships `OFF`: work that another provider cannot check waits. Only the owner sets `ON`.
- With `SINGLE-APP FALLBACK: ON`, the available application builds and checks within the security app rule. If the security app is unavailable, hold security work.
- Reviewer and verifier still start fresh sessions. The builder never certifies its own work.
- The lead writes "not cross-model" in the brief and the report, meaning not independently checked by another provider, and does not wait.
- If the lead application itself is not available, the owner tells the other application to switch the lead.
- Set `OFF` to hold the work instead. The owner changes this line.

## Model mapping (complete before execution)

| Role | Tool/application | Exact supported model | Reason |
|---|---|---|---|
| Manager | UNSET | UNSET | coordination/synthesis |
| Architect | UNSET | UNSET | difficult decisions |
| Builder | UNSET | UNSET | economical bounded implementation |
| Security builder | Claude | UNSET | security work with the existing team-builder role |
| Security & Privacy Reviewer | UNSET | UNSET | independent reviewer |
| Verifier | UNSET | UNSET | independent acceptance on the other provider's app from Builder |
| Auditor | UNSET | UNSET | evidence check on the other provider's app from Manager |

- Set Security builder to the security app and the exact model in that app's team-builder file (.claude/agents/team-builder.md for Claude). Set both review rows to approved models on the security app for security work. These rules apply whichever app leads. The launcher refuses every other app for every role with --security yes. An architect job then needs the security app in the Architect row, and a manager job needs the security app as lead.
- Choose the other app for blended verification of ordinary work. Use Claude for an ordinary build only when Builder names Claude.
- Reviewer and verifier start fresh and do not edit application code. The verifier uses the other provider's app from the builder; under the single-app fallback or the security app rule it uses a fresh session on a different model.
- The Auditor runs when the owner asks or on the owner's schedule, loads blueprint-audit, and gives one report to owner and lead together. It never edits or approves a build.
- If the other application is unavailable, follow the single-app fallback setting. Never fall back silently.
- Same builder never certifies own work.
- Escalate hard questions to architect.

- Manager follows the bounded startup and retrieval rules in [Memory policy](../MEMORY-POLICY.md); workers read brief and named files plus routing headers.
- Give each assignment exact model, tool, paths, limits, permissions, criteria, stop.
- No extra coordinator or overlapping live writers.
- Manager records evidence attribution.
- Do not claim invoked model identity if unavailable.

- Handoff: stop or finish outstanding workers, record task, branch/revision, dirty paths, ownership, evidence, blockers, next action.
- A handoff is not done until the receiver confirms it in writing: a dated line by the receiving role in the handoff record naming what it received. A receiver without write access states that line in its result, and the job that receives the result records it. Write it as `Received YYYY-MM-DD, <role>: <what was received>`.
- Owner switches lead; incoming manager verifies baseline and records transfer before writing.
- Outgoing lead may read only unless newly assigned.

- Task records: docs/team-work/<task-id>/BRIEF.md, RESULT.md, REVIEW.md, VERIFICATION.md, evidence/ as needed.
- For delegated work with the launcher ON, open `docs/GUIDE.md` from the separate Blueprint folder and find “Start and finish a job”. With it OFF, use the brief template in the Blueprint folder (`docs/team-work/BRIEF-TEMPLATE.md`), follow “A job by hand” in its `docs/GUIDE.md` and keep the brief, result, review and verification in the task folder. Check usage manually before each helper. At 75% of a tool's window, stop starting helpers on that tool.
- Record the task's security classification before dispatch. Use one classification across jobs. Label single-app work and same-tool security reviews "not cross-model".
- Fast lane stays manual. Only the active lead can skip the separate builder brief, security review and separate reports for eligible small tasks. Never use it for security work. Keep the fresh verifier, evidence, documentation and closing checks in AGENTS.md. No launcher flag skips review.
- Maintain one queue.
- Lessons in LESSONS.md; major policy/routing changes need approval.
- No automatic next task.

## Completion gate

- [ ] Review new, staged and changed documents and evidence for personal names, paths and machine details. Keep logs short, use `<repo>` for the repository folder and run the memory check before closing: `python -I -S -B "<Blueprint folder>/scripts/setup.py" check-memory` from the project root. If the Blueprint folder is not available, compare the files with `memory-limits.json` by hand and say so in the result.

- [ ] For a website release, inspect the upload list and public files. Exclude .claude, .codex, .agents, docs, scripts/job.py, team-manifest.json, memory-limits.json and all other team files. Stop if any could be uploaded or served.

- Apply the mandatory [memory lifecycle](../MEMORY-POLICY.md) before reporting completion or handing off.
- Preserve task evidence, remove completed queue entries, replace status and handoff snapshots, consolidate lessons, and run the read-only memory check.
- Do not claim completion if the check fails or cannot run. Report the blocker.

## Synchronization gate

- For all team configuration changes, open `docs/SYNCHRONIZATION.md` from the separate Blueprint folder. Verify canonical and generated copies, then check installed configurations. Report native compatibility separately.

## Existing-project adoption gate

- During initial discovery, the available assistant acts as read-only onboarding coordinator, not an activated Blueprint manager. Do not dispatch an unconfigured team.
- Open `docs/EXISTING-PROJECT-AUDIT.md` and `docs/team-work/AUDIT-MIGRATION-TEMPLATE.md` from the separate Blueprint folder. Require owner-approved migration scope before modifications.
- Retain specialized project capabilities as bounded extensions when justified; keep shared policy and adapters synchronized.

## Installed permissions and configuration gate

Before the first job and when managed files change, open `docs/INSTALLED-CHECK.md` from the separate Blueprint folder. Verify actual host restrictions. Keep the approved manifest under owner control. Stop if an expected boundary cannot be established.
