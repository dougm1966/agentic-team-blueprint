# Decisions

Framework baseline: one active manager and four specialist roles; project-independent policy; bounded parallel work; independent review and verification; durable records; explicit approval gates.

- Proposed: platform-native adapters with exact model metadata selected during adoption.
- License: MIT (owner decision, 2026-12-12).
- Additional platform adapters remain unresolved.
- No third-party skill code incorporated.

## Auditor and other-provider checking (2026-12-30)

The owner approved a sixth role, a read-only Auditor that reports to owner and lead together, and two independence rules: the verifier uses a different provider's app from the builder, and the Auditor a different provider's app from the lead. The owner's rule (2026-12-30): one provider always checks the other; if one runs out of usage the lead may work with the other alone without asking again, tells the owner and switches back. A project with one app works that way all the time. Such a check runs in a fresh session on a stronger model than the builder's, from a written checklist, and is labelled "not cross-model" with the reason. Security work stays on the security app and waits if it is unavailable. The launcher is optional and off by default: a project turns it on with `LAUNCHER: ON` in its team guide, and every launcher step in the team documents applies only then. Setup, update and the checks run from the Blueprint folder through `scripts/setup.py`; only an applied update can write outside the project: one guard file under `~/.agentic-team/records/`, and only when the project has job records or that folder already exists. For jobs it starts, the launcher enforces both rules; the different-model check does not apply to the security reviewer. A five-role project keeps working until it adds the Auditor. A project with only one model cannot meet the verifier rule; whether to allow a recorded same-model exception is an open owner decision.

## Learning loop and operations (2026-12-12)

- Owner approved: learning loop for skills and roles, single-app fallback (default ON) within the Claude-only security rule, skill loading for restricted roles, shared-skill pointers for Claude, and a shell for the Claude verifier.
- Workers read only their brief, its named files and the routing lines.

## Memory governance

- Owner approved mandatory document lifecycle and additional memory safeguards: bounded startup, targeted retrieval, size checks, archive and deduplication.
- Initial line/byte caps and discretionary retrieval budgets are defined in MEMORY-POLICY.md; exact token measurement and native hooks remain unverified.

## Platform portability

- Owner approved canonical roles and skills, generated adapters, synchronization and format checks, mandatory gate and extensibility.
- Drop-in conversational onboarding is preferred; no mandatory wizard, terminal or API keys. Native runtime compatibility remains pending.

## Existing-project onboarding

- Owner approved mandatory read-only audit and evidence-based migration for existing or uncertain projects as a core feature.
- Preserve useful agents, skills, application behavior and history; compare against actual source before recommending changes. Exact migration scope requires separate owner approval.

## Small tasks and evidence (2026-12-24)

- Owner approved the small tasks rule (fast lane) in AGENTS.md: the active lead may make a small, low-risk change itself, and one fresh checker must check it. It replaces the full team and separate reports for that task only.
- Owner approved: confirm a brief exists before sending a helper, give the security reviewer the full code change, and save proof that a bug existed before the fix.
- Owner approved: no task is done until its documents, checklist entry, status, handoff, knowledge index and next step are up to date.
- Owner approved: money calculations, anything that could raise costs, shared code behind protected areas, the project's approval rules, and legal wording or customer promises always go to the full team. A small task that grows stops and is handed over with a list of its edits.
- The fast lane limits are a judgment and have not been tested in use.

## Job checks (2026-12-26)
- Use the Builder row for ordinary builds. With --security yes, use the Security builder row and team-builder role, then a fresh, separate reviewer and verifier. All three use the security app named in the team guide, as do all security reviews. Label same-tool reviews "not cross-model" in the brief and report.
- If a provider flags a request, stop, tell the owner, and never reword or resend it.

