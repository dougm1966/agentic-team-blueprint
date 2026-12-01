# ATB-001 — static review follow-up

Baseline: 8929a5f9acdefaf1ed3411a5d59c61219022c06c.

| Finding | Source-based correction |
|---|---|
| Missing canonical skills other than governance could pass when both generated copies were removed | Required skill inventory checked by sync-team.py |
| Canonical linked paths and output directory links could escape the intended tree | Path containment and link checks added |
| Regeneration could proceed despite unexpected templates | Preflight refusal added |
| Memory config accepted malformed structures or ignored a dangling config link | Stricter shape checks and link-first validation |
| Installed manifest allowed problematic Windows device names and path aliases | Path and schema checks tightened |
| Reviewer permissions were only described in prompts | Claude architect/reviewer allowlists generated; Codex inherited permissions explicitly documented |

Residual limitations: path checks are not a security sandbox and cannot eliminate concurrent filesystem races or all filesystem-specific aliases. Run only in trusted quiescent project directories; never run regeneration against untrusted files. The installed manifest checks listed exact bytes, not completeness, provenance or semantic behavior. Test fixtures are source only until executed. No separate independent reviewer was available.

## License recommendation

Apache-2.0 is recommended if the owner wants permissive commercial and private adoption with an explicit contributor patent grant. MIT is a simpler permissive alternative. GPL-style reciprocal licensing is a different distribution decision and not necessary for interoperability. Verify ownership and third-party notices before adopting any license. No license granted or LICENSE file added; owner decision pending.

References: https://choosealicense.com/licenses/apache-2.0/ and https://choosealicense.com/licenses/mit/.
