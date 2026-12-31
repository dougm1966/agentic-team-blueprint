# Changelog

Versions follow MAJOR.MINOR.PATCH. While the version starts with 0, any release may change how the Blueprint works. Read the notes before updating a project.

## 0.2.0 (2026-12-31)

### What changed

- Updates can fill gaps in older installations, record matching files and list edited copies for a hand merge. The preview names lock locations and reports when no outside write is needed. Running `init` again records the files it creates in the existing manifest.
- The installed check validates `ACTIVE ROUTE` and uses each role's own row to identify unused placeholders. Architect guidance now names the security app for security design.
- The setup skill asks up to four questions, offers a team and a complete policy for approval, and summarizes the migration report. It proposes missing `.gitignore` lines for separate approval and checks role loading in fresh sessions.
- `setup.py init --preview` lists exact additions, skips, optional skills, manifest handling and setup warnings without writing files. The setup skill and guides now cover separate merge approvals, approved revisions, recovery, model choices and readiness checks for one or two apps.
- The job launcher is optional and off by default. A project turns it on with `LAUNCHER: ON` in its team guide. Setup, update and checks run from the Blueprint folder with `scripts/setup.py`. Setup and the checks write nothing outside the project. Applying an update uses a project lock and, when the project has job records or an outside records folder, a guard there. See [update paths](docs/ADOPTION.md#update-an-installed-project) for overrides.
- Added a sixth role, a read-only Auditor, and the `blueprint-audit` skill. It checks whether the team is following the rules and reports to the owner and lead together. Existing five-role projects keep working; they need the two Auditor files, the skill and an Auditor routing row only to run an Auditor job.
- For ordinary blended work one provider checks the other: the verifier uses a different provider's app from the builder, and the Auditor a different provider's app from the lead. A project with one app (`ACTIVE ROUTE: single-app`) keeps working as before. A two-app project whose other app is out of usage may carry on with the remaining app when `SINGLE-APP FALLBACK` is `ON`: add `--fallback usage` to launcher jobs. Such checks use a stronger model than the builder's and are labelled "not cross-model"; the launcher records the reason with the job. Security work uses the owner-approved security app for the builder, reviewer and verifier.
- Upgrade note: no setting needs changing. On a blended route the launcher now refuses an Auditor on the lead's app, and still refuses a verifier on the builder's app, unless `--fallback usage` applies.
- Added a test that fails when a term from a local, ignored list of private names appears in a tracked file. It runs only where that list exists.
- The launcher reruns a Claude Code job's `Check:` commands itself after the job returns. A check that fails, or that the launcher cannot start, fails the job whatever its report says. Codex jobs are not covered yet. Tested with a stand-in, not on a live job.

### Known limits

- Not yet used on a real project from a clean start. One real project was updated from an older installation; that update found the faults fixed in this version and was not repeated afterwards.
- The setup skill is a draft. It ran once in the Codex app on a practice project. Role loading was shown in Codex only, not in Claude Code.
- With the launcher off, the team's process is written rules an assistant follows. Nothing enforces them, and "use a stronger model" cannot be checked.
- One launcher test failed once in three full runs while the computer was busy, and passed otherwise. The cause is not known.
- Launcher jobs in Codex have not been verified on a real project.
- Every project gets the same six roles. A team designed for the project is planned and not built.
- Tested on Windows only.

## 0.1.0 (2026-12-28)

First numbered release.

### What is in it

- Five roles (manager, architect, builder, security reviewer, verifier) and eight skills, written once and generated for Claude Code and Codex.
- A job launcher that starts each helper with limited access, compares the project before and after, and refuses to finish a job that was not independently checked.
- A small-tasks fast lane: the lead makes a small, low-risk change and one fresh checker checks it.
- A six-step learning loop, and a loops page that lists every repeating loop with its trigger, owner, gate and stop condition.
- Testing rules: test what users can observe, choose tests by risk, never weaken a test to pass. For risky work a separate job writes the acceptance tests.
- A security app setting. It ships as Claude and can be changed.
- Claude jobs cannot read `.env` files.
- A read-only audit of an existing project, with a scorecard and a statement of what it was allowed to read.
- An optional repository-care skill.
- Automatic checks on every push.

### Known limits

- Written rules are instructions, not locks.
- Test results in a report are what the assistant says it ran. The launcher does not rerun them yet.
- Launcher jobs in Codex have not been verified on a real project.
- Every project gets the same team. A team designed for the project is planned and not built.
- Tested on Windows only.
