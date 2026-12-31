# ATB-011 — updating an older installation without hand-typed hashes

Status: PROPOSED. Starts when the lead session hands it to a worker. Written 2026-12-31.

Owner authorization and approval gates: local commits only. No push, no release, no launcher install. Version 0.2.0 is not to be published until this passes.

Coordinator / lead / route: the lead session coordinates. Test writer and builder on Codex, then a fresh Claude reviewer.

Repository / branch / HEAD: `agentic-team-blueprint`, `main`, start from `d8cefc7` or later. Uncommitted ATB-010 files may be present under `docs/team-work/ATB-010/`; leave them alone. Never touch the `dispatch-gate` branch.

## Why

The first update of a real project to this version passed its checks in the end, but only after work an owner who is not a programmer could not do. Seven faults were reported. Each was checked against the code before this brief was written; the result is beside it.

| # | Fault | Checked |
|---|---|---|
| 1 | `update` stops when a required skill file is not in the manifest and says to run `init`. `init` then adds the missing files but keeps the existing manifest, so every added file's hash has to be typed in by hand before the update preview works. Seventeen files in the reported case | Confirmed in `apply_update` and `init` in `scripts/job.py` |
| 2 | Applying an update writes a guard file under the user account's `.agentic-team/records` folder even with the launcher off. The documents say so; the preview's own output does not | Confirmed. `update` takes the job lock whenever `docs/team-work` exists |
| 3 | A role file left unset on purpose in an app the model table uses for other roles prints `OPEN` on every check. There is no way to say it is unused on purpose | Confirmed in `model_question` in `scripts/check-installed.py` |
| 4 | The architect role text lists security among what it advises on. A project whose security app is the other app edits that line, and the edited file is then a hand merge on every update | Text confirmed in `canonical/roles.json`. That it recurs on every update is as reported, not reproduced |
| 5 | The skill says to confirm each app loads its roles but not that this needs a fresh session | Confirmed in `skills/blueprint-setup/SKILL.md` |
| 6 | An `ACTIVE ROUTE` value that is not `blended`, `single-app` or `UNSET` is not flagged by the installed check | Confirmed: `scripts/check-installed.py` does not read that line |
| 7 | Missing `.gitignore` lines are only a warning; nothing offers to add them | Confirmed in `init_warnings` |

## Goal

An owner can take a project installed with an older version to this one with the documented commands and plain yes answers. No hash is typed or pasted by a person or an assistant at any point of the update.

## Main proof

A copy of a project installed with an older version is updated from start to finish by the documented path:

1. Preview: lists everything that will be created, updated, recorded and left for a hand merge, and everything written outside the project. Writes nothing.
2. Apply.
3. `check-installed` prints PASS.

No step edits `team-manifest.json` by hand. Two fixtures, both built inside the tests from this repository's own history with `git archive`, as `tests/test_setup.py` already does for the released version:

- A: a project installed by version 0.1.0's own `init`, untouched.
- B: the same, made to look like an older installation: the Claude copies of the two required skill files and their manifest entries removed, and the other files the lead session lists removed from both the project and the manifest. The lead supplies that list as file paths only, with no project name.

## What to build

1. **Update adopts what is missing (fault 1).** When a file the Blueprint ships and this project needs is absent from the manifest:
   - absent from the project too: the update creates it from the shipped copy and records its hash;
   - present and byte-identical to the shipped copy: the update records its hash;
   - present and different: it is listed for a hand merge, exactly as edited files are today, and nothing is overwritten.
   The preview lists each case before anything is written. The message that told the owner to run `init` and add hashes goes. `init` on a project that already has a manifest records the files it creates, so it never leaves unrecorded files behind. Which optional skills an older project gets is decided as today: only those already in its manifest.
2. **The preview says what applying will write outside the project (fault 2).** One plain line naming the lock file and the records location it would use, including an override, or saying that nothing is written outside. If the outside write can be avoided safely when the project has no job records, prefer that and say so in the result.
3. **Unused on purpose (fault 3).** The installed check reports `OPEN` for a role file only when the model table names that app for that role (the team-builder file counts for both builder rows). A placeholder in a file the table does not use for that role is listed in one plain line as not used by the model table, and is not `OPEN`. An unset or unreadable table still checks everything, as today. State in `docs/INSTALLED-CHECK.md` that such a role cannot take over under the out-of-usage fallback until it has a model.
4. **Architect text (fault 4).** Smallest change to `canonical/roles.json` that lets a project keep the shipped text whichever app is its security app, for example "security design, when this app is the project's security app". Regenerate templates with `sync-team.py --write`. Do not change what any role may do. If no wording does this without changing a rule, stop and report.
5. **Fresh session (fault 5).** One clause in the skill and in `docs/ADOPTION.md`: role loading is confirmed in a new session of each app, because a running session does not pick up new role files.
6. **Route value (fault 6).** The installed check fails with a plain message when `ACTIVE ROUTE` is anything but `blended`, `single-app` or `UNSET`.
7. **`.gitignore` lines (fault 7).** The skill lists the missing lines among the merges it proposes and adds them on the owner's yes. Setup still never edits an existing `.gitignore` by itself.

