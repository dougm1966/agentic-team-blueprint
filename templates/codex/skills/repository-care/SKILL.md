---
name: repository-care
description: Reusable repository-care guidance for keeping a Git and GitHub repository clean and professional.
---

The lead uses this at closing, beside the closing rule in AGENTS.md. Any role may be given it. It reports and recommends only.

- Branches: confirm finished work is merged and nothing is left unpushed. List stale and abandoned branches.
- Commits: each message says what changed and why. Flag vague ones such as "wip" or "fix stuff". Never rewrite history that is already pushed without the owner's approval.
- Stray files: list untracked files that do not belong, build output, large binaries and anything that looks like a secret. Check the ignore file covers them. Give the file and line for a secret; never copy it.
- Front door: the repository description is set, the README matches what the code does, a license is present and the automated checks pass.
- Releases: when something meaningful ships, recommend a numbered version with notes.
- Account level, only when the owner asks: unused forks, repositories without a description, and what is pinned.
- Say what was not checked, for example when no GitHub access was available.
- Put the report in the task's result, under its own heading.

Deleting a branch or repository, changing visibility, force-pushing or rewriting history needs the owner's explicit yes each time.

Canonical authority: AGENTS.md and docs/team-work/README.md in the adopted project.
