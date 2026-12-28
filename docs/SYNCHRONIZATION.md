# One team, one set of rules, one shared memory

| Source | Authority |
|---|---|
| AGENTS.md | Universal engineering contract |
| CLAUDE.md | Thin Claude entry point |
| canonical/roles.json | Five model-independent roles |
| canonical/skills/ | Shared skill source. Codex gets full copies in .agents/skills. Claude preloads team-governance and living-documentation in full and gets pointers for the rest |
| templates/claude/ and templates/codex/ | Generated platform adapters |
| docs/team-work/README.md | Owner-approved routing |
| Project memory | Shared current state and history |

## Synchronization procedure

Edit canonical sources, never shared instructions in generated copies. From the Blueprint root with Python 3.11+:

- `python -I -S -B scripts/sync-team.py --check` — read-only check, also the default with no flag. It exits 1 on drift or a format error and 0 when the templates match.
- `python -I -S -B scripts/sync-team.py --preview` — lists differences without writing and exits 0 on drift. Use `--check` when drift must fail a check.
- `python -I -S -B scripts/sync-team.py --write` — regenerate managed templates only when approved.
- `python -I -S -B "$HOME/.agentic-team/launcher/v1/job.py" check-memory` — memory check.
- `python -m unittest discover -s tests -v` — fixture tests.

The checker compares generated templates after normalizing Windows CRLF line endings, detects missing and unexpected files, checks role schema and parses generated TOML. Claude frontmatter is generated using constrained fields. Native runtime acceptance is a separate test.

Keep Claude's skills list and Codex's Required skills line in sync. Use [the user installer](ADOPTION.md) to ship one verified set of launcher sources, checks and templates. Never run the launcher from a project copy. After approved merges, verify both installed role sets, skills and hashes with the installed checker. Keep project-specific rules and manual merges under owner approval. The [updater](ADOPTION.md#update-an-installed-project) checks both approved and shipped hashes. It records known copies for older manifests and refreshes both hashes on replacement. Rerun interrupted updates before dispatch. Use `--record-merge` only for files the owner has reviewed against the current Blueprint.

## Mandatory completion gate

Before completing a change to team instructions, roles, skills or adapters, review canonical rules for contradictions, regenerate approved templates, run both checks and relevant tests, and independently compare adopted project copies against canonical intent and approved model settings. Report failures or unavailable checks; do not claim the gate passed. Generated template parity alone does not establish installed-project parity. Use the [installed-project check](INSTALLED-CHECK.md) with the owner-approved manifest; review unlisted files and native runtime separately. Natural-language contradictions require independent judgment.

## Extensibility

Register a new format adapter in scripts/sync-team.py. Map the same roles and skills into the platform's documented schema. Check instruction precedence, supported models, tool permissions and credential handling; add fixtures and native smoke tests. No model or provider is mandatory. Generic conversational adoption remains available without a native adapter. This is not a cross-platform execution engine.

The Blueprint keeps all eight skills. [Init](ADOPTION.md#what-init-copies) copies five by default and adds selected extras in pairs. Regeneration refuses unexpected templates and linked or escaping managed paths during preflight. Use trusted, quiet directories. See [platform compatibility](PLATFORM-COMPATIBILITY.md) for adapter-specific controls.
