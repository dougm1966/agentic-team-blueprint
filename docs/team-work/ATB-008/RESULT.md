Received 2026-12-30, team-builder: `docs/team-work/ATB-008/BRIEF.md`, the uncommitted `init --preview` implementation and the corrected A4 fixture.

**Builder checks passed.** The final suite ran 276 tests with 275 passing and one expected skip. The work is uncommitted. Fresh review and setup trials remain pending.

## Acceptance results

| Check | Result |
|---|---|
| A1 | PASS. Preview listed every file and the manifest, reported that nothing was written and left the project and scratch launcher folder unchanged. |
| A2 | PASS. Preview named the selected skill and listed both files. |
| A3 | PASS. Preview listed existing `AGENTS.md` and `.gitignore` as skipped and explained the manual merge. |
| A4 | PASS. The corrected 51-line fixture triggered the warning. Preview and setup matched on file lists and warnings. Extra trials also passed with tighter limits and invalid memory settings. |
| A5 | PASS. Preview reported the existing manifest as skipped and preserved the installation. |
| A6 | PASS. Skill step 4 now runs `init --root . --preview` with the proposed skill options. Removed the approximate file-group paragraph. |
| A7 | PASS. Applied REVIEW-8 items 1–9. Added approved-revision checks, security routing, shared builder models, separate merge approvals, policy completion, recovery, backup paths and readiness checks. Detailed instructions are in `docs/ADOPTION.md`. |
| A8 | PASS. No old rule found in active instructions. The three matches below are dated decisions and a test fixture. |
| A9 | PASS. Both model-table reasons use the requested wording. |
| A10 | PASS. README names `~/.agents/skills/`, asks users to confirm discovery after reopening Codex and limits the folder confirmation to one Windows PC. |
| A11 | PASS. The guide lists seven scripts including `setup.py`. Status and handoff report 13 local commits ahead of the recorded `origin/main`. |
| A12 | PASS. Full suite, template synchronization, memory and private-terms checks passed. Native Claude discovery skipped because the CLI was removed from `PATH`. |

## Files and ownership

I reviewed the existing `scripts/job.py` change and `tests/test_setup.py` fixture. The preview reuses the setup file map and returns before writing or reading model defaults. The test writer’s `evidence/before-fix.txt` records five failures before `--preview` existed.

I changed `skills/blueprint-setup/SKILL.md`, `README.md`, `CHANGELOG.md`, `docs/ADOPTION.md`, `docs/ONBOARDING.md`, `docs/INSTALLED-CHECK.md`, `docs/GUIDE.md`, `docs/BLUEPRINT.md`, `docs/VALIDATION.md`, `docs/team-work/README.md`, `docs/PROJECT-STATUS.md`, `docs/team-work/HANDOFF.md` and `docs/EXECUTION-CHECKLIST.md`.

The only other working-tree changes were the supplied implementation, test fixture and evidence. The index was empty. No commits, network access or launcher installation. Claude remains the default security app and the launcher remains off.

## A8 repository search

```powershell
git grep -n -i -E -e 'a commit is enough|one yes|other provider.s app from (Builder|Manager) *\||Claude.only security|Claude Security builder|Security rows must name Claude|Security builder to Claude|fresh Claude (security|review|verifier)|separate Claude (verification|verifier)|both fresh Claude|review rows must name Claude|security work.{0,35}(requires?|must use|use|runs? on) Claude|Claude (is required|only|for every role) for security|--security yes.{0,40}separate Claude|setup has no preview' -- . ':(exclude)docs/team-work/ATB-*'
```

```text
docs/DECISIONS.md:16:- Owner approved: learning loop for skills and roles, single-app fallback (default ON) within the Claude-only security rule, skill loading for restricted roles, shared-skill pointers for Claude, and a shell for the Claude verifier.
docs/DECISIONS.md:66:- Owner approved: the app that does security work is a setting, `SECURITY APP` in the team guide, not a fixed rule. It ships as Claude because Codex flagged security reviews. This replaces the Claude-only security rule above. A guide without the line keeps Claude. The Blueprint should not depend on one vendor.
tests/test_refusal_advice.py:136:            ("Security builder to Claude", "Security builder | Claude", "Security builder | Codex"),
```

