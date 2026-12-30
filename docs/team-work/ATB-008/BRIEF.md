# ATB-008 — exact setup preview and the setup skill's remaining corrections

Status: PROPOSED. Starts when the lead session hands it to a worker. Written 2026-12-30.

Owner authorization and approval gates: local commits only. No push, no release, no launcher install, nothing written under the real user account. The owner decides on publishing.

Coordinator / lead / route: the lead session coordinates. Builder on Codex, then a fresh Claude reviewer on a different provider from the builder.

Repository / branch / HEAD: `agentic-team-blueprint`, `main`, start from `32e3085` or later with a clean working tree. Never touch the `dispatch-gate` branch.

Worker role / tool / model: team-builder, Codex, the model the lead session names.

## Goal

1. `init` gets `--preview`, so an owner sees the exact file list before saying yes.
2. The setup skill and the documents it relies on say the same thing everywhere, for Claude-only, Codex-only and two-app projects.

Source of the findings, with exact replacement wording: `docs/team-work/ATB-007/REVIEW-8.md`, items 1 to 9 and its three answers. Verify each finding against the files before changing anything; if one is wrong, say so in the result instead of applying it.

## Read first

`AGENTS.md`, `docs/team-work/README.md`, `skills/blueprint-setup/SKILL.md`, `docs/ADOPTION.md`, `docs/ONBOARDING.md`, `docs/INSTALLED-CHECK.md`, `scripts/setup.py`, `tests/test_setup.py`, and in `scripts/job.py`: `init`, `init_warnings`, `update`, `apply_update`, the argument parser.

## Allowed writes

`scripts/job.py`, `tests/test_refusal_advice.py` (only if a new refusal is added), `skills/blueprint-setup/SKILL.md`, `README.md`, `CHANGELOG.md`, `docs/ADOPTION.md`, `docs/ONBOARDING.md`, `docs/INSTALLED-CHECK.md`, `docs/GUIDE.md`, `docs/team-work/README.md`, `docs/PROJECT-STATUS.md`, `docs/team-work/HANDOFF.md`, `docs/EXECUTION-CHECKLIST.md`, and `templates/**` only through `sync-team.py --write`.

Not allowed: `tests/test_setup.py` (written by the separate job in `TESTS-BRIEF.md`; run it, do not edit it), `AGENTS.md` (its rule lines are checked word for word), `canonical/`, `docs/private/`, `video/`, any Git history rewrite.

## Commands

Run from the repository root. In PowerShell start with `Set-Location` to it.

- `python -I -S -B scripts/sync-team.py --check`
- `python -B scripts/check-memory.py --root .`
- Full suite, with the `claude` and `codex` programs removed from `PATH` for the run: `python -B -m unittest discover -s tests`
- Set `AGENTIC_TEAM_HOME` to a scratch folder for any manual trial of `setup.py`.

## Acceptance checks

| ID | Observable criterion | Evidence |
|---|---|---|
| A1 | `setup.py init --root . --preview` on an empty Git project prints every file it would create, the manifest it would create, and a line saying nothing was written; the project and `AGENTIC_TEAM_HOME` are unchanged afterwards | test |
| A2 | With `--skill NAME`, the preview lists that skill's two files and names the skill | test |
| A3 | On a project that already has `AGENTS.md` and `.gitignore`, the preview lists them as existing files that will be skipped, and says an existing `AGENTS.md` needs the team rules merged by hand | test |
| A4 | The preview prints the same warnings `init` prints (`init_warnings`), and the list it prints equals what a following real `init` creates and skips | test |
| A5 | `--preview` on a project that already has `team-manifest.json` refuses or reports as `init` does today, and writes nothing | test |
| A6 | Skill step 4 uses the preview for the exact list; the file-group paragraph goes | reading |
| A7 | REVIEW-8 items 1 to 9 applied. Keep the skill short: where an item needs more than two sentences, put the detail in `docs/ADOPTION.md` and point to it from the skill | reading |
| A8 | Each changed rule reads the same everywhere it appears. Search the whole repository (not `docs/team-work/ATB-*`, which are records) for the old wording of: Claude required for security, "a commit is enough", "one yes", "other provider's app from Builder/Manager" in the model table | `git grep` output in the result |
| A9 | Model table reasons in `docs/team-work/README.md`: Verifier "independent acceptance following the active route", Auditor "independent evidence check following the active route" | reading |
| A10 | README install note names `~/.agents/skills/` for Codex and says it was confirmed on one Windows PC only | reading |
| A11 | Guide script count and folder map include `setup.py`; status and handoff state the real number of local commits | reading |
| A12 | Full suite passes; sync and memory checks pass; `tests/test_private_terms.py` passes | command output |

## Boundaries that apply

- The launcher stays optional and off by default. `--preview` must work with nothing installed on the user account, through `scripts/setup.py`.
- Reuse the path calculation `init` already does; do not add a second copy of it. Aim for the 40 to 80 lines the reviewer estimated.
- Item 3: the shipped default stays `SECURITY APP: Claude`. Only the wording that demands Claude regardless of that setting changes.
- Item 4 is a statement of how the files already work (one `team-builder` file per app); change no code for it.
- `README.md` and `docs/GUIDE.md` use CRLF line endings; every other file uses LF. Keep each file's endings.
- No private project names, no owner's name, no mention of other tools the owner uses, anywhere.
- Plain words; shorter is better. Do not add rules the review did not ask for.

## Stop conditions

Stop and report if: a finding looks wrong; a change would need a file outside the allowed list; a test in `tests/test_setup.py` seems wrong (do not edit it); the suite fails for a reason you cannot explain; the same failure comes back three times.

## Return

As text, for the lead to save as `docs/team-work/ATB-008/RESULT.md`: a dated line naming this brief, what was changed per check, every command run with its result, the `git grep` output for A8, anything not done or not checked. Do not commit; the lead commits locally after review.

## Review

A fresh Claude session reads this brief, the result and the diff, runs the suite itself, and follows the skill once on an empty throwaway project and once on one with its own `AGENTS.md`. After that the lead runs the skill in the Codex app on a throwaway project.
