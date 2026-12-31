# Installed-project drift checks

The template checker validates the Blueprint package, not active project copies. The installed checker adds a separate read-only file-integrity check.

## Approved baseline

For a missing manifest, follow [recovery](ADOPTION.md#recover-an-installation) first. With owner approval, preview any planned recovery using `python -I -S -B "<Blueprint folder>/scripts/setup.py" init --root . --preview` from the project root with the project's [selected skills](ADOPTION.md#what-init-copies). Review all skipped files and get separate approval for each merge. An example follows.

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

Include every adopted managed instruction, role, skill and relevant configuration file. The optional `shipped` map holds original Blueprint hashes before customization. Each entry must name a file in `files` and use 64 lowercase hexadecimal digits. During an update, use [update --record-merge](ADOPTION.md#update-an-installed-project) for each approved model change or hand merge. It records the reviewed file and the current Blueprint version.

Keep the approved manifest in version control or another trusted owner-controlled location. A temporary `pending` map pairs each planned installed hash with its Blueprint hash. Installed checks and jobs stop until you rerun the interrupted update. Never recreate, edit or approve a pending manifest. Never regenerate a manifest to silence drift or include secrets.

Include both sets of role files, both skill trees, scripts, routing and merged instructions. Every managed role, including each approved extra role, must declare both `team-governance` and `living-documentation`. Use a Claude block-style `skills` list and a Codex `developer_instructions` line such as `Required skills: team-governance, living-documentation`. Both skills need approved, nonempty copies under `.agents/skills/` and `.claude/skills/`. A missing declaration or copy stops the installed check and launcher jobs. Use the [update preview](ADOPTION.md#update-an-installed-project) to find missing copies. Passing `--skill` cannot repair an incomplete role.

Run from the adopted project root using Python 3.11+:
```shell
python -I -S -B "<Blueprint folder>/scripts/setup.py" check-installed --root . --manifest team-manifest.json
```

The checker and job launcher require the project's own `AGENTS.md` to contain the core team rules and have an approved manifest entry. They print the exact missing lines, including the Security builder route and separate fresh review and verification for security work on the owner-approved `SECURITY APP`. Preserve project rules, resolve conflicts with the owner and approve the merged hash. The check compares whole lines. A person still needs to review the meaning of surrounding instructions.

The team guide needs one `ACTIVE ROUTE` line set to `blended`, `single-app` or `UNSET`. Any other value fails the installed check.

With a complete model table, a placeholder triggers `OPEN: model not chosen yet` only for a role in the app its row names. Either builder row selects that app's `team-builder` file. The check lists unused placeholders together on one line. An unused role cannot take over when the other app runs out of usage until the owner approves a real model for that file. An unset, incomplete or unreadable table makes the check look at every role file in both apps. All files still undergo the same integrity checks.

The check can print PASS alongside that question. Review all warnings and OPEN items. To suggest an answer the checker reads one `model` line from Codex's own settings without opening Claude settings. With the launcher on, its jobs wait for complete routing. With the launcher off, the owner names the app and model in each brief meanwhile. See the team guide.

The checker requires the five core paired roles, and the Auditor pair once the project has added it, and checks manifest-listed extra role pairs, declared skills and recorded job skills. It searches agent subfolders and reads the name inside each file. It refuses links, unclear names and any repeat of a team role name, and notes other project agents. It compares exact bytes against the approved manifest. Review drift before any approved baseline update. Inspect other unlisted files, native loading, model availability and permission precedence separately.

## Permission validation

Before dispatch, confirm each app in use loads the roles and supports their selected models. Mark unverified items as pending until the required checks pass. Verify actual host-enforced read-only tools or sandbox for architects, auditors and reviewers. Verifiers may run approved tests in isolated scratch environments, not modify application code. Managers write only approved documentation and task records, plus the files of a task done under the small tasks rule in AGENTS.md; builders receive narrowly scoped write access. Do not grant unrestricted shell, network or MCP access merely because an instruction says read-only.

Consult installed-version documentation and perform harmless denied-write and denied-external-action probes in an isolated fixture. If the host cannot enforce the boundary, mark it unsupported; do not expose sensitive or writable production resources to that role. An approved manual alternative must be explicit. Never silently weaken permissions.

Inspect native project/user memory and hooks as separately authorized surfaces; do not let them override canonical project rules or inflate automatic startup context. Do not change global settings without separate permission.

See [platform compatibility](PLATFORM-COMPATIBILITY.md) for documented Claude tool allowlists and Codex parent-session restrictions. Use trusted, quiescent directories; path validation is not a sandbox or protection against concurrent hostile filesystem changes.
