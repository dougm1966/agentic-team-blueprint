# Final review (Claude, 2026-12-27, dbe5575..12de474)

**Verdict: MERGE WITH DOCUMENTED LIMITS.** Both root causes are closed as reported: the launcher's code is out of a job's reach (H2, M1), and the outside expected-records list is kept until a return comparison really completed (H1, L1). Legitimate use works: fresh project, upgrade, killed-job recovery, two jobs at once, owner decision, idle archiving. Ran on Windows with the fake model program: earlier probes, new probes, a real upgrade and a fresh setup with scratch installs, 19 existing tests. Not done: full suite, real Claude or Codex jobs, real sandbox limits, macOS or Linux. Owner decision (the owner, 2026-12-27): this is the last review round; the branch merges after it with remaining limits written in the guide.

## Remaining, most important first
- **L-1** Medium (High if a job can write inside `.git`; not verified). `scripts/job.py:954` (`git_files`): the launcher's Git calls obey the project's Git settings and `.git` is never compared. Reproduced: a job sets `core.fsmonitor` in `.git/config` to its own script; the return check runs it with the user's rights and the job returns clean. Fix: add `-c core.fsmonitor=false` to that Git call and include `.git/config`, `.git/hooks` and `.git/info/exclude` in the comparison. Fixed when the planted script does not run and the job is hard stopped.
- **L-2** Medium. `scripts/job.py:960` (`snapshot_names`): a job adds a `.gitignore` containing `*` plus new files outside its approved paths and returns clean. Fix: add `:(glob,icase)**/.gitignore` to the second Git listing. Fixed when the hidden `.gitignore` is reported and stops the job.
- **L-3** Medium, needs an owner mistake. `check_stops` and `confirm_owner`: a hard stop can be confirmed while the hidden record is still missing; the later message with the confirm command does not repeat the list. Fix: refuse confirmation while records named in that `exit.json` are missing or changed, or repeat the list beside the command. Fixed when that confirmation is refused, or names every missing record.
- **L-4** Medium, only for jobs working on the Blueprint itself. `scripts/sync-team.py:110`: the installer accepts uncommitted edits and says "Installed and verified". Fix: refuse when Git shows uncommitted changes, and print the commit being installed.
- **L-5** Low. The old Windows Command Prompt runs a planted `python.bat` first; PowerShell is not affected. Document: PowerShell only.
- **L-6** Low, availability only. Lost evidence has no supported way out; a restart during a job needs the owner's recovery steps. Document, and add an owner-approved fresh-start procedure.
- **L-7** Out of scope. Code with the user's own rights, including programs run by a Claude job's `Check:` lines, can bypass everything. Name `Check:` jobs in the trust model.

## Guide corrections
- Replace "Changes outside the job's scope block it unless a concurrent writer owns those paths." with "Changes the comparison can see outside the job's scope block it unless a concurrent writer owns those paths."
- "Ignored files outside `scripts/` and outside owned paths can escape the general scan." is understated: a job can make its own files ignored.
- "Use a trusted shell." is too vague (L-5).
- docs/ADOPTION.md step 1 add: "Projects from before this release have job records without launcher notes. With owner approval, move those `docs/team-work/*/jobs` folders to a backup outside the project before applying the update, and carry unresolved findings forward." Step 2 add: "If preview says `living-documentation` is missing, run the printed `init` command, review the two new files, add their hashes to `team-manifest.json` and preview again."

## Sentences for docs/GUIDE.md
- L-1: "The launcher does not compare the `.git` folder, and its Git commands follow the project's Git settings. A job that can write to `.git` could make Git run a program with your rights. Confirm that your app blocks job writes to `.git`."
- L-2: "A job can hide new files outside its approved paths by adding a `.gitignore` that ignores them. Before accepting work, run `git status --ignored` and check for unexpected files."
- L-3: "Confirming a hard stop does not check that missing records were restored. Restore every record named in the stop message first. Otherwise a hidden failed review can be forgotten and the build can complete."
- L-4: "The installer copies the Blueprint exactly as it is, including uncommitted edits. Install only from a reviewed commit, when `git status` shows no changes."
- L-5: "On Windows run these commands in PowerShell, not Command Prompt. Command Prompt can run a `python` file planted in the project."
- L-6: "If a job is cut off, for example by a restart, the project stays blocked until the owner completes recovery. If a record is lost and has no backup, there is no supported way to reopen that project's job history. Back up job records and launcher notes together."
- L-7: "A Claude job with `Check:` lines runs programs with your own rights, so it is outside this guarantee."
(Where a limit is fixed in code in the follow-up round, state what the launcher now does instead of the limit.)
