<!-- Independent recheck of local commit 0920f85 by a Codex session on a different provider, 2026-12-30. Copied unchanged. -->

CHANGES NEEDED

**ATB-007 recheck** — Verified `main` at `0920f85`, parent `ffe595d`, including the full change from `fb1fa4e`.

## Earlier findings

| Finding | Verdict | Evidence |
|---|---|---|
| Launcher remains mandatory | **NOT FIXED** | `docs/ONBOARDING.md:11`, `scripts/check-installed.py:97` still block manual dispatch |
| Five-role compatibility | **FIXED** | `scripts/check-installed.py:369–377`, `scripts/job.py:173–186,1984–1986` |
| Security reviewer unnecessarily restricted | **FIXED** | `scripts/job.py:1243–1251` limits model separation to the verifier |
| Auditor documentation and required skill | **FIXED** | `docs/GUIDE.md:185,202,225`, `docs/EXISTING-PROJECT-AUDIT.md:84`, `scripts/job.py:1334–1336` |

## High — Provider independence is not enforced

`scripts/job.py:204–209,1243–1251`, `AGENTS.md:16–20`, `canonical/roles.json:53,62`

I demonstrated that a Codex builder and Codex verifier using different model IDs are accepted. The same applies to a Codex lead and Auditor.

Your decision requires the other provider. The implementation requires different model names. The existing single-app fallback and security verification rules also conflict with your decision.

**Smallest fix:** Enforce different providers for both pairs, synchronize the written rules and explicitly resolve the conflicting fallback and security instructions. Add refusal tests for same-provider, different-model combinations.

## High — Launcher-off instructions still contradict each other

`docs/ADOPTION.md:14,26` and `docs/team-work/README.md:13–14,60` permit manual assignments with unset model rows.

However, `docs/ONBOARDING.md:11`, `docs/INSTALLED-CHECK.md:35` and `scripts/check-installed.py:97` say dispatch remains blocked.

A newcomer can complete setup without installing the launcher and use written briefs, but following every instruction consistently is impossible when model rows remain unset.

**Smallest fix:** Make those blocking statements conditional on launcher use and provide one complete manual job example.

## Medium — Auditor upgrade instructions omit a required hash

`docs/ADOPTION.md:61`, `scripts/check-installed.py:237–250`

I reproduced a successful five-role upgrade. Adding the four Auditor files and their approved hashes, then editing the routing guide as instructed, produced a failed installed check for the changed guide.

**Smallest fix:** Explicitly require refreshing the guide's approved hash after editing it. Preserve the project's existing launcher preference.

## Medium — Test coverage weakened or incomplete

- `tests/test_jobs.py:1467–1480` replaces the launcher installation ordering assertion with template synchronization. The revised test passes even if mandatory reinstallation disappears from the launcher-enabled upgrade instructions. Retain separate ordering checks for both modes.
- `tests/test_setup.py:64–73` checks selected phrases and files. It misses the contradictory onboarding and dispatch instructions.
- `tests/test_jobs.py:649–662` proves five-role job execution using a modified current fixture. It never performs an actual previous-version upgrade.

The changed role counts, model fixtures and refusal tests otherwise appear justified.

## Ran versus read

**Passed:** All 30 generated templates, memory check, private-term test, both instruction tests, upgrade ordering test and six setup refusal checks.

**Simulated in memory:** Setup with spaces in the project path, preservation of existing files, five-role upgrade using `fb1fa4e` files, 12 automatic replacements, repeat preview, installed checks and Auditor migration.

**Read:** Full requested diff, launcher protections, documentation and changed tests. No additional weakening of existing launcher protections or private project names, client names or personal paths found.

**Not run:** Full filesystem-writing suite, actual launcher jobs, native role loading or live provider checks. No files changed. Main remains two commits ahead of cached origin.

## Doc/skill fixes found

Apply the corrections above across the canonical instructions, generated roles and affected guides.

**In plain English**

The Blueprint can now be set up without installing the launcher. Older projects can upgrade without immediately adding the Auditor. The biggest remaining problem is that the same AI company can still perform both sides of a check you specifically wanted independent.
