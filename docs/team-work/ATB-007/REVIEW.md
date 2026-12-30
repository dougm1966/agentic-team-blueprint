<!-- Independent review of local commit ffe595d by a Codex session on a different model, 2026-12-30. Copied unchanged. -->

# CHANGES NEEDED

**ATB-007-REVIEW** — Independently verified local `main` at `ffe595d`, parent `fb1fa4e`. The Auditor is implemented, but the launcher remains mandatory in several instructions.

## Critical — Launcher is still required

`docs/DECISIONS.md:12` says the launcher is optional. These instructions contradict that decision.

| Blocker | File and line |
|---|---|
| Mandatory launcher preview and finish | `canonical/roles.json:13`, `canonical/skills/team-governance/SKILL.md:13`, both generated adapter copies |
| Mandatory delegated execution | `docs/GOAL-PROMPT.md:9`, `docs/BLUEPRINT.md:30–32`, `docs/team-work/README.md:58` |
| UNSET blocks dispatch, including manual work | `canonical/roles.json:7,20,29,40,50`, `docs/team-work/README.md:3–12,81`, `AGENTS.md:51` |
| Setup requires launcher installation | `README.md:67,202–207`, `docs/ADOPTION.md:4–22`, `docs/GUIDE.md:133–136`, `docs/ONBOARDING.md:11–15` |
| Installed checks and upgrade gates | `docs/INSTALLED-CHECK.md:7,30–37`, `docs/ADOPTION.md:60,113–117`, `docs/EXISTING-PROJECT-AUDIT.md:84–85`, `docs/team-work/README.md:87` |
| Completion requires launcher-based memory check | `AGENTS.md:35,44`, `docs/MEMORY-POLICY.md:48–49,63`, `docs/team-work/README.md:67–77`, `docs/SYNCHRONIZATION.md:20,25–29`, `docs/VALIDATION.md:16`, `docs/GUIDE.md:477,536–538` |
| Project commands explicitly refuse execution | `scripts/job.py:5–6`, `scripts/project-stub.py:4–6` |

**Smallest fix:** Make launcher-specific instructions conditional. Document manual routing, verification and direct Blueprint check commands. Regenerate adapters.

## High — Five-role projects break on upgrade

`scripts/check-installed.py:13,367–375` requires six roles. `scripts/job.py:173–184,1332,1691` blocks startup and finishing. The updater skips unlisted files at `scripts/job.py:1980–1982`.

Existing projects must add:

- `.claude/agents/team-auditor.md`
- `.codex/agents/team-auditor.toml`
- `.claude/skills/blueprint-audit/SKILL.md`
- `.agents/skills/blueprint-audit/SKILL.md`
- Auditor routing row, approved models, distinct verifier model and updated manifest hashes.

**Fix:** Preserve five-role compatibility until explicit migration. Document the upgrade.

## High — Model enforcement exceeds approval

`scripts/job.py:206–207,1241–1246` correctly rejects matching models, but also rejects same-model security reviewers. The approved rule names only the verifier and Auditor.

`AGENTS.md:16` still describes model-family separation as preferred. `canonical/roles.json:53` omits mandatory verifier separation.

**Fix:** Restrict enforcement to the approved pairs and synchronize wording.

## Medium — Auditor and documentation gaps

The Auditor matches across generated templates, is read-only and reports jointly (`canonical/roles.json:59–65`, `canonical/skills/blueprint-audit/SKILL.md:6–10`).

However, its audit skill is not automatically required by the launcher (`scripts/job.py:1332–1335`). The guide omits Auditor from both role tables and still says five roles (`docs/GUIDE.md:178–200,318`). Existing-project onboarding omits Auditor (`docs/EXISTING-PROJECT-AUDIT.md:84`).

## What I ran versus read

**Passed:** Template synchronization (30 files), memory check, private-term test and in-memory routing checks. No private-term or personal-path matches detected.

**Read:** All four changed test files. Both refusal tests would fail if their model checks disappeared (`tests/test_refusal_advice.py:142,180,837–850,978–997`). No weakened assertions found. Missing coverage for launcher-free operation and five-role migration.

**Full suite skipped:** `tests/test_jobs.py:40,46,915` creates repository-local `tmp*` directories. None currently visible. Nothing removed.

## Doc/skill fixes found

Apply the corrections above and update status, checklist and handoff to reflect ATB-007. No builder brief was tracked. No files changed. Main is one commit ahead of cached origin.
