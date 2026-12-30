# Task ID — outcome

Status: PROPOSED / AUTHORIZED / RUNNING / BLOCKED / COMPLETE

Owner authorization and approval gates:

Coordinator / session / lead / route:

Repository / branch / HEAD / origin / dirty state / worktrees:

Worker role / tool / exact requested model / reason:

Job ID / security relevant (yes or no) / job being reviewed, if any:

Goal / canonical sources / required skills:

Related lessons (copied from LESSONS.md):

Allowed reads, writes (exact owned paths), commands, environment and budget:

With the launcher ON only: on Windows use PowerShell only to launch jobs. For Claude builders and verifiers, list each approved shell check on its own line starting with `Check: `, for example `Check: git diff --check`. These programs run with your rights, outside the launcher's file restrictions. Run such jobs alone. Omit these lines for no Claude shell access. Both tools require any named checks to use supported commands and project-relative paths without parent traversal or links.

For a bug fix, the job that writes the acceptance tests writes the new test, runs it before the fix and saves the output to `docs/team-work/<task-id>/evidence/before-fix.txt`. The builder may run that test, not edit it. Only under the small tasks rule does the builder write the test, with both files among its allowed writes. If the bug cannot have an automated test, say why in that same file and save the steps and result that show the bug there instead. The verifier reads the saved file and says whether they saw the failure themselves or only the saved output.

Exclusions / dependencies / security applicability and design review:

| Acceptance ID | Observable criterion | Required evidence |
|---|---|---|

Architecture decisions and boundaries that apply (or `None`) / architect consulted (yes with a link to the architect's report, or no and why):

Acceptance test files written by a separate job and left out of the builder's owned paths; the builder may run them, not edit them (required for work the small tasks rule excludes; else `None`):

Documents, checklist entry, status, handoff, knowledge index and next step to update:

Independent reviewer / verifier:

Stopping conditions (scope complete, conflict, unexpected dependency, repeated failure, owner decision):

Next action (report; no automatic next task):
