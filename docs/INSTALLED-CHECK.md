# Installed-project drift checks

The template checker validates the Blueprint package, not active project copies. The installed checker adds a separate read-only file-integrity check.

## Approved baseline

After owner-approved installation and independent inspection, record a project-relative JSON manifest outside secret storage:

```json
{
  "schema_version": 1,
  "files": {
    "AGENTS.md": "64-character SHA-256 hex digest",
    ".claude/agents/team-manager.md": "64-character SHA-256 hex digest"
  }
}
```

Include every adopted managed instruction, role, skill and relevant configuration file. Record exact expected hashes after approved model substitutions and project-specific merges. Keep the approved manifest in version control or another trusted owner-controlled location. Do not regenerate it merely to silence drift. Do not hash credentials or include secrets in the manifest.

Run from the Blueprint root using Python 3.11+:
```shell
python scripts/check-installed.py --root /path/to/project --manifest /path/to/approved-manifest.json
```

A mismatch indicates a missing or changed managed file, not necessarily malicious behavior. Review the diff; only update the trusted baseline after explicit approval. The checker does not discover unlisted files, validate model availability, interpret permission precedence or prove native loading. Inspect those independently.

## Permission validation

Before dispatch, verify actual host-enforced read-only tools or sandbox for architects, auditors and reviewers. Verifiers may run approved tests in isolated scratch environments, not modify application code. Managers write only approved documentation and task records, plus the files of a task done under the small tasks rule in AGENTS.md; builders receive narrowly scoped write access. Do not grant unrestricted shell, network or MCP access merely because an instruction says read-only.

Consult installed-version documentation and perform harmless denied-write and denied-external-action probes in an isolated fixture. If the host cannot enforce the boundary, mark it unsupported; do not expose sensitive or writable production resources to that role. An approved manual alternative must be explicit. Never silently weaken permissions.

Inspect native project/user memory and hooks as separately authorized surfaces; do not let them override canonical project rules or inflate automatic startup context. Do not change global settings without separate permission.

See [platform compatibility](PLATFORM-COMPATIBILITY.md) for documented Claude tool allowlists and Codex parent-session restrictions. Use trusted, quiescent directories; path validation is not a sandbox or protection against concurrent hostile filesystem changes.
