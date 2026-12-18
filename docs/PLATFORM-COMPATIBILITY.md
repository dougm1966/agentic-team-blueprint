# Platform compatibility — source review

Reviewed 2026-12-01 against published documentation. This is not an installed-runtime test.

| Capability | Claude Code | Codex |
|---|---|---|
| Project role location | .claude/agents/*.md | .codex/agents/*.toml |
| Role metadata | YAML frontmatter and Markdown body | name, description, developer_instructions and optional model |
| Model selection | Resolve supported model or alias during adoption | Resolve available model during adoption |
| Read-only architect and security reviewer | Generated tools allowlist: Read, Grep, Glob, Skill | Parent-session restrictions; custom agent file does not override sandbox_mode or approval_policy |
| Verifier | Shell allowed for authorized checks; use an isolated test environment | Use an isolated test environment |
| Skills | Skill tool in restricted tool lists; pointer files to .agents/skills | Full skills in .agents/skills |

Claude tool allowlists exclude shell and MCP for the architect and security reviewer. The verifier has a shell so that it can run tests; a shell can write, so bound it with host permissions. Do not add Bash merely to inspect source. This restriction still requires native validation, and does not authorize access to confidential files.

Codex supports disabling selected capabilities in custom agent files; this alone is not a complete read-only boundary. Use an appropriately restricted parent session or a separately restricted environment for independent review. Do not pretend that per-agent sandbox overrides work. Validate the installed client and effective parent configuration. If the required boundary is unavailable, stop and report.

For either platform, check effective nested/user/project instructions, native memory, hooks, connected services, actual model resolution and available tool permissions. No silent model substitution. Record client version and observed results. The manager and builder remain subject to the owner-approved scope and host controls. Model placeholders are deliberately unresolved in distribution templates.

## Primary references

- Claude custom subagents: https://code.claude.com/docs/en/sub-agents
- Claude settings and precedence: https://code.claude.com/docs/en/settings
- Codex custom subagents: https://developers.openai.com/codex/subagents

These pages describe supported configuration, not proof that a particular desktop installation behaves as expected. The installed-project validation remains mandatory.

## Grok — candidate third host (not activated)

The owner reports Grok is available on mobile only during the pilot; no local
Grok CLI or desktop installation is confirmed. No direct Grok execution or
repository access is available to the pilot orchestrator.
[Official pricing](https://docs.x.ai/x-subscription/pricing) lists Grok Bot access and
a shared weekly usage pool; do not assume unlimited usage, additive Bot quota,
API credits, or authorization for paid top-ups. Existing SuperGrok is a legacy
subscription. Confirm the actual account and features at activation.

- **Grok Bot:** candidate for owner-mediated, read-only analysis and independent
  review of approved sanitized briefs. No native repository permissions, tools,
  model identity, automatic delegation or secure handoff are assumed.
- **Grok Build:** [official product documentation](https://x.ai/build) describes a
  coding client with AGENTS.md, skills, MCP and plan mode. Do not equate that with
  Grok Bot or assume installed runtime behavior. Verify actual client, subscription
  entitlement, version, role/skill loading, effective permissions and model
  selection before approving repository access.
- **API:** distinct integration; not required and not authorized by a consumer
  subscription. No keys, top-ups, sign-in automation or paid calls.

Until activation is verified, Grok remains a candidate only. Use existing generic
brief and report formats, not a third canonical role set. Record an unobservable
model or usage as unknown; never substitute silently. If permission enforcement,
scope, data policy or independent review cannot be established, block the work.
