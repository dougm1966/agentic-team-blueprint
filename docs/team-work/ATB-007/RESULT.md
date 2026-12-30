# ATB-007 result

Task: bring the Auditor role and the different-model rule onto `main` without a mandatory launcher, then answer the independent [review](REVIEW.md) its [recheck](REVIEW-2.md), the [third check](REVIEW-3.md), the [fourth](REVIEW-4.md), the [fifth](REVIEW-5.md) and the [sixth](REVIEW-6.md).

Built by the Claude lead directly. No helper was started. The owner approved the task in the lead's session on 2026-12-30.

## What changed

- A sixth role, the read-only Auditor, and the `blueprint-audit` skill.
- The verifier uses a different provider's app from the builder, and the Auditor a different provider's app from the lead. The launcher enforces both for jobs it starts.
- A project with one app, or a two-app project whose other app is out of usage (`SINGLE-APP FALLBACK: ON`, launcher flag `--fallback usage`), checks with the same provider in a fresh session on a different model. The report is labelled "not cross-model" and the launcher records the reason. Security work stays on the security app.
- The launcher is optional and off by default (`LAUNCHER: OFF` in the team guide). Launcher steps in the roles, skills and team documents apply only when it is on.
- `scripts/setup.py` sets up, updates and checks a project from the Blueprint folder. Setup and the checks write nothing outside the project. Applying an update writes one small guard file under `~/.agentic-team/records/`; an earlier version of this record wrongly said nothing was written there.
- A five-role project keeps working. The Auditor files and routing row are needed only for an Auditor job.
- A test fails when a term from a local, ignored list appears in a tracked file.

## Review findings and answers

| Finding | Answer |
|---|---|
| Critical: launcher still required by the instructions | Fixed. Switch added, instructions made conditional, setup moved to `setup.py`, test added that every launcher step in the shipped instructions is conditional |
| High: five-role projects break | Fixed in `check-installed.py` and `job.py`; test added; upgrade steps in [adoption](../../ADOPTION.md#update-an-installed-project) |
| High: model rule also covered the security reviewer | Fixed; test added |
| Medium: Auditor missing from guide tables, onboarding audit and required skills | Fixed; an Auditor job always loads `blueprint-audit` |

## Recheck findings and answers

| Finding | Answer |
|---|---|
| High: another provider not enforced | Fixed in the rules and in `job.py`; refusal tests added for the same provider with different models |
| High: launcher-off contradictions | Fixed in onboarding, the installed check and its message; [a job by hand](../../GUIDE.md#a-job-by-hand) added; a test scans every shipped file |
| Medium: Auditor upgrade omitted the guide's hash | Fixed in [adoption](../../ADOPTION.md#update-an-installed-project); the upgrade test follows those steps |
| Medium: tests weakened or incomplete | Launcher-on upgrade order test restored beside the launcher-off one; upgrade test starts from the files of commit `fb1fa4e` |

## Third check findings and answers

| Finding | Answer |
|---|---|
| High: a saved same-provider check counted without permission | The owner then decided that a one-app project always works this way, so the single-app route no longer needs the fallback. A saved same-provider check on a blended route counts only with a saved out-of-usage reason and the fallback saved as on; tested directly |
| High: the by-hand example | Rewritten in the order AGENTS.md requires, with acceptance tests, review, documents before the check, and how models are named while a table row is unset |
| Medium: no warning for existing projects | Upgrade note added to adoption and the changelog. No setting needs changing |
| Medium: wording scan missed three sentences | Scan now separates conditional wording from a requirement; the three sentences are test cases |

## Newcomer walkthrough

An agent that had not seen this work followed the README, setup and "A job by hand" on a throwaway project. Setup and both checks ran first time with no launcher. It reported 6 places it was stopped, 11 guesses and 6 contradictions. Answered: setup preconditions and hash steps, the drift message, the project notice file, a warning when the Blueprint folder is not a clean commit, and a by-hand job that names every file, prompt and command.
A second fresh agent then did the whole path from an empty folder after the fourth review's fixes. Setup and one job completed with every command exiting as expected. It reported 3 instructions it could not follow literally, 9 guesses and 4 contradictions with role files and the brief template; all are answered in the setup steps and the by-hand job. The path was not walked a third time. Commands were run in Git Bash, not PowerShell.

## Fourth check findings and answers

| Finding | Answer |
|---|---|
| High: a verifier inherited the builder's out-of-usage reason | Fixed: the reviewer's own record must hold the reason and the ON setting; test added for the fallback switched off between build and check |
| High: eight gaps in the by-hand job | Fixed, then walked again by a fresh agent |
| Medium: backup models | By hand whenever a backup model differs from the role file; the launcher refuses a placeholder model |
| Medium: one-app project and security review | Team guide says what can finish and what waits |
| Medium: older rules after an upgrade | Merge checklist in adoption; the upgrade test applies it |
| Medium: wording scan | Judges each sentence; mixed-sentence case added |
| Low: owner's first name, stale records, trailing spaces | Fixed |

## Fifth check

The fifth check passed the code and asked for changes to instructions only: a clear review and a passing verification before finishing, security work verified on the security app, protected tests the builder may run but not edit, staging only the task's files, the fallback named as an exception, and two misleading lines. All are answered in the by-hand job, the brief template and the team guide. The by-hand job was not walked again after these edits.

The sixth check found five of those seven fixed and asked for five small corrections, applied as written: the out-of-usage exception on the ordinary-build rule, the fallback setting in the by-hand check step, the bug-fix evidence file for the test writer, an evidence diff limited to the task's files with a final look before committing, and the two stop points in the repair loop.

## Not done or not checked

- "A stronger model than the builder's" is a written rule. The launcher can only check that the two models differ.
- With the launcher off, nothing records which reason applied except the brief and the report.
- The upgrade test needs commit `fb1fa4e` in the checkout's history and skips without it. The CI checkout now fetches full history for it.

- Launcher-off work is a written process. No script checks that a fresh verifier on another provider's app really ran.
- The longer reference pages (trust model, installed checks, memory policy, validation) still describe launcher behavior in detail; each now applies only with the launcher on.
- Nothing was run on a live model. The setup test uses a throwaway Git folder.
- The banner image still draws five figures.

## Doc/skill fixes found

None.
