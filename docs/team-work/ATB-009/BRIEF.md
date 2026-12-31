# ATB-009 — a shorter first reply from the setup skill, and a quieter open-models message

Status: DRAFT, on hold until the lead session sends the role-loading result. Written 2026-12-30.

Owner authorization and approval gates: local commits only. No push, no release, no launcher install, nothing written under the real user account.

Coordinator / lead / route: the lead session coordinates. Builder on Codex, then a fresh Claude reviewer.

Repository / branch / HEAD: `agentic-team-blueprint`, `main`, start from `6d582b6` or later with a clean working tree. Never touch the `dispatch-gate` branch.

Worker role / tool / model: team-builder, Codex, the model the lead session names.

## Why

The skill was run for real in the Codex app on a small existing project. It worked, but four things would trouble an owner who is not a programmer.

## Goal

1. The skill's first reply to the owner is short: the questions first, in plain words; the file list after them.
2. The owner can accept one recommended set of models with a plain "yes".
3. One round of questions is enough to finish `docs/PROJECT-POLICY.md`.
4. The installed check stops reporting unused role files as open on a one-app project.

## Read first

`skills/blueprint-setup/SKILL.md`, `docs/PROJECT-POLICY.md`, `docs/ADOPTION.md` (steps 4 to 6 and "Model choices"), `docs/INSTALLED-CHECK.md`, `docs/team-work/ATB-008/REVIEW.md`, and `model_question`, `routing_rows` and `role_info` in `scripts/check-installed.py`.

## Allowed writes

`skills/blueprint-setup/SKILL.md`, `scripts/check-installed.py`, `docs/ADOPTION.md`, `docs/INSTALLED-CHECK.md`, `CHANGELOG.md`, `docs/PROJECT-STATUS.md`, `docs/team-work/HANDOFF.md`, `docs/EXECUTION-CHECKLIST.md`.

Not allowed: `tests/` (written by the separate job in `TESTS-BRIEF.md`; run them, do not edit them), `scripts/job.py`, `AGENTS.md`, `canonical/`, `templates/`, `docs/private/`, `video/`.

## Commands

From the repository root. In PowerShell start with `Set-Location` to it.

- `python -I -S -B scripts/sync-team.py --check`
- `python -B scripts/check-memory.py --root .`
- Full suite, one run, not split into parallel processes, with the `claude` and `codex` programs removed from `PATH`: `python -B -m unittest discover -s tests`
- Set `AGENTIC_TEAM_HOME` to a scratch folder for any manual trial.

## Acceptance checks

| ID | Observable criterion | Evidence |
|---|---|---|
| A1 | On a project whose model table names only one app for every role, with that app's role files filled in and the other app's files still holding the placeholder, `check-installed` prints PASS and no `OPEN:` line. It may print one plain line saying the other app's role files are not used here | test |
| A2 | When a role's row in the model table is unset, or a role file of an app the table does name still holds the placeholder, the `OPEN:` line appears as today and names that role | test |
| A3 | On a freshly set up project where nothing is chosen yet, the `OPEN:` line appears as today | test |
| A4 | Skill step 3 tells the assistant to open with the questions in plain words, and to give the audit summary in at most three plain sentences; no tables, hashes or per-folder counts in that first reply. The exact file list from the preview comes after the questions, with the request for approval | reading |
| A5 | Skill step 3 offers one named recommended model set that a plain "yes" accepts. The assistant proposes real model names from what the owner's app offers; it does not ask the owner for exact model IDs. The rules already in "Model choices" still hold | reading |
| A6 | Skill step 3 asks, together with the other questions, for what `docs/PROJECT-POLICY.md` still needs, in plain words, offering a sensible answer for each line the project itself answers (stack, test command). Step 5.3 then fills the file, and the status changes once the owner confirms it is complete; it says where that confirmation is written (the "Owner decisions" line of the policy file, with the date) | reading |
| A7 | The skill is not longer than it is today (113 lines at `6d582b6`). Detail goes in `docs/ADOPTION.md` | line count |
| A8 | `docs/INSTALLED-CHECK.md` and the skill's step 7 describe the new message the same way | reading |
| A9 | Full suite passes in one run; sync, memory and private-term checks pass | command output |

## Boundaries that apply

- A1 changes only what `model_question` reports. An app counts as used when the model table names it for at least one role. Do not change which launcher jobs are allowed.
- No new refusal. If one seems needed, stop and report.
- Keep "look first, change nothing until the owner says yes" and the separate yes for each merge exactly as they are.
- Plain words. No private project names, no owner's name, no absolute user paths, no mention of other tools the owner uses.
- `README.md` and `docs/GUIDE.md` use CRLF and are not in scope; every file in scope uses LF.

## Stop conditions

Stop and report if: a check seems wrong; a change needs a file outside the allowed list; a test seems wrong (do not edit it); the suite fails for a reason you cannot explain; the same failure comes back three times.

## Return

As text, for the lead to save as `docs/team-work/ATB-009/RESULT.md`: a dated line naming this brief, what changed per check, every command run with its result, anything not done or not checked. Do not commit.

## Review

A fresh Claude session reads this brief, the result and the diff, runs the suite once without splitting it, and follows the skill on one throwaway project as a Codex-only owner who answers "yes" to the recommended models.
