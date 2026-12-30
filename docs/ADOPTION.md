# Set up a project

1. Use Python 3.11+ and a separate Blueprint copy. For existing or uncertain projects, complete the [read-only audit](EXISTING-PROJECT-AUDIT.md) and get the owner's approval for the migration first.
2. Use a clean, reviewed Blueprint commit in its own folder, outside the target project. Nothing is installed on your user account. The project must be a Git repository: in a new empty folder run `git init` first. On Windows use PowerShell. Replace the two folder paths below, and use your Blueprint folder wherever a command says `<Blueprint folder>`. Stop if a check fails.

   ```powershell
   Set-Location "C:\Projects\agentic-team-blueprint"
   python -I -S -B scripts/sync-team.py --check
   Set-Location "C:\Projects\MyProject"
   python -I -S -B "<Blueprint folder>/scripts/setup.py" init --root "C:\Projects\MyProject"
   ```

3. Review skipped files. Init warns if an existing `CLAUDE.md` exceeds the project's line or byte limit. It lists missing default ignore entries for `docs/team-work/.jobs.lock`, `docs/team-work/*/jobs/`, `__pycache__/` and `*.pyc`. Check equivalent patterns and exceptions before merging changes by hand. Job snapshots require a Git working tree.
4. Fill in `docs/PROJECT-POLICY.md`. Replace `MODEL_ID_REQUIRED` with supported IDs in the role files of each app you use: `.claude/agents` for Claude, `.codex/agents` for Codex. A one-app project may leave the other folder as it is; the installed check then keeps printing its `OPEN: model not chosen yet` note, which is not a failure. Set the approved lead, route and role table in `docs/team-work/README.md`. Use the Builder row for ordinary work. Set Security builder to Claude with the exact model from `.claude/agents/team-builder.md`. Security builds also require a fresh Claude security reviewer and a separate Claude verifier. Two different things hold models. The role files are read by the apps, so each needs a real model before that role's first job, launcher or not. The role table in the team guide records the same choices: with the launcher on it must be complete and owner-approved before any job; with it off a row may stay UNSET for now, as long as each task brief names the app and model actually used.
5. Inspect `team-manifest.json`. The [installed check](INSTALLED-CHECK.md) prints any missing team rules for a custom `AGENTS.md`. Keep the project's own instructions and merge those rules with owner approval. For each approved change or merge, including `AGENTS.md`, enter the lowercase SHA-256 hash under `files` using forward slashes. Every listed file you edit in step 4, such as the team guide, the project policy or a role file, makes the installed check report drift until you enter that file's new hash here. Repeat the command for each one. The second line below prints the same hash on any system.

   ```powershell
   Set-Location "C:\Projects\MyProject"
   (Get-FileHash docs/team-work/README.md -Algorithm SHA256).Hash.ToLowerInvariant()
   python -c "import hashlib,sys; print(hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest())" docs/team-work/README.md
   python -I -S -B "<Blueprint folder>/scripts/setup.py" check-installed --root . --manifest team-manifest.json
   python -I -S -B "<Blueprint folder>/scripts/setup.py" check-memory
   ```

6. Before an approved pilot task, confirm in each app you use that its own agent list shows the team roles (in Claude Code, `/agents`), and that the read-only roles cannot write files there. With the owner's approval, commit the installed team files, so that `git status` later shows only a task's own changes.

That is a complete setup. `LAUNCHER: OFF` in `docs/team-work/README.md` is the default: the lead hands out written briefs, a fresh verifier on a different provider's app checks each result, and the closing checks run through `setup.py`.

## Optional: the job launcher

The launcher starts each helper with limited access, compares the project before and after, and refuses to finish a job without a passing independent check. Turn it on only if you want that. With owner approval, close launchers on **all** projects sharing the installation, install it once for your user account, then set `LAUNCHER: ON` in the team guide and choose the exact model for every routing row:

```powershell
Set-Location "C:\Projects\agentic-team-blueprint"
python -I -S -B scripts/sync-team.py --install-launcher
```

