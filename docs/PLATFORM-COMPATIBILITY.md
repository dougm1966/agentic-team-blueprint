# Platform compatibility — source review

Reviewed 2026-12-01 against published documentation. This is not an installed-runtime test.

| Capability | Claude Code | Codex |
|---|---|---|
| Project role location | .claude/agents/*.md | .codex/agents/*.toml |
| Role metadata | YAML frontmatter and Markdown body | name, description, developer_instructions and optional model |
| Model selection | Resolve supported model or alias during adoption | Resolve available model during adoption |
| Read-only architect, Auditor and security reviewer | Generated tools allowlist: Read, Grep, Glob, Skill | Parent-session restrictions; custom agent file does not override sandbox_mode or approval_policy |
| Verifier | Shell allowed for authorized checks; use an isolated test environment | Use an isolated test environment |
| Skills | Skill tool in restricted tool lists; pointer files to .agents/skills | Full skills in .agents/skills |

Claude tool allowlists exclude shell and MCP for the architect, Auditor and security reviewer. The verifier has a shell so that it can run tests; a shell can write, so bound it with host permissions. Do not add Bash merely to inspect source. This restriction still requires native validation, and does not authorize access to confidential files.

Codex supports disabling selected capabilities in custom agent files; this alone is not a complete read-only boundary. Use an appropriately restricted parent session or a separately restricted environment for independent review. Do not pretend that per-agent sandbox overrides work. Validate the installed client and effective parent configuration. If the required boundary is unavailable, stop and report.

The launcher sends role text through stdin. Codex gets a read-only sandbox for architect, Auditor and reviewers, workspace-write otherwise, no approvals and network off. Both MCP lists use the same disabled features (plugins, apps, browser_use, computer_use, remote_plugin and hooks). Only servers on the first list get overrides. Verify none remain enabled. Claude uses a named agent, explicit permissions and empty MCP configuration. Only builders and verifiers with [named checks](GUIDE.md#start-and-finish-a-job) receive Bash. Verify host restrictions separately. Fixture tests use fake CLI output.

Claude Code 2.1.354 help and the [CLI reference](https://code.claude.com/docs/en/cli-reference) list `--setting-sources`. The launcher selects `user,project` and excludes `settings.local.json`, including its deny rules. In `.claude/settings.json` only `permissions.deny` and `permissions.ask` lists of strings are accepted. Preview and launch refuse all other keys, including helper commands, hooks, environment overrides and plugins. The offline CLI test found all five project agents with this setting on Claude Code 2.1.354. Verify user and managed permissions, user and managed hooks, skill loading and actual tool restrictions separately. Keep the flag in place if a client rejects it and stop dispatch.

Checked offline on 2026-12-26. Claude Code 2.1.354 ran against a local stand-in for the model. `Read(./**)` and `Edit(./**)` allowed read, search and write inside the project and refused them outside. Bare tool names had allowed all of them. Codex 0.166.0 accepted every launcher option. Its rendered prompt listed a project's extra writable folder, and `writable_roots=[]` removed it. Codex can list hooks as off but gives no list for web search or rules. No real job has confirmed these limits.

For either platform, check effective nested/user/project instructions, native memory, hooks, connected services, actual model resolution and available tool permissions. No silent model substitution. Record client version and observed results. The manager and builder remain subject to the owner-approved scope and host controls. Model placeholders are deliberately unresolved in distribution templates.

## Which apps are supported

| App | State | What that means |
|---|---|---|
| Claude Code | Generated | Roles, skills and launcher support are built and tested with a stand-in for the model |
| Codex | Generated | The same |
| Any app that reads project instruction files | Files only | It can follow AGENTS.md in conversation. No roles are generated and the launcher cannot start it |
| Gemini, Grok, apps that reach models through OpenRouter | Not reviewed | What each app supports has not been checked. Nothing is generated |

An app moves to "Generated" only after its role format and command line are reviewed, an adapter and launcher support are built, and a real installation is tested.

## Primary references

- Claude custom subagents: https://code.claude.com/docs/en/sub-agents
- Claude settings and precedence: https://code.claude.com/docs/en/settings
- Codex custom subagents: https://developers.openai.com/codex/subagents

These pages describe supported configuration, not proof that a particular desktop installation behaves as expected. The installed-project validation remains mandatory.
