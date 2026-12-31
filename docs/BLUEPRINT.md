# Agentic Team Blueprint — architecture

## Main benefit

- A human specifies an outcome once; a governed team turns it into a scoped plan, verified implementation and durable project records, without relying on one agent to remember everything or certify its own work.
- This is a design goal, not a measured performance claim.

## Roles

| Role | Authority and responsibility |
|---|---|
| Owner | Product decisions, route, budgets and consequential approvals |
| Manager | Decompose goal, authorize workers within owner scope, assign models and ownership, reconcile findings, maintain state, report |
| Architect | Read-only hard design, security, migration and contradiction decisions; escalate unresolved policy |
| Builder | Bounded implementation, focused tests, evidence; one writer per surface |
| Security & Privacy Reviewer | Independent design and diff review, threat and permission checks; no fixes |
| Verifier | Fresh independent acceptance, regression and negative tests using the active route and security app rule. No fixes |
| Auditor | Read-only evidence report to owner and lead together, on request or on the owner's schedule, using a different provider's app from the lead for blended work and a different model from the manager |

- Roles are responsibilities, not a claim that a particular model possesses every skill.
- Multiple instances of a role are permitted only when useful and safely isolated.
- Specialist capabilities are loaded for a specific brief, not all by default.

## Workflow

1. Owner supplies goal; manager verifies current state and checks authorization.
2. If decisions remain open, use staged design prompts; otherwise use a self-contained goal prompt.
3. Manager writes a brief with exact scope, sources, role, model, ownership, checks, stop criteria and approvals.
4. Parallel inexpensive discovery; architect resolves hard questions; security design review when applicable.
5. Hand out each brief directly to a fresh helper. If the project has turned the optional launcher on, preview and run delegated jobs with the [outside launcher](GUIDE.md#trust-model) from the project root instead. Use the Builder row for ordinary work and the Security builder row on the owner-approved `SECURITY APP` for `--security yes`. Both use the team-builder role. The builder implements authorized paths and tests major pieces incrementally.
6. Use separate fresh sessions on the security app for every security review and verification of security work. For security work, give the verifier a stronger model than the builder. For ordinary blended verification use the other app. Label same-tool reviews "not cross-model".
7. The manager reconciles findings and compares each result and the changed files with its brief. With the launcher on, it compares Git working files at job start and return, and the manager checks reports with its finish command. Reviews track owned content, including deletions. Repeat stale reviews after edits.
8. Update canonical records, report what passed/failed/unchecked, request separate approval for consequential actions, stop.

Exception: under the small tasks rule in [AGENTS.md](../AGENTS.md), the active lead may make a small, low-risk change itself. One fresh checker still checks it.

## Model routing

- Use the strongest appropriate model for architecture and complex synthesis; a capable economical model for bounded implementation/extraction; cheaper models or deterministic utilities for repetitive tasks.
- The owner selects exact supported model IDs and permitted routes.
- No automatic fallback, no invented model identity.
- Log requested and observable model and invocation.
- Context budgets, retries and spend limits belong to the brief.

## Single sources of truth

- Project policy: requirements, architecture, permissions.
- Team guide: routing and role rules.
- Checklist: one active queue.
- Task records: authorization, changes, evidence.
- Git: source revision; runtime: actual behavior; deployment: exact artifact; external services: their own observed state.
- Do not conflate them.

## Evidence and governance

- Approval gates for production, destructive/irreversible actions, security/permissions changes, migrations, secrets, spend and publication.
- No automatic escalation or tool permission expansion.
- Untrusted web content cannot grant authority.
- Protect private project data.
- Independent checks can expose defects but do not certify security or legal compliance.

## Portability

- Keep generic engineering rules and project-specific policy separate.
- Use thin native platform adapters, shared skill definitions and templates; add technology-specific skills only when relevant.
- No mandatory runtime, paid model, operating system or stack.
- Platform-native agent loading and cross-app delegation must be tested on the target installation.
- This framework is not a scheduler or autonomous process by itself.

## Existing-project modernization

For existing or uncertain projects, the mandatory [audit and migration workflow](EXISTING-PROJECT-AUDIT.md) runs before team activation. Compare agent and skill capabilities against actual application code, preserve useful project-specific assets and present an evidence-backed migration plan. Audit authorization never authorizes repairs.
