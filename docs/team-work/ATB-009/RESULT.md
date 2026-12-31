# ATB-009 builder result

Received 2026-12-30, team-builder: `docs/team-work/ATB-009/BRIEF.md` and the owner’s instruction to use the model table to identify apps in use.

**Builder checks passed.** The full suite ran once in one process. Of 279 tests, 278 passed and one skipped. Fresh Claude review and the Codex-only setup trial remain pending. Nothing was staged or committed. No network was used.

## Acceptance checks

| Check | Result |
|---|---|
| A1 | Passed for Codex-only and Claude-only projects. `model_question` now ignores placeholders in an app’s role files unless the model table names that app for at least one role. |
| A2 | Passed. An unset row or a placeholder in an app in use still produces `OPEN:` and names the role. |
| A3 | Passed. Fresh setup still asks for model choices. |
| A4 | Verified by reading. Step 3 puts questions first, limits the audit to three plain sentences, then gives the exact preview list and asks for approval. It excludes tables, hashes and per-folder counts. |
| A5 | Verified by reading. One named “Recommended team” uses available model names. A plain “yes” accepts the set. The assistant looks up IDs. The existing “Model choices” section and separate merge approvals match the starting revision. |
| A6 | Verified by reading. One round covers the policy, with proposed answers from the project. Step 5.3 records dated confirmation on “Owner decisions and unresolved questions” before changing `UNCONFIGURED` to `CONFIGURED`. |
| A7 | Passed. The skill is 111 lines, down from 113. |
| A8 | Passed. The skill’s step 7 and both guides use identical wording for the model message. |
| A9 | Passed. Full suite, template sync, memory and private-term checks passed. Native Claude discovery skipped because the CLI was removed from `PATH`. |

## Files and handoff

Changed only `scripts/check-installed.py`, `skills/blueprint-setup/SKILL.md`, `docs/ADOPTION.md`, `docs/INSTALLED-CHECK.md`, `CHANGELOG.md`, `docs/PROJECT-STATUS.md`, `docs/team-work/HANDOFF.md` and `docs/EXECUTION-CHECKLIST.md`. All eight retain LF endings. Launcher rules are unchanged.

The checkout started on `main` at `6d582b60283f936108cdea972ccd21c92804ce91`, 14 commits ahead of locally recorded `origin/main`. The test writer’s modified `tests/test_installed.py` and untracked ATB-009 brief, test brief and failure evidence were already present. The test file’s hash remained `ce4fec6af240dec4d96e684e0ee4c0e10ad19e23`. The saved evidence showed two failures before the fix, one for each single-app case.

The lead should save this result and keep ATB-009 open through review. The knowledge index has only its general row for task folders, not one for this task (corrected by the lead; the builder's text said it already pointed here). Native role loading, actual model availability, permissions and the first reply in a live setup remain unverified. This was the assigned Codex builder session. The exact session model was unavailable, and GPT-6 Luna was absent from the available model choices.

**Older wording outside scope** remains in `docs/ONBOARDING.md` step 3, `docs/EXISTING-PROJECT-AUDIT.md` line 84, `canonical/skills/existing-project-audit/SKILL.md` and its Codex template. These still ask for exact models by role. `README.md` line 69 still says the skill has never been tried on a real project. The checker’s existing `OPEN:` question also asks for exact models, as required by the existing regression test. The setup skill now tells the assistant to look up IDs itself.

## Command record

Every PowerShell group began with `Set-Location` to `<repo>`. Python 3.13.3 on Windows. Repeated commands are grouped below.

| Command | Result |
|---|---|
| `rg`, `Get-Content`, `Get-ChildItem`, `Select-String`, `Select-Object`, `Test-Path` | Read the brief, named sources, routing, policy, review, test evidence, skills, scripts and documentation. Located the older wording above. No `.planning` folder. |
| `git rev-parse --show-toplevel HEAD`, `git rev-parse HEAD`, `git remote get-url origin`, `git worktree list`, `git log -1`, `git rev-list --left-right --count origin/main...HEAD`, `git branch -r --contains HEAD` | Confirmed repository, origin, revision, one other worktree and 0 behind / 14 ahead. No local remote-tracking branch contained HEAD. |
| `git status --short --branch`, `git status --short --branch --untracked-files=all`, `git diff --cached --name-only`, `git diff --name-only`, `git diff --stat`, `git diff -- <paths>`, `git diff --check`, `git ls-files --eol <paths>`, `git hash-object tests/test_installed.py` | Confirmed initial and final scope, empty index, clean whitespace, LF endings and unchanged test hash. Git warned that the global ignore file was inaccessible. |
| `python --version`, `Get-Command`, `Split-Path`, `Where-Object`, `Join-Path` | Confirmed Python and Git. Removed CLI directories from the suite process’s `PATH` and confirmed neither `claude` nor `codex` resolved. Used scratch paths for temporary files, `AGENTIC_TEAM_HOME` and `CODEX_HOME`. Cleared `AGENTIC_TEAM_LEDGER` for the run. |
| `python -B -m unittest discover -s tests -p test_installed.py -v` | 8 passed in 4.932s. |
| `python -B -m unittest discover -s tests` | 279 tests in 864.873s. `OK (skipped=1)`. |
| `python -I -S -B scripts/sync-team.py --check` | PASS. 30 templates match canonical sources. |
| `python -B scripts/check-memory.py --root .` | PASS before and after the suite. |
| `python -B -m unittest discover -s tests -p test_private_terms.py -v` | 1 passed in 0.325s using the local private list. |
| `python -B -` with inline assertions and `git show` | Verified A4–A8, unchanged approval rules, unchanged model choices and matching message wording. |
| `Get-Process`, `Get-Date`, `Get-ChildItem -Directory -Filter "tmp*"`, `Measure-Object` | Confirmed progress during the long refusal checks and zero remaining scratch folders at the end. |