- Owner approved a shared launcher, non-overwriting init, paired-role and skill checks, report and independent review gates, and a manual 75% usage cutoff. See [job checks](GUIDE.md#start-and-finish-a-job).
- Require the project's team rules before dispatch. Use `user,project` to load Claude project agents and skills. Exclude local settings. Accept only `permissions.deny` and `permissions.ask` string lists in shared settings. Treat environment and Claude settings changes as outside the job's scope, even when Git ignores them.
- Security review fixes, re-checked and cleared in ATB-004: refuse Codex for every role on security work, refuse Codex project settings outside a short list, hash everything in owned paths, require a recorded finish for every started review and IDs in every report, and refuse tools inside the project. Pass the environment on without names that look like secrets, because an exact list was not proven to keep sign-in and project tests working.
- Keep job evidence private. Check website uploads and public files for team material before release.
- Keep shipped hashes separate from approvals. Replace only approved copies that match the shipped file except for the role model ID. Save planned hashes before replacement so a retry can finish exact writes. The owner records both hashes after a hand merge. Keep project instructions, routing, policy and records under manual control.

## Merging finished work (2026-12-28)

- Owner approved: finished work does not pile up on a branch. At closing the lead reports unmerged and unpushed commits. It recommends a merge and push only at a good stopping point, not after every task, and warns when finished work has waited. The owner decides. See AGENTS.md.

## Testing, architecture and secrets (2026-12-28)

- Owner approved: testing rules in the engineering-quality skill (observable behavior, test kind by risk, no fixed mix or coverage target, mock only outside services, never weaken a test to pass); the verifier reports changed, deleted and skipped tests and compares criteria.
- Owner approved: for work the small tasks rule excludes, a separate job writes the acceptance tests and the builder cannot own them.
- Owner approved: named triggers for asking the architect, and a brief line for the decisions that apply.
- Owner approved: Claude jobs are denied reading `.env` and `.env.*` files. `.env.local` is included because it usually holds the real secrets.
- Owner approved: the checks and tests run on GitHub for every push.

## Security app setting (2026-12-28)

- Owner approved: the app that does security work is a setting, `SECURITY APP` in the team guide, not a fixed rule. It ships as Claude because Codex flagged security reviews. This replaces the Claude-only security rule above. A guide without the line keeps Claude. The Blueprint should not depend on one vendor.

## Custom team design direction (2026-12-28)

Owner decided. Not built; this guides the design.

- Look first, switch later, always. The Blueprint builds the new team in its own folder and takes over nothing. The switch happens only when the owner asks for it.
- The project's existing agents and skills are never edited. Good ones are copied into the Blueprint folder, renamed, and only the copy is changed to follow Blueprint rules.
- The Blueprint decides what the project needs. The core roles (manager, architect, builder, security reviewer, verifier) are always included.
- Where the project already has its own version of a core role, the new team has one such role, not two: the copy of the project's own, keeping the best of it and adapted to Blueprint rules.
- The same holds for everything the project already has: other agents, skills and automatic commands. Combine the best of theirs with the best of the Blueprint's, so all of it works under Blueprint rules.
- The owner gets a side-by-side comparison of what they had and what was built, as an HTML page.
- At the switch, old agents are parked, not deleted, so the switch can be undone.
- Keep the designed team small. Every project gets the six core roles and the standard skills. A role is added only for lasting work the project really has; a workflow, a skill or a one-off helper covers the rest. Each added role names the project evidence that calls for it.

## Three-failure stop and skill review (2026-12-28)

- Owner approved: stop and ask the owner after three failures for the same cause.
- Owner approved: the audit reads the source of a skill, hook or automatic command before recommending it be kept or copied, and reports briefly what it does and any risk.

## Audit scope and scorecard, and the loop shape (2026-12-28)

- Owner approved: the audit report states the paths the owner allowed it to read and the paths it did not read, and opens with a scorecard: PASS, WATCH, FAIL or NOT READ for each area.
- Owner approved: every loop answers six questions: trigger, owner, steps, gate, record and stop. Filling gaps in existing loops is a rule change and needs the owner's approval of the wording.
- Owner approved, to close four gaps: a bug fix stops if its test cannot be made to fail first; the brief links to the architect's report; each provider refusal is recorded in the task's result; the repository-care report goes in the task's result.
- Noted for later: the launcher could refuse to finish a bug-fix job when the before-fix proof is missing.

## Launcher reruns checks (2026-12-28)

- Owner asked for written rules to become automatic. First step: the launcher reruns a Claude job's approved `Check:` commands and fails the job on a failed or unstartable check.
- Still to do: the same for Codex jobs, proof that a bug-fix test failed first, and recognizing risky work from the files changed.

## Repository care skill (2026-12-28)

- Owner approved: repository care is a skill, not a sixth role. The lead uses it at closing, beside the merge rule above, and any role may be given it. It is optional: add it with `init --skill repository-care`. It reports and recommends only; deleting a branch or repository, changing visibility, force-pushing or rewriting history needs the owner's explicit yes each time.
