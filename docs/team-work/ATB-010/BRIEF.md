# ATB-010 — an automatic test gate for projects that use the Blueprint

Status: AUTHORIZED by the owner on 2026-12-31 ("a work order you should put into play"). Design first, then build.

Owner authorization and approval gates: local commits only. No push, no release. Nothing is changed in any real project or in any GitHub settings.

Coordinator / lead / route: the lead session coordinates. Architect first (read-only), then a test writer and a builder on Codex, then a fresh Claude reviewer.

Repository / branch / HEAD: `agentic-team-blueprint`, `main`, start from `4066f26` or later with a clean working tree. Never touch the `dispatch-gate` branch.

## Why

Today the Blueprint's own repository runs its tests on every push, but a project the Blueprint is installed in gets nothing like that. With the launcher off, everything in such a project is a written rule an assistant is trusted to follow. A test run on the project's hosting service, required before a change can merge, is enforcement that does not depend on any assistant.

## Goal

An owner who wants it can have this in their project: on every push and pull request, the hosting service runs the project's own tests, and a change whose tests fail cannot be merged into the main branch.

## Decisions already made

- Optional and off by default, like the launcher. Setup adds it only when the owner says yes.
- GitHub Actions only in this task. Say plainly that other hosts are not covered.
- The workflow runs the project's own test command, the one recorded in `docs/PROJECT-POLICY.md`. It does not need the Blueprint folder, the launcher or any secret.
- The workflow asks for read-only permission to the repository contents and nothing else.
- The assistant never changes GitHub settings. Making the check required before merging (branch protection) is a step the owner does; the documents give the owner the exact clicks.
- No coverage percentage, no fixed mix of test kinds. The gate runs whatever tests the project has.
- If the project has no test command yet, setup says the gate cannot be added until it does, and adds nothing.
- If the project already has a workflow that runs its tests, setup leaves it alone and says so.

## Part 1 — design (architect, read-only)

Read `scripts/job.py` (`init`, `blueprint_files`, the `--skill` and `--preview` options), `scripts/setup.py`, `scripts/check-installed.py`, `skills/blueprint-setup/SKILL.md`, `docs/ADOPTION.md`, `docs/PROJECT-POLICY.md`, `.github/workflows/checks.yml`.

Return as text, for the lead to save as `docs/team-work/ATB-010/DESIGN.md`, at most one page:
1. How setup adds the workflow file: a new option on `init`, or the assistant writes it from a template the Blueprint ships. Choose the one that adds the least code and keeps `--preview` exact.
2. Where the template lives and how the project's test command gets into it without the assistant inventing one.
3. How the workflow sets up the project's language and packages for the common cases, and what it does when it cannot tell. Prefer asking the owner over guessing.
4. Whether the installed check should mention the gate, and how, without failing projects that do not use it.
5. How an update treats a workflow file the owner has edited.
6. The risks: a workflow is code that runs on the owner's account. Say what the template must never do (use secrets, write permissions, run on untrusted forks' code with elevated rights, fetch and run remote scripts).
7. The list of files to change and the acceptance checks you would add to the ones below.

Stop and report if the design needs the launcher, a secret, or a change to `AGENTS.md` rule lines.

Part 2, the build, is at the end of this brief.

## Acceptance checks

| ID | Observable criterion | Evidence |
|---|---|---|
| A1 | Setup without the option creates no workflow file, and behaves exactly as today | test |
| A2 | With the option, `--preview` lists the workflow file and writes nothing; the real setup then creates exactly that file | test |
| A3 | The created workflow runs on push and pull request, runs the project's recorded test command, and requests only `contents: read` | test reading the file |
| A4 | With no test command recorded, nothing is created and the message says why | test |
| A5 | An existing workflow file at that path is skipped and reported, never overwritten | test |
| A6 | The setup skill offers the gate as one yes-or-no line among its questions, in plain words, and stays within its present length | reading |
| A7 | `docs/ADOPTION.md` tells the owner how to make the check required before merging, and says the assistant will not do that step | reading |
| A8 | README says what the gate enforces, that it is optional, GitHub only, and not yet tried on a real project | reading |
| A9 | Full suite passes in one run; sync, memory and private-term checks pass | command output |

## Boundaries that apply

- Plain words; no private project names, no owner's name, no absolute user paths.
- `README.md` and `docs/GUIDE.md` use CRLF; other files LF.
- Do not add rules the owner did not ask for. Do not change which launcher jobs are allowed.

## Review

A fresh Claude session reads this brief, the design, the result and the diff, runs the suite once, and follows the skill on a throwaway project with a real test command, checking that the workflow file it produces is valid and does only what A3 says. Running the workflow on GitHub needs a repository to push to, which needs the owner's yes; until then that part is reported as not checked.

## Part 2 — build, from the accepted design

Status: ON HOLD until the lead session starts it. The design is `DESIGN.md`. The lead accepted its first two recommendations: Python and npm-based Node.js only, and a second, separate approval after the test command is recorded. The third, a live trial on GitHub, waits for the owner's own yes.

