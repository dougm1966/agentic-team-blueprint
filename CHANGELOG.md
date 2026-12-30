# Changelog

Versions follow MAJOR.MINOR.PATCH. While the version starts with 0, any release may change how the Blueprint works. Read the notes before updating a project.

## Unreleased

- The job launcher is now optional and off by default. A project turns it on with `LAUNCHER: ON` in its team guide. Setup, update and checks run from the Blueprint folder with `scripts/setup.py`; nothing is installed on the user account.
- Added a sixth role, a read-only Auditor, and the `blueprint-audit` skill. It checks whether the team is following the rules and reports to the owner and lead together. Existing five-role projects keep working; they need the two Auditor files, the skill and an Auditor routing row only to run an Auditor job.
- The verifier must use a different provider's app from the builder, and the Auditor a different provider's app from the lead. Same-provider checking needs `SINGLE-APP FALLBACK: ON`, which now ships `OFF`, or the security app rule; it uses a different model and is labelled "not cross-model". The launcher enforces this for jobs it starts.
- Added a test that fails when a term from a local, ignored list of private names appears in a tracked file. It runs only where that list exists.
- The launcher reruns a Claude Code job's `Check:` commands itself after the job returns. A check that fails, or that the launcher cannot start, fails the job whatever its report says. Codex jobs are not covered yet. Tested with a stand-in, not on a live job.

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