## Allowed writes

`scripts/job.py`, `scripts/check-installed.py`, `tests/test_refusal_advice.py` (only for a new or removed refusal), `canonical/roles.json`, `templates/**` only through `sync-team.py --write`, `skills/blueprint-setup/SKILL.md`, `docs/ADOPTION.md`, `docs/INSTALLED-CHECK.md`, `docs/GUIDE.md`, `README.md`, `CHANGELOG.md`, `docs/PROJECT-STATUS.md`, `docs/team-work/HANDOFF.md`, `docs/EXECUTION-CHECKLIST.md`.

Not allowed: `tests/test_setup.py`, `tests/test_installed.py` (written by the separate job; run them, do not edit them), `AGENTS.md`, `canonical/skills/`, `docs/team-work/ATB-010/`, `docs/private/`, `video/`.

## Commands

From the repository root; in PowerShell start with `Set-Location` to it. `AGENTIC_TEAM_HOME` on a scratch folder. No network.

- `python -I -S -B scripts/sync-team.py --check`
- `python -B scripts/check-memory.py --root .`
- Full suite, one run, not split, with the `claude` and `codex` programs removed from `PATH`: `python -B -m unittest discover -s tests`

## Acceptance checks

| ID | Observable criterion | Evidence |
|---|---|---|
| A1 | Fixture A: preview, apply, installed check PASS, with no edit to the manifest by the test | test |
| A2 | Fixture B: the same. The preview names every file it will create and every hash it will record; applying creates exactly those | test |
| A3 | Fixture B with one of the missing files present but edited: it is listed for a hand merge, is byte-identical afterwards, and the rest of the update still completes | test |
| A4 | A preview writes nothing in the project or under `AGENTIC_TEAM_HOME`, and its output names what applying would write outside the project | test |
| A5 | `init` on a project that already has a manifest records every file it creates; the installed check passes straight after with no hand edit | test |
| A6 | Two-app model table, security reviewer and auditor rows on Claude, Codex files for those two roles on the placeholder: PASS, no `OPEN`, one plain line naming them as not used by the table | test |
| A7 | The table names Codex for a role and that Codex file holds the placeholder: `OPEN` naming the role. A table with an unset row: `OPEN` as today | test |
| A8 | `ACTIVE ROUTE: both` fails the installed check with a message naming the allowed values; `blended`, `single-app` and `UNSET` do not | test |
| A9 | The older-installation refusals still hold: an interrupted update (`pending`) is finished or refused as today, and a missing or unreadable manifest is not treated as an update | test |
| A10 | The skill's update step needs no hash from anyone, says role loading needs a fresh session, and offers the `.gitignore` lines; the skill is 113 lines or fewer | reading |
| A11 | Templates match after the architect wording change; no role gains or loses a permission | `sync-team.py --check`, diff |
| A12 | Full suite passes in one run; memory and private-term checks pass | command output |

## Boundaries that apply

- Nothing the owner edited is ever overwritten. A file is created or recorded without asking only when it is byte-identical to what the Blueprint ships.
- The launcher stays optional and off by default. Do not change which launcher jobs are allowed.
- Every new or removed `raise` in `scripts/job.py` needs its row in `tests/test_refusal_advice.py`.
- `README.md` and `docs/GUIDE.md` use CRLF; other files LF.
- Plain words. No private project names, no owner's name, no absolute user paths, in files, tests or fixtures.

## Stop conditions

Stop and report if: a fault cannot be reproduced; the fix would overwrite an edited file; a test seems wrong (do not edit it); a file outside the allowed list is needed; the same failure comes back three times.

## Return

As text, for the lead to save as `docs/team-work/ATB-011/RESULT.md`: a dated line naming this brief, what changed per fault and per check, every command with its result, anything not done or not checked. Do not commit.

## Review

A fresh Claude session reads this brief, the result and the diff, runs the suite once, and itself updates a scratch copy built like fixture B by following only the skill's update step, noting every point where it had to type or paste a hash. After it passes, the lead repeats the real update that found these faults.
