Received 2026-12-30, team-builder: `docs/team-work/ATB-009/BRIEF.md` and the seven second-round corrections.

**Builder checks passed.** ATB-009 remains open for fresh Claude review and the Codex-only setup trial.

1. `scripts/check-installed.py` now skips an unused app’s role files only when the table has rows and every app entry is exactly Claude or Codex, ignoring case. Otherwise it checks both apps. Eight focused checks passed.
2. `skills/blueprint-setup/SKILL.md` and `docs/EXISTING-PROJECT-AUDIT.md` now call for a migration summary of up to three sentences. The assistant prepares the hashes and full manifest separately.
3. When the check prints `OPEN:`, the skill offers the recommended team again without asking for model IDs. `MODEL_QUESTION` is unchanged.
4. The skill and `README.md` now say “Tried on practice projects, once in Codex, not yet on a real project.”
5. `docs/ONBOARDING.md` now follows the same role-file checks and directs the assistant to find Claude’s available choices.
6. `docs/GUIDE.md` records dated policy approval on the “Owner decisions and unresolved questions” line of `docs/PROJECT-POLICY.md`.
7. The skill and `docs/ADOPTION.md` now limit the first reply to four questions, each with one question mark. One yes accepts the proposed answers for all 12 policy lines. Each existing-file merge still requires separate approval.

Updated `CHANGELOG.md`, `docs/PROJECT-STATUS.md`, `docs/team-work/HANDOFF.md` and `docs/EXECUTION-CHECKLIST.md`. The skill is **113 lines**. All edited files retained their line endings. The policy template needed no change. The test file’s SHA-256 matched before and after.

**Verification**

- Windows, Python 3.13.3. `python -B -m unittest discover -s tests` ran once in one process with Claude and Codex off `PATH`. **280 passed, one skipped** in 897.961 seconds. Native Claude discovery was skipped.
- `python -I -S -B scripts/sync-team.py --check` passed for all 30 templates.
- `python -B scripts/check-memory.py --root .` passed.
- `python -B -m unittest discover -s tests -p test_private_terms.py -v` passed with the local list.
- `git -c core.whitespace=cr-at-eol diff --check` passed. Git warned that the global ignore file was inaccessible.

Local `main` is at `6d582b6`, 14 commits ahead of the locally recorded `origin/main`. Nothing was staged or committed. No network was used. GPT-6 Luna was unavailable in the listed choices. The assigned builder session’s exact model was unverified.

## Exact example first reply

This example assumes a clean, reviewed Blueprint copy and a small Python word counter with no Git history. The file list came from a scratch preview. The AI versions are example choices, subject to availability in the owner’s Codex app. The working Blueprint copy itself was dirty, so the preview warned against installing from it.

> **1. Use Codex alone to lead the work and handle security?**
>
> **2. Use this recommended team?**
>
> - GPT-6.1 Sol plans the work and handles difficult design decisions.
> - GPT-6.1 Terra builds ordinary and security changes.
> - GPT-6.2 Astra checks security and verifies the work independently. It’s stronger than the builder.
> - GPT-6.2 Sol audits how the team followed the rules. It’s different from the lead.
>
> **3. Is this policy complete and correct?** One yes accepts the whole list. You can correct any line.
>
> - Maintain the word counter. Ask before adding features.
> - Follow the README and existing code.
> - Use this folder as the source of truth. Start Git here to track changes.
> - Use Python and its built-in tools.
> - Work on this computer only.
> - Keep files and their contents private and local.
> - Ask before changing access or security rules.
> - Use approved local tools, spend nothing and leave keys alone.
> - Run `python -m unittest discover -s tests` and use the system’s temporary folder.
> - Ask before publishing or deleting anything.
> - The team updates the notes. You approve publication.
> - Record your decisions and the date. I see no other open issues.
>
> **4. Shall I make exactly these changes?**
>
> I found a Python word counter, a test and no existing agents or skills. I’ll keep the code, tests, README and `.gitignore` as they are. The Blueprint supplies standard roles and doesn’t yet design custom ones.
>
> I’ll start Git here, record the choices above and leave automatic job launching off. I’ll add the standard files for both apps and set up only Codex for use. No extra skills or file merges are needed.
>
> **Files to create**
>
> ```text
> docs/PROJECT-STATUS.md
> docs/EXECUTION-CHECKLIST.md
> docs/DECISIONS.md
> docs/team-work/HANDOFF.md
> docs/team-work/LESSONS.md
> AGENTS.md
> CLAUDE.md
> memory-limits.json
> docs/PROJECT-POLICY.md
> docs/MEMORY-POLICY.md
> docs/team-work/README.md
> scripts/job.py
> .claude/agents/team-manager.md
> .claude/agents/team-architect.md
> .claude/agents/team-builder.md
> .claude/agents/team-security-reviewer.md
> .claude/agents/team-verifier.md
> .claude/agents/team-auditor.md
> .claude/skills/blueprint-audit/SKILL.md
> .claude/skills/engineering-quality/SKILL.md
> .claude/skills/independent-verification/SKILL.md
> .claude/skills/living-documentation/SKILL.md
> .claude/skills/security-privacy-review/SKILL.md
> .claude/skills/team-governance/SKILL.md
> .codex/agents/team-manager.toml
> .codex/agents/team-architect.toml
> .codex/agents/team-builder.toml
> .codex/agents/team-security-reviewer.toml
> .codex/agents/team-verifier.toml
> .codex/agents/team-auditor.toml
> .agents/skills/blueprint-audit/SKILL.md
> .agents/skills/engineering-quality/SKILL.md
> .agents/skills/independent-verification/SKILL.md
> .agents/skills/living-documentation/SKILL.md
> .agents/skills/security-privacy-review/SKILL.md
> .agents/skills/team-governance/SKILL.md
> docs/KNOWLEDGE-INDEX.md
> team-manifest.json
> ```
>
> **Existing file to skip** `.gitignore`

