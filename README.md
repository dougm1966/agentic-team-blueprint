# Agentic Team Blueprint

Turn simple human requests into coordinated, independently verified software development.

- A portable engineering-team framework for Claude Code, Codex and other agent-capable development environments.
- It is a blueprint and configuration starter, not a standalone agent runtime.

## Team

Human owner → Manager → Architect, Builder, Security & Privacy Reviewer, Verifier.

One active manager; bounded parallel work; economical models for routine tasks; stronger models for difficult decisions; independent review and verification; durable project state.

## Getting started

1. Read [the blueprint](docs/BLUEPRINT.md) and [adoption guide](docs/ADOPTION.md).
2. Inspect your target repository read-only. Reconcile existing instructions and permissions; do not overwrite them.
3. Adopt the relevant entrypoints, roles, shared skills and task templates after approval.
4. Configure the target project's [team operating guide](docs/team-work/README.md) and project policy. Verify actual tool and model availability.
5. Run the [validation plan](docs/VALIDATION.md) in an isolated test repository before authorizing development.
6. Give the active manager a bounded goal. Review consequential decisions and completion evidence.

## Status

- Initial blueprint; agent runtime, cross-application dispatch and automated checks are not yet execution-verified.
- No mandatory paid provider, language, application stack or deployment platform.
- Model selection and license remain owner decisions.
- Do not assume an existing project's permissions or data classification.

See [AGENTS.md](AGENTS.md) for the engineering contract and [execution checklist](docs/EXECUTION-CHECKLIST.md) for framework development.

## Long-term project memory

The [memory policy](docs/MEMORY-POLICY.md) keeps current status separate from historical task records. Mandatory completion maintenance, bounded startup/retrieval and a read-only size checker prevent unchecked document growth. See [current status](docs/PROJECT-STATUS.md) and the [knowledge index](docs/KNOWLEDGE-INDEX.md). Native enforcement remains to be tested.

## Drop-in setup

Open your project in any compatible AI development assistant and say: **Initialize the Agentic Team Blueprint for this project.** See [Onboarding](docs/ONBOARDING.md) and [Synchronization](docs/SYNCHRONIZATION.md). Native Claude and Codex adapters are generated from canonical roles and skills. No mandatory API key or model.

## Three core capabilities

- **Team Builder:** Initialize a new project's engineering team.
- **Team Auditor:** Evaluate an existing project's agents, skills, hooks, memory and instructions against actual code.
- **Team Modernizer:** Propose and, only after approval, migrate existing configurations without blindly replacing useful work.

Existing-project adoption requires the [read-only audit and migration gate](docs/EXISTING-PROJECT-AUDIT.md).
