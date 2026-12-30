# ATB-007 result

Task: bring the Auditor role and the different-model rule onto `main` without a mandatory launcher, then answer the independent [review](REVIEW.md).

Built by the Claude lead directly. No helper was started. The owner approved the task in the lead's session on 2026-12-30.

## What changed

- A sixth role, the read-only Auditor, and the `blueprint-audit` skill.
- The verifier uses a different model from the builder, and the Auditor a different model from the lead. The launcher enforces both for jobs it starts. The rule does not apply to the security reviewer.
- The launcher is optional and off by default (`LAUNCHER: OFF` in the team guide). Launcher steps in the roles, skills and team documents apply only when it is on.
- `scripts/setup.py` sets up, updates and checks a project from the Blueprint folder. Nothing is installed on the user account.
- A five-role project keeps working. The Auditor files and routing row are needed only for an Auditor job.
- A test fails when a term from a local, ignored list appears in a tracked file.

## Review findings and answers

| Finding | Answer |
|---|---|
| Critical: launcher still required by the instructions | Fixed. Switch added, instructions made conditional, setup moved to `setup.py`, test added that every launcher step in the shipped instructions is conditional |
| High: five-role projects break | Fixed in `check-installed.py` and `job.py`; test added; upgrade steps in [adoption](../../ADOPTION.md#update-an-installed-project) |
| High: model rule also covered the security reviewer | Fixed; test added |
| Medium: Auditor missing from guide tables, onboarding audit and required skills | Fixed; an Auditor job always loads `blueprint-audit` |

## Not done or not checked

- Launcher-off work is a written process. No script checks that a fresh verifier on a different model really ran.
- Init still copies the refusal notice `scripts/job.py` into a project. It names the launcher.
- The longer reference pages (trust model, installed checks, memory policy, validation) still describe launcher behavior in detail; each now applies only with the launcher on.
- Nothing was run on a live model. The setup test uses a throwaway Git folder.
- The banner image still draws five figures.

## Doc/skill fixes found

None.