Where the work lands: the worker does not commit. Version 0.2.0 stays as it is; this work is kept apart from it until 0.2.0 is published or the owner says otherwise. The lead decides how it is kept apart when it commits.

Worker role / tool / model: team-builder, Codex, the model the lead session names. Tests come first, from `TESTS-BRIEF.md`.

### What to build

1. `init --test-gate` in `scripts/job.py`, off by default, reached through `scripts/setup.py`. It uses init's existing file creation, preview, path safety and skip logic.
2. It creates one file, `.github/workflows/project-tests.yml`, with one job named `Project tests`, from a template kept in `scripts/job.py`.
3. The test command comes only from the test-command line of the project's `docs/PROJECT-POLICY.md`. Document that line's exact format in `docs/ADOPTION.md`. Never invent a command, a language version or a package manager.
4. Two supported cases, on a GitHub-hosted Linux runner: Python (with `requirements.txt` when present) and Node.js with an npm lockfile. Anything else: write nothing and say what the owner must decide.
5. The workflow file belongs to the project: it is not in `team-manifest.json`, and an update never changes or removes it.
6. The setup skill asks one more yes-or-no question in plain words, after its four. For a new project it finishes normal setup, records the approved policy, then previews the gate and asks a second yes. The skill stays at 113 lines or fewer; shorten existing wording to make room.
7. `docs/ADOPTION.md` gets a short section: what the gate does and does not do, how to add it, and the owner's own step to make the check required before merging. README gets one row in its enforcement table and one limit.

### Allowed writes

`scripts/job.py`, `tests/test_refusal_advice.py` (only if a new refusal is added), `skills/blueprint-setup/SKILL.md`, `docs/ADOPTION.md`, `README.md`, `CHANGELOG.md`, `docs/PROJECT-STATUS.md`, `docs/team-work/HANDOFF.md`, `docs/EXECUTION-CHECKLIST.md`.

Not allowed: `tests/test_setup.py` (run it, do not edit it), `scripts/check-installed.py`, `scripts/setup.py`, `AGENTS.md`, `canonical/`, `templates/`, `.github/` of this repository, `docs/private/`, `video/`.

### Commands

From the repository root; in PowerShell start with `Set-Location` to it. Set `AGENTIC_TEAM_HOME` to a scratch folder for manual trials. No network.

- `python -I -S -B scripts/sync-team.py --check`
- `python -B scripts/check-memory.py --root .`
- Full suite, one run, not split, with the `claude` and `codex` programs removed from `PATH`: `python -B -m unittest discover -s tests`

### Added acceptance checks

| ID | Observable criterion | Evidence |
|---|---|---|
| B1 | A test command that is empty, spans more than one line, or contains `${{` is refused; nothing is written and the message says why | test |
| B2 | The command appears in the workflow exactly as recorded, as an indented literal block, for commands containing quotes, `&&`, `#` and `:` | test |
| B3 | A Python project gets a Python setup step and, only when `requirements.txt` exists, an install step. A Node.js project with `package-lock.json` gets a Node setup step and `npm ci` | test |
| B4 | A project that is neither, or has both, or has a Node project without an npm lockfile: nothing is written and the message names the decision the owner must make | test |
| B5 | A different existing workflow that already runs the recorded test command is reported and nothing is written | test |
| B6 | Running `init --test-gate` a second time reports the file as existing and changes nothing | test |
| B7 | After `update`, an owner-edited `project-tests.yml` is byte-identical and is not listed in the manifest | test |
| B8 | The workflow contains none of: `secrets.`, `pull_request_target`, a `permissions` entry other than `contents: read`, `curl` or `wget` piped to a shell. It sets `persist-credentials: false` on checkout and a job timeout | test reading the file |
| B9 | `check-installed` prints the same result for a project with and without the workflow | test |

### GitHub facts not confirmed offline

Mark each of these in the result as confirmed or not, and write the owner-facing text so it does not depend on an unconfirmed one:

- The current major versions of the checkout, Python-setup and Node-setup actions. Use the versions this repository's own `.github/workflows/checks.yml` already uses where it has them; mark any other as unconfirmed.
- Whether the owner's GitHub plan allows required checks on a private repository.
- The exact menu names for making a check required. Describe the step in general words ("in the repository's settings, under branch rules, require the check named Project tests") and say the names may differ.
- Whether the required check is matched by job name or by workflow name.
- That a failing run actually blocks a merge. Not shown until a live trial.

The README and `docs/ADOPTION.md` must say the gate has not been run on GitHub yet.

### Boundaries and stop conditions

As in the first part of this brief. Also stop and report if a check in `tests/test_setup.py` seems wrong, if the design cannot be followed without a file outside the allowed list, or if the same failure comes back three times.

### Return

As text, for the lead to save as `docs/team-work/ATB-010/RESULT.md`: a dated line naming this brief, what changed per check, every command with its result, each GitHub fact marked confirmed or not, anything not done or not checked.
