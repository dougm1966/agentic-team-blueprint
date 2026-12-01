# Approved migration manifest

Status: PROPOSED / APPROVED / APPLIED / VERIFIED / BLOCKED

- Target root and repository identity:
- Baseline revision and dirty/untracked state:
- Exact owner-approved scope:
- Approved platform, role/model mappings and permissions:
- Recovery location and method:

| Path | Action | Baseline SHA-256 or absent | Expected SHA-256 or absent | Source / rationale |
|---|---|---|---|---|
| | KEEP / ADD / EDIT / MOVE / ARCHIVE | | | |

Record move source and destination separately. Hash actual bytes; never include secret values. For approved installed roles and skills, maintain a JSON manifest as described in docs/INSTALLED-CHECK.md.

Before applying, verify the baseline has not drifted. After applying, compare actual paths and hashes with the approved scope, check preserved capabilities and independently verify. Stop on unexpected changes. Do not overwrite unrelated local work. No automatic deletion or rollback.
