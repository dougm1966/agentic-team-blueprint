# Installed-project drift checks

The template checker validates the Blueprint package, not active project copies. The installed checker adds a separate read-only file-integrity check.

## Approved baseline

If team-manifest.json is missing, run `python -I -S -B "<Blueprint folder>/scripts/setup.py" init --root "C:\Projects\MyProject"` from the project root with the project's [selected skills](ADOPTION.md#what-init-copies). Init lists new and identical managed copies. Inspect skipped changes and approve the final file list and hashes. An example follows.

```json
{
  "schema_version": 1,
  "files": {
    "AGENTS.md": "64-character SHA-256 hex digest",
    ".claude/agents/team-manager.md": "approved role SHA-256 hex digest"
  },
  "shipped": {
    ".claude/agents/team-manager.md": "original template SHA-256 hex digest"
  }
}
```

Include every adopted managed instruction, role, skill and relevant configuration file. After a model substitution, change only `files`. The optional `shipped` map holds original Blueprint hashes before customization. Each entry must name a file in `files` and use 64 lowercase hexadecimal digits. After a reviewed hand merge, use [update --record-merge](ADOPTION.md#update-an-installed-project) to refresh both hashes for the named file.

Keep the approved manifest in version control or another trusted owner-controlled location. A temporary `pending` map pairs each planned installed hash with its Blueprint hash. Installed checks and jobs stop until you rerun the interrupted update. Never approve a pending manifest, regenerate it to silence drift or include secrets.

Include both sets of role files, both skill trees, scripts, routing and merged instructions. Every managed role, including each approved extra role, must declare both `team-governance` and `living-documentation`. Use a Claude block-style `skills` list and a Codex `developer_instructions` line such as `Required skills: team-governance, living-documentation`. Both skills need approved, nonempty copies under `.agents/skills/` and `.claude/skills/`. A missing declaration or copy stops the installed check, preview and start. Passing `--skill` cannot repair an incomplete role. See [upgrade steps](ADOPTION.md#update-an-installed-project).

Run from the adopted project root using Python 3.11+:
```shell
python -I -S -B "<Blueprint folder>/scripts/setup.py" check-installed --root . --manifest team-manifest.json
```

The checker and job launcher require the project's own `AGENTS.md` to contain the core team rules and have an approved manifest entry. They print the exact missing lines, including the separate Claude Security builder route and fresh Claude review and verification for security work. Preserve project rules, resolve conflicts with the owner and approve the merged hash. The check compares whole lines. A person still needs to review the meaning of surrounding instructions.

While a role has no chosen model, the passing check also prints `OPEN: model not chosen yet: ask the owner` with the question to ask. To suggest an answer it reads one `model` line from Codex's own settings without opening Claude settings. Launcher jobs stay blocked. With the launcher off, the owner names the app and model in each brief meanwhile; see the team guide.

The checker requires the five core paired roles, and the Auditor pair once the project has added it, and checks manifest-listed extra role pairs, declared skills and recorded job skills. It searches agent subfolders and reads the name inside each file. It refuses links, unclear names and any repeat of a team role name, and notes other project agents. It compares exact bytes against the approved manifest. Review drift before any approved baseline update. Inspect other unlisted files, native loading, model availability and permission precedence separately.

## Permission validation

Before dispatch, verify actual host-enforced read-only tools or sandbox for architects, auditors and reviewers. Verifiers may run approved tests in isolated scratch environments, not modify application code. Managers write only approved documentation and task records, plus the files of a task done under the small tasks rule in AGENTS.md; builders receive narrowly scoped write access. Do not grant unrestricted shell, network or MCP access merely because an instruction says read-only.

Consult installed-version documentation and perform harmless denied-write and denied-external-action probes in an isolated fixture. If the host cannot enforce the boundary, mark it unsupported; do not expose sensitive or writable production resources to that role. An approved manual alternative must be explicit. Never silently weaken permissions.

Inspect native project/user memory and hooks as separately authorized surfaces; do not let them override canonical project rules or inflate automatic startup context. Do not change global settings without separate permission.

See [platform compatibility](PLATFORM-COMPATIBILITY.md) for documented Claude tool allowlists and Codex parent-session restrictions. Use trusted, quiescent directories; path validation is not a sandbox or protection against concurrent hostile filesystem changes.
