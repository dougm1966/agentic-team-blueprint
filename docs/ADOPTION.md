# Adopt in a new or existing project

1. Inspect repository instructions, existing agent/skill files, project policies, Git status and installed tools read-only. Identify conflicts and protected paths.
2. For existing or uncertain projects, complete [the mandatory audit](EXISTING-PROJECT-AUDIT.md) and present the migration report first. Propose a scoped adoption plan. Never replace existing project instructions blindly; merge only with approval. Keep original product rules in canonical policy.
3. Copy approved entrypoints, role adapters, shared skills, team-work templates, audit policy and validation plan. Do not copy private project history, local paths, credentials or business data.
4. Fill PROJECT-POLICY with stack, environments, authority map, data classification, protected actions, test commands and integration boundaries. Select exact models and routes in the operating guide after checking availability. Default UNSET prevents dispatch.
5. Validate native platform role metadata and actual loading. Resolve model IDs using installed tools; role templates are not proof of compatibility. Test isolated read-only and bounded-write dispatch, other-app review and handoff. No global configuration changes without consent.
6. Authorize one harmless pilot; independently check source and test evidence; record limitations. Only then use for real development.
7. Keep one full copy of each shared skill in .agents/skills and use the generated Claude pointers (team-governance is preloaded, so it stays a full copy); keep project policy out of generic copies. Review upstream updates as proposed changes, not automatic overwrites.

- For a new project: complete design and approval before application coding.
- For existing projects: preserve current branch, uncommitted work and established sources of truth.

## Memory setup

- Adopt MEMORY-POLICY.md, PROJECT-STATUS.md, KNOWLEDGE-INDEX.md, HANDOFF.md, archive conventions, scripts/check-memory.py and tests/test_memory.py along with the existing instructions.
- Initialize fresh snapshots and an active-only queue; do not copy historical project data.
- For existing projects, inspect and preserve all history before trimming bloated documents. Obtain approval for migration scope.
- Run the check in the target repository and validate the completion gate. Do not declare runtime enforcement until tested.

## Drop-in setup

Follow [Onboarding](ONBOARDING.md) and [Synchronization](SYNCHRONIZATION.md). Adopt canonical sources and checks together with adapters. No required API keys or wizard.

## Installed configuration

Adopt memory-limits.json, scripts/check-installed.py and its tests along with the existing checks. Follow [installed checks](INSTALLED-CHECK.md) and preserve the owner-approved manifest. Verify effective instruction precedence and permission restrictions in each actual host before dispatch.