Stop if the installer prints a different commit than the owner approved. Then follow [Start and finish a job](GUIDE.md#start-and-finish-a-job). The launcher also accepts `init`, `update`, `check-installed` and `check-memory`, the same as `setup.py`.

The installer refuses a destination inside the Blueprint or a folder with a team manifest. It verifies the generated templates, copies the launcher, helpers and setup files to `$HOME/.agentic-team/launcher/v1` and writes `hashes.json` last. Every outside command checks the installed hashes. Reinstall from a known-good, idle Blueprint if verification fails. Never approve a changed runtime by editing the hash list. With an absolute `AGENTIC_TEAM_HOME` override, substitute that folder for `$HOME/.agentic-team` throughout. Keep it outside every project. See the [trust model](GUIDE.md#trust-model).

## What init copies

A fresh project gets 39 files. They include both sets of six roles, six paired skills, nine project documents with a fresh knowledge index, one refusal notice at `scripts/job.py`, AGENTS.md, CLAUDE.md, .gitignore, memory limits and the manifest.

Every role requires `team-governance` and `living-documentation`. Init also installs `engineering-quality`, `security-privacy-review`, `independent-verification` and `blueprint-audit` for jobs that need them. Add `--skill NAME` to the init command for any extra skill: `ui-accessibility-review`, `existing-project-audit` or `repository-care`. Each adds two files. Review and add their hashes yourself if a manifest already exists.

Keep the Blueprint folder available for the [guide](GUIDE.md), [setup and audit instructions](ONBOARDING.md), [checks](INSTALLED-CHECK.md), [brief](team-work/BRIEF-TEMPLATE.md), [report](team-work/REPORT-TEMPLATE.md) and migration templates. The project keeps its own current records and history.

If the manifest is missing, repeat the same outside init command from the project root. It lists new and byte-identical managed copies. Review skipped customizations before adding their hashes. Init never replaces an existing manifest.

## Update an installed project

Finish every review for a job, then finish the job it reviewed. Use a trusted outside installation. For a legacy project with no trusted launcher, stop the jobs, preserve the original evidence and have the owner carry unresolved findings forward for fresh jobs. Never execute the old project scripts to recover work.

1. Stop all launchers and leftover processes across projects sharing the user installation. Resolve [open runs](GUIDE.md#recover-an-open-run) and hard stops with the owner. Back up the project, approved manifest, user launcher and matching outside notes together. Preserve the previous release for recovery. Do not combine versions.

   Projects from before this release have job records without launcher notes. With owner approval, move those `docs/team-work/*/jobs` folders to a backup outside the project before applying the update, and carry unresolved findings forward. Keep records with matching project notes in place. Never manufacture notes. If required originals were lost, follow the [owner-approved fresh start](GUIDE.md#owner-approved-fresh-start).

2. With owner approval, work from a clean, reviewed Blueprint folder. Applying an update writes a lock file in the project (`docs/team-work/.jobs.lock`, ignored by Git) and one small guard file under `~/.agentic-team/records/` on the user account; the preview writes nothing. Get approval for both. On Windows use PowerShell. Replace the example paths. Stop on any failure. A project with `LAUNCHER: ON` first reinstalls the launcher from this Blueprint folder with `python -I -S -B scripts/sync-team.py --install-launcher`, checks the printed commit against the approved revision, and may then run the same commands through it; see [Optional: the job launcher](#optional-the-job-launcher).

   **Adding the Auditor to a five-role project.** A five-role project keeps working as it is. To add the Auditor, run `init` again from the project root: it skips every existing file and adds only what is missing. Review the two new agent files and the two `blueprint-audit` skill files, set their model, add their hashes under `files` in `team-manifest.json`, and add an Auditor row to the routing table. Keep the project's own launcher setting: under `SECURITY APP` add `LAUNCHER: ON` if the project already uses the launcher, otherwise `LAUNCHER: OFF`. The team guide has now changed, so refresh its hash under `files` in `team-manifest.json` too, then run `check-installed`. Choose a verifier on a different provider's app from the builder, and an Auditor on a different provider's app from the manager.

   **What changes for an existing project.** No setting needs changing. A one-app project (`ACTIVE ROUTE: single-app`) keeps working as before; give its verifier a stronger model than its builder. On a blended route the launcher refuses an Auditor row that names the lead's app. When one app runs out of usage, a blended project with `SINGLE-APP FALLBACK: ON` carries on with the remaining app by adding `--fallback usage` to each launcher job; with `OFF` the work waits.

   ```powershell
   Set-Location "C:\Projects\agentic-team-blueprint"
   python -I -S -B scripts/sync-team.py --check
   Set-Location "C:\Projects\MyProject"
   python -I -S -B "<Blueprint folder>/scripts/setup.py" update --root "C:\Projects\MyProject" --preview
   ```

   If preview says `living-documentation` is missing, run the printed `init` command with owner approval, review the two new files, add their hashes to `team-manifest.json` and preview again. Compare `.agents/skills/living-documentation/SKILL.md` and `.claude/skills/living-documentation/SKILL.md` with the full canonical skill. Init skips existing files and leaves the manifest unchanged. Review skipped copies too. Put each approved lowercase SHA-256 hash under `files` using the method in setup step 5. The same rule applies to any missing required skill.

3. Review the plan with the owner. The three old entry points under `scripts/` become copies of a small refusal notice. The updater preserves customized or unlisted files. Back those up, compare them with `scripts/project-stub.py` in the trusted release and replace legacy team entry points with that notice only after approval. Record listed hand merges as shown below. For missing roles, skills or launcher notices use outside init, inspect each file and add only approved hashes. Init no longer creates local checker scripts. With owner approval, archive obsolete checker notices and remove their entries from both `files` and `shipped` after update recovery is complete. Keep unrelated application scripts. Replace old launcher and checker commands in local instructions, saved commands and automation. Merge the outside memory command into `docs/MEMORY-POLICY.md` and `docs/team-work/README.md`.
4. Apply the reviewed plan, finish any approved merges and run both outside checks as shown below. Do not dispatch until the checks pass. If installation was interrupted, repeat the installation from the same trusted source. If recovery requires rollback, restore the matching backups together while idle.

**Changes to job records**

- Preview, start, finish and update apply refuse an interrupted run. Stop leftover processes, restore every missing original and follow [open run recovery](GUIDE.md#recover-an-open-run). A hand-saved exit alone never closes a mark. Each interrupted run requires its own confirmed owner decision.
- A returned job with changes outside its paths or no scope result stops its task. Changes to job records stop all tasks. See the [owner steps](GUIDE.md#codex-settings-and-programs).
- A task or job ID that differs from an existing one only by case is refused. So are Windows short names in `--own`.
- A passing `--report` replacement may only add omitted skill names.
- A report or record with a repeated JSON key is refused or counted as a failure.
- Start and finish require matching notes even when idle. Old records without notes can block the whole project. Repeat any work that needs new evidence. Moving the project changes the paths in the fingerprints.
- Keep only project-specific notes in use. Back up old shared notes and archive the corresponding legacy job folders with owner approval. Never copy shared notes into a project folder.
- Use the same outside notes folder for every launcher. It defaults to `.agentic-team/records` in your user folder. If `AGENTIC_TEAM_LEDGER` points inside the project, select an outside location and restore only trusted notes. Per-job lock files stay there after return. Wait for the launcher to release its lock. If it was killed, stop leftover processes and follow the [killed-job instructions](GUIDE.md#start-and-finish-a-job).
- Jobs with granted `Check:` commands must run alone. Ordinary jobs with separate paths can still overlap. Archive only when all jobs are idle and no open mark remains. The next dispatch then rebuilds the expected record list. Missing or changed records observed during a run still count if put back. Preserve any new notes renamed with `.untrusted-` in their names and review the affected completions with the owner. The launcher cannot stop processes left behind by a job.
- Narrow `--own` to avoid team files and folders that contain them, including `scripts` and the manifest.
- `AGENTS.md`, the team guide and the handoff gain a written receipt rule. Merge those two lines by hand. The `living-documentation` skill now tells roles without write access to report document changes; unchanged copies update automatically.

See [job checks](GUIDE.md#start-and-finish-a-job).

Update checks listed scripts, agents and skills against two SHA-256 hashes in `team-manifest.json`. The installed bytes must match the approved hash in `files`. They must also match the original Blueprint hash in `shipped`, allowing only the selected model ID in a role. Preview and apply list missing or customized copies under `Merge by hand` with their Blueprint sources.

Older manifests can lack `shipped`. Apply records matching current copies and recognizes the exact launcher and both check scripts from the first launcher version. Other versions need a hand merge. Review all three old script names before running the installed check.

For open jobs that have matching launcher notes after an upgrade, reports need the task and job IDs and both required skills. If the review job received both skills but its otherwise complete passing report omits one that the reviewer used, finish that same review again with `--report` and a corrected report. If the review job itself predates the required skills, start a fresh review of the same job. Start a new build job if the build report lacks the required skills.

Before starting a replacement build or reviewing it, finish every returned review with overlapping paths on the same task. The launcher names the unfinished review and prints the command to finish it. For a review that predates the required skills, only a successful return with a JSON report showing `"verdict":"pass"`, `"blocking":[]` and no failed tests can skip this step. It still needs a fresh review. When a new build owns overlapping paths on the same task, the launcher names each unresolved `blocked.json` in both the build and review prompts. The new review does not close the old job.

Check that every role declares both required skills when merging custom roles. Then check [Codex settings, programs and variables](GUIDE.md#codex-settings-and-programs). A project with other Codex settings, hooks, rules or a Python environment inside its folder must change them before the next job.

After approval, apply the same plan with the preview flag removed.

```powershell
Set-Location "C:\Projects\MyProject"
python -I -S -B "<Blueprint folder>/scripts/setup.py" update --root "C:\Projects\MyProject"
```

Automatic replacements refresh both hashes. If interrupted, rerun preview and apply from the same Blueprint copy. The manifest keeps the planned hashes in `pending` until the update finishes. Only an exact match, including the selected model, counts as a finished write. Other edits stay in place for review. Keep the manifest under owner control and never edit the pending entries.

The updater leaves project documents, instructions, routing, memory limits and ignore rules in place. An older `AGENTS.md` and team guide still require the launcher for every job and stop work on any UNSET setting. Merge by hand, with the owner, in this order: (1) take the Blueprint's current wording for every launcher, UNSET, verifier, Auditor and fallback line in both files, keeping the project's own lead, route, security app, models and extra rules; (2) add the `LAUNCHER` line, ON only if the project already uses the launcher; (3) record both files' new hashes in `team-manifest.json`; (4) run `check-installed` and `check-memory`. Compare them with this Blueprint, including the Security builder row and job ignore rules. For a model selection alone, approve only the `files` hash.

After reviewing a hand merge, the owner can record both the local copy and the Blueprint release used for that merge. Use a listed project-relative path with forward slashes. Repeat `--record-merge` for each reviewed file.

```powershell
Set-Location "C:\Projects\MyProject"
python -I -S -B "<Blueprint folder>/scripts/setup.py" update --root "C:\Projects\MyProject" --record-merge scripts/job.py --preview
python -I -S -B "<Blueprint folder>/scripts/setup.py" update --root "C:\Projects\MyProject" --record-merge scripts/job.py
```

This approves the named files exactly as they are and records their original Blueprint hashes. It only writes the manifest. Future updates can replace exact copies, including roles with just a model selection. Custom content still needs a hand merge when the Blueprint changes.

After the update and any approved merges, run both checks in the installed project.

```powershell
Set-Location "C:\Projects\MyProject"
python -I -S -B "<Blueprint folder>/scripts/setup.py" check-installed --root . --manifest team-manifest.json
python -I -S -B "<Blueprint folder>/scripts/setup.py" check-memory
```

Once both pass, review the changes and, with owner approval, commit the updated files and manifest together before starting new jobs.

## If you are stuck

| Problem | Next step |
|---|---|
| Setup or update stopped | Use the named Blueprint command. Review skipped files and approve hashes in `team-manifest.json` before dispatch. |
| Role, skill or routing error | Check the named file and `docs/team-work/README.md` with the owner. Verify approved hashes after edits. |
| Start refused | Correct the named option, brief or settings file. Wait for active jobs. Use a new job ID for a changed preview. |
| Launcher killed or job record damaged | Stop leftover processes. Restore trusted records and notes. An open run requires the owner's separate `confirm-owner` step. Use a printed failure exit only for a legacy record. |
| Saved review unusable | Keep the original. Save the printed FAIL and run its finish command. Resolve the findings and get a fresh review. Only omitted skill names on a usable pass can be corrected. |
| Bad `--report` file | Fix the named file and its IDs, or retry the saved report without `--report`. |
| Review pending, failed or stale | Finish pending reviews, resolve `blocked.json` findings and run and finish the required roles with fresh job IDs against the same build. |
| Unconfirmed record or busy launcher | Wait for active jobs. Restore the named record and outside notes from a trusted backup. Run jobs with granted `Check:` commands alone. |
| Hard stop | Preserve the evidence and restore trusted files. While idle, the owner saves the printed `owner.json`, retries, checks the decision and runs the printed `confirm-owner` command. |
| Installed check failed | Correct what the `FAIL` line names and run the check again. |