The broader search for Claude and security together found defaults, examples, approval instructions and the runtime fallback. `docs/LOOPS.md:30` expressly allows the owner’s fallback for the Auditor. The dated decisions and test fixture stayed intact.

## Command results

All PowerShell groups started with `Set-Location` to the repository root. Python was 3.13.3 on Windows. For the suite I used `Get-Command`, `Split-Path` and `Where-Object` to remove the CLI directories from the process `PATH`, confirmed neither CLI resolved, set temporary paths and `AGENTIC_TEAM_HOME` to scratch locations and cleared `AGENTIC_TEAM_LEDGER` for the run.

| Command | Result |
|---|---|
| `git rev-parse --show-toplevel HEAD`, `git remote -v`, `git worktree list`, `git merge-base --is-ancestor 32e3085 HEAD` | Expected repository, `main` at `bccdd3916c1095521f666699df7a5e773128868c`, approved baseline in history. One other worktree. |
| `git status -sb --untracked-files=all`, `git diff --cached --name-only`, `git diff --name-only`, `git diff --stat`, `git diff --numstat`, `git diff -- <paths>` | Supplied changes confirmed before editing. Final tree contained 15 modified files and the supplied evidence file. Nothing staged. Git warned that it could not read the user’s global ignore file. |
| `git log --oneline origin/main..HEAD`, `git rev-list --left-right --count origin/main...HEAD`, `git branch -r --contains fb1fa4e` | 13 local commits, zero behind. Release fixture available locally. |
| `Get-Content`, `Get-ChildItem`, `rg`, `Select-String`, `Select-Object`, `Group-Object`, `Measure-Object` | Read the brief, review, routing, policy, synchronization instructions, skills, guides, implementation, tests and evidence. Two guessed test paths were absent. A search during testing hit locked scratch folders. The final repeat found no active old wording. |
| `git ls-files scripts/`, `git ls-files --eol <changed paths>` | Seven scripts. README and guide retained CRLF. All other changed files retained LF. |
| `python -B -` with inline editing and inspection scripts | Applied the 13 authorized document edits. One edit batch stopped on a mismatched phrase before saving and succeeded after correction. Final assertions passed for preview order, recovery, routing, installation, counts, wording and whitespace. |
| `python -I -S -B <Blueprint folder>/scripts/setup.py init --root . --preview` and matching `init` in scratch folders | Three additional comparisons passed, including both line and byte warnings and invalid memory configuration. |
| `python -B -m unittest discover -s tests -p test_setup.py -v` | **14 passed** in 23.326s. |
| `python -B -m unittest discover -s tests -p test_jobs.py -k test_upgrade_guide -v` | Reproduced one failure. Restored the instruction to run the printed `init` command after preview and approval. **2 passed** on rerun. |
| `python -B -m unittest discover -s tests` | First run: 276 tests, one upgrade-guide failure and one skip. Final run: **276 tests in 1193.859s, OK (skipped=1)**. |
| `python -I -S -B scripts/sync-team.py --check` | `PASS: 30 templates match canonical sources.` |
| `python -B scripts/check-memory.py --root .` | `PASS: memory checks; review any capacity warnings.` |
| `python -B -m unittest discover -s tests -p test_private_terms.py -v` | **1 passed**, using the local private list. |
| `git diff --check`, `git -c core.whitespace=cr-at-eol diff --check` | Plain Git flagged required CRLF endings. The CRLF-aware check passed. Direct inspection found no trailing whitespace. |
| `Get-Process`, `Get-Date`, `Get-ChildItem -Directory -Filter "tmp*"` | Confirmed the long refusal checks were progressing. Final Git status showed no leftover test folders. |

## Handoff

The lead should save this result and retain the ATB-008 checklist entry through fresh Claude review and the two setup trials. The lead’s Codex trial follows. Native role loading, selected models, permissions and installed-project parity remain unverified. GPT-6 Luna was unavailable in the exposed model choices. This was the assigned Codex builder session.

After review, the lead needs to update status, handoff and the checklist with the outcome and actual commit count. The knowledge index already points to the affected guides and task records.

