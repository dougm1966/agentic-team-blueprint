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

## Part 2 — build (after the lead accepts the design)

The lead writes `TESTS-BRIEF.md` and the build section of this brief from the accepted design, with the allowed files it names. Tests are written first by a separate job.

## Acceptance checks the design must keep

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
