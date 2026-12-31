# ATB-010 — Optional GitHub test gate

**Status — PROPOSED.** Architect review, 2026-12-31. Local revision `d8cefc7`. Read-only inspection completed. Nothing changed or committed.

## 1. How setup works

Add `--test-gate` to `init` in `scripts/job.py`. Keep it off by default. Use the existing file creation, preview, path safety and skip logic. `scripts/setup.py` already passes these options through.

The setup skill asks one additional yes-or-no question:

> Should GitHub run your tests automatically whenever someone submits a change?

Ask this after the initial four questions. Keep the skill within its current length by shortening existing wording.

**Important timing issue:** Setup currently records the approved project policy after `init`. For a new installation, finish normal setup first, record the approved test command, then preview and approve a second `init --test-gate` run. An existing project with a recorded command can use the option immediately.

## 2. Workflow and test command

Keep a small workflow template inside `scripts/job.py`, alongside the other generated files. This avoids another installation or packaging requirement.

Create `.github/workflows/project-tests.yml` with one consistently named job, `Project tests`.

- Run on every `push` and `pull_request`.
- Request only `contents: read`.
- Read one explicitly identified, owner-approved test command from the existing policy’s test-command field. Document its exact format in `docs/ADOPTION.md`.
- Insert the command as a properly indented YAML literal. Reject ambiguous, multiline or GitHub-expression-containing input.
- If the command is missing or unclear, explain why and stop before writing anything.

Inspect existing workflows first. If another already runs the project's tests, report it and leave it alone. Ask the owner when uncertain.

## 3. Language and dependencies

Start with two common cases using GitHub-hosted Linux runners.

| Project | Setup |
|---|---|
| Node.js with npm lockfile | `setup-node`, then `npm ci` |
| Python with requirements file | `setup-python`, then `python -m pip install -r requirements.txt` |

Use the project's recorded runtime version. Support projects with no external dependencies when confirmed. For unknown versions, conflicting package managers, unusual layouts or special operating-system requirements, ask the owner. Never invent commands or versions.

## 4. Ownership and protection

The workflow belongs to the project. Keep it outside the team manifest and automatic updater. Preserve owner edits permanently. Leave `check-installed` unchanged. It checks the team installation and cannot establish whether GitHub enforces anything.

Never use secrets, write permissions, elevated fork execution, `pull_request_target`, persistent checkout credentials or downloaded shell scripts. Set a job timeout.

**Limits:** Dependencies and tests execute code and can consume GitHub minutes. Passing tests cannot prove the software is correct. Someone able to weaken the tests, edit the workflow or bypass branch protection can defeat the gate. The workflow alone cannot prevent merging.

## 5. Files and verification

Change `scripts/job.py`, `skills/blueprint-setup/SKILL.md`, `docs/ADOPTION.md`, `README.md` and `tests/test_setup.py`. Preserve required line endings. No launcher, secret or `AGENTS.md` changes.

Keep A1–A9. Add tests for ambiguous commands, unsafe YAML input, unsupported environments, existing differently named test workflows, repeat setup, owner-edited workflow survival through updates, and unchanged installed-check results. Compare preview against actual output and validate generated YAML. Test both supported languages.

**GitHub facts unconfirmed offline:** Current action versions, runner availability, account-plan restrictions, exact branch-protection menu labels, required-check naming and actual merge blocking. Verify these before publishing exact owner instructions. The assistant must never change GitHub settings. Live execution remains unverified until an authorized trial.

## Owner decisions

1. **Which languages should the first version support?** Recommend Python and npm-based Node.js only.
2. **Should setup use a separate approval after recording the policy?** Recommend yes. It preserves accurate previews and prevents invented test commands.
3. **Should an approved practice repository be used for a live GitHub trial before release?** Recommend yes. Demonstrate both a successful test and a failed test that actually blocks merging.