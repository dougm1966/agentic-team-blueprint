<div align="center">

# AGENTIC TEAM BLUEPRINT

### Stop managing individual AI prompts. Start managing an engineering team.

**One team · One set of rules · One shared memory · Multiple AI platforms**

A model-independent framework for organizing AI-assisted software development, auditing existing agent configurations, and modernizing projects without throwing away useful work.

[Get started](#quick-start) · [Meet the team](#meet-the-team) · [Explore the safeguards](#engineering-with-guardrails) · [Inspect the package](#whats-in-the-package)

---

<table>
<tr>
<td align="center"><h2>5</h2>Defined agent roles</td>
<td align="center"><h2>7</h2>Reusable skills</td>
<td align="center"><h2>2</h2>Platform template sets</td>
<td align="center"><h2>3</h2>Validation utilities</td>
</tr>
</table>

**Development status: framework and tooling available · runtime validation pending**

</div>

## Give the AI a goal, not a thousand instructions

You decide what needs to happen. The Blueprint defines how an engineering team should plan the work, assign specialists, investigate difficult questions, implement bounded changes, review the results and preserve the knowledge gained.

It is designed to address familiar problems in AI-assisted development: forgotten decisions, conflicting instructions, redundant agents, uncontrolled scope, expensive context loading and software that has never been independently checked.

This is a reusable configuration and governance framework, not a standalone AI application or execution engine.

## Three ways to transform a project

| TEAM BUILDER | TEAM AUDITOR | TEAM MODERNIZER |
| :--- | :--- | :--- |
| **Start fresh.** Establish roles, shared skills, project rules and memory in a new project. | **Understand what exists.** Compare agents, skills, hooks and documentation against the actual application. | **Improve what works.** Propose an evidence-backed migration that preserves useful capabilities and requires owner approval. |

Existing or uncertain projects follow a mandatory [read-only audit](docs/EXISTING-PROJECT-AUDIT.md) before team activation.

```mermaid
flowchart TD
    A["Discover target project"] --> B{"Existing project?"}
    B -->|New| C["Propose team setup"]
    B -->|Existing or uncertain| D["Audit code, agents, skills, hooks and memory"]
    D --> E["Evidence-backed migration report"]
    C --> F{"Owner approves scope?"}
    E --> F
    F -->|No| G["Stop"]
    F -->|Yes| H["Configure and synchronize"]
    H --> I["Validate in an isolated environment"]
    I --> J["Request separate pilot approval"]
```

The [migration report template](docs/team-work/AUDIT-MIGRATION-TEMPLATE.md) gives each relevant existing component a recommendation: **KEEP · IMPROVE · MERGE · REPLACE · ARCHIVE · ADD · DEFER**.

## Meet the team

```mermaid
flowchart TD
    O["HUMAN OWNER<br/>Goals, permissions and approvals"] --> M["MANAGER<br/>Plan, delegate, reconcile"]
    M --> A["ARCHITECT<br/>Difficult technical decisions"]
    M --> B["BUILDER<br/>Bounded implementation"]
    M --> S["SECURITY & PRIVACY REVIEWER<br/>Independent risk review"]
    M --> V["VERIFIER<br/>Independent acceptance checks"]
    A --> M
    B --> S
    B --> V
    S --> M
    V --> M
    M --> K[("PROJECT KNOWLEDGE<br/>Current state, decisions and evidence")]
```

| Role | Responsibility |
| :--- | :--- |
| Manager | Owns the brief, routing, work assignments and evidence reconciliation; does not implement application code. |
| Architect | Resolves difficult design, migration and security questions through read-only analysis. |
| Builder | Implements the approved scope, tests incrementally and reports actual changes. |
| Security & Privacy Reviewer | Reviews relevant design and actual changes for risks, permissions and data integrity. |
| Verifier | Checks acceptance criteria independently in a fresh context; does not fix the code being verified. |

The [canonical role definitions](canonical/roles.json) are independent of model names. Owners configure the models and applications they actually have access to, with economical models preferred for routine work and stronger models for complex decisions.

## Engineering with guardrails

| Design principle | What the package specifies |
| :--- | :--- |
| **Evidence before action** | Inspect current source, configuration and repository state before making changes. |
| **Safe parallelism** | Independent discovery and isolated work; one writer per application surface. |
| **No self-certification** | Independent review and acceptance checks, preferably in another application or model family. |
| **Human authority** | Separate approval for consequential actions such as deployment, destructive changes, migrations and spending. |
| **Explicit stopping conditions** | Finish the authorized task, report blockers and stop. Completion is not permission to start another task. |
| **Honest verification** | Distinguish source findings, executed tests and live observations from unverified claims. |

These are operating requirements for participating assistants. Actual permission enforcement depends on the host application's sandbox and approval controls.

## Memory that doesn't become a monster

Project status is a snapshot, not a diary. The framework separates information needed today from historical evidence that may be useful tomorrow.

```mermaid
flowchart LR
    A["Startup contract"] --> B["Current status"]
    B --> C["Knowledge index"]
    C --> D["Relevant policies and decisions"]
    C --> E["Task-specific evidence"]
    E --> F["Separate historical records"]
```

| Active document | Line limit |
| :--- | ---: |
| Universal startup instructions | 100 |
| Current project status | 100 |
| Knowledge index | 200 |
| Active task checklist | 200 |
| Current decisions | 250 |
| Reusable lessons | 150 |
| Current handoff | 100 |

These default limits are owner-configurable, with warnings at 80% capacity. Additional byte limits are specified in the [memory policy](docs/MEMORY-POLICY.md). At task completion, the manager is instructed to preserve evidence, remove completed queue entries, replace the current snapshot, consolidate lessons and run the memory checker.

Historical records have no equivalent fixed size cap; the project must still follow its data retention rules. Retrieval is targeted and budgeted rather than loading the entire history on every task. No vector database or external memory service is required.

## A team that learns

Every worker report ends with `Doc/skill fixes found`. The lead queues each fix, simple corrections are placed and checked, and rule changes wait for the owner. The next brief carries the related lessons. See the [learning loop](canonical/skills/living-documentation/SKILL.md).

If one application is not available, the other can build and check, and the report says "not cross-model". The owner can turn this off.

## Change platforms without changing the team's rules

```mermaid
flowchart TD
    A["AGENTS.md — shared engineering contract"] --> C["Canonical roles and skills"]
    C --> D["Claude adapter — Markdown"]
    C --> E["Codex adapter — TOML"]
    C -. "Extension point" .-> F["Future platform adapters"]
    D --> G["Shared project policy and memory"]
    E --> G
    F -.-> G
```

The package includes generated Claude and Codex role templates. Each shared skill has one full copy; Claude gets a small pointer to it (the preloaded team-governance skill is copied in full). The synchronization utility compares the generated files against canonical output, detects missing or unexpected templates, and parses generated TOML.

No required model, paid provider or API key is built into the framework. Additional platforms can adopt the generic instructions conversationally; native integrations need their own adapters and compatibility tests.

See the [synchronization policy](docs/SYNCHRONIZATION.md) for source ownership, regeneration and the required completion gate.

## Seven reusable skills

| Skill | Purpose |
| :--- | :--- |
| [Team governance](canonical/skills/team-governance/SKILL.md) | Routing, ownership, approvals and handoffs |
| [Engineering quality](canonical/skills/engineering-quality/SKILL.md) | Focused implementation and meaningful tests |
| [Security and privacy review](canonical/skills/security-privacy-review/SKILL.md) | Permissions, data flows and risk assessment |
| [Independent verification](canonical/skills/independent-verification/SKILL.md) | Evidence-based acceptance checks |
| [Living documentation](canonical/skills/living-documentation/SKILL.md) | Current records, history and memory maintenance |
| [UI accessibility review](canonical/skills/ui-accessibility-review/SKILL.md) | Keyboard, focus, semantic labels and responsive behavior |
| [Existing-project audit](canonical/skills/existing-project-audit/SKILL.md) | Assess and plan the modernization of legacy configurations |

## Quick start

**1. Bring the Blueprint into your project.** Copy it into a separate folder or give your development assistant its repository location. Do not overwrite existing project files.

**2. Open the project in your AI development application.** Give the assistant this instruction:

```text
Initialize the Agentic Team Blueprint for this project.
Investigate read-only first and follow its onboarding guide.
Ask for approval before changing files.
```

**3. Review the proposed setup.** Resolve project-specific rules, model availability, permissions, verification expectations and any conflicts.

**4. Approve the configuration and validate it.** Keep routing unconfigured until the appropriate approvals and compatibility checks are satisfied. Authorize the first pilot separately.

No mandatory terminal wizard or new API credentials for conversational onboarding. Direct API integrations, if selected, require their own secure authentication.

Read the [onboarding guide](docs/ONBOARDING.md) and [adoption guide](docs/ADOPTION.md) for details.

## What's in the package?

```text
agentic-team-blueprint/
├── AGENTS.md               Universal engineering contract
├── CLAUDE.md               Claude entry point
├── canonical/
│   ├── roles.json          Model-independent role definitions
│   └── skills/             Shared skill sources
├── templates/
│   ├── claude/             Generated Markdown roles and skills
│   └── codex/              Generated TOML roles and skills
├── docs/                   Architecture, memory and onboarding
│   ├── team-work/          Briefs, reports, handoffs and audit template
│   └── archive/            Historical record conventions
├── scripts/
│   ├── sync-team.py        Template generation and drift detection
│   ├── check-memory.py     Document size and lifecycle checks
│   └── check-installed.py  Approved installed-file integrity checks
└── tests/                  Unit-test fixtures for validation utilities
```

### Inspect the checks yourself

From the Blueprint repository root, using Python 3.11 or newer:

```shell
python scripts/sync-team.py
python scripts/check-memory.py
python -m unittest discover -s tests -v
```

The first two commands are read-only by default. See [installed checks](docs/INSTALLED-CHECK.md) for checking an adopted project's approved manifest. The separate `--write` option on the synchronization utility regenerates managed templates and should be used only within approved scope.

## Evidence and development status

| Available in this repository | Still requires validation |
| :--- | :--- |
| Role definitions and generated platform templates | Native desktop/CLI loading and exact model availability |
| Shared skill instructions and project policies | Actual delegation, cross-platform handoffs and host permissions |
| Synchronization, memory and installed-integrity checking source code | Execution of Python checks and unit tests |
| Onboarding, audit and migration procedures | End-to-end adoption and recovery in real projects |

No measured token savings, security certification, universal runtime compatibility or autonomous repair capability is claimed. The project is released under the [MIT License](LICENSE).

[Current project status](docs/PROJECT-STATUS.md) · [Validation plan](docs/VALIDATION.md) · [Development checklist](docs/EXECUTION-CHECKLIST.md)

---

<div align="center">

**Build with purpose. Verify with evidence. Keep the human in control.**

</div>
