# Set up a project

1. Use Python 3.11+ and a separate Blueprint copy. For existing or uncertain projects, complete the [read-only audit](EXISTING-PROJECT-AUDIT.md) and get the owner's approval for the migration first.
2. In PowerShell, replace the two folder paths and run:

   ```powershell
   Set-Location "C:\Projects\agentic-team-blueprint"
   python -B scripts/sync-team.py
   python -B scripts/job.py init --root "C:\Projects\MyProject"
   Set-Location "C:\Projects\MyProject"
   ```

3. Review skipped files. Init warns if an existing `CLAUDE.md` exceeds the project's line or byte limit. It lists missing default ignore entries for `docs/team-work/.jobs.lock`, `docs/team-work/*/jobs/`, `__pycache__/` and `*.pyc`. Check equivalent patterns and exceptions before merging changes by hand. Job snapshots require a Git working tree.
4. Fill in `docs/PROJECT-POLICY.md`. Replace `MODEL_ID_REQUIRED` in both agent folders with supported IDs. Set the approved lead, route and role table in `docs/team-work/README.md`. Use the Builder row for ordinary work. Set Security builder to Claude with the exact model from `.claude/agents/team-builder.md`. Security builds also require a fresh Claude security reviewer and a separate Claude verifier. Leave dispatch on hold until the owner approves the exact models.
5. Inspect `team-manifest.json`. The [installed check](INSTALLED-CHECK.md) prints any missing team rules for a custom `AGENTS.md`. Keep the project's own instructions and merge those rules with owner approval. For each approved change or merge, including `AGENTS.md`, enter the lowercase SHA-256 hash under `files` using forward slashes.

   ```powershell
   Set-Location "C:\Projects\MyProject"
   (Get-FileHash docs/team-work/README.md -Algorithm SHA256).Hash.ToLowerInvariant()
   python -B scripts/check-installed.py --root . --manifest team-manifest.json
   python -B scripts/check-memory.py
   ```

6. Verify native role loading and host permissions before an approved [pilot](GUIDE.md#start-and-finish-a-job).

## What init copies

A fresh project gets 37 files. They include both sets of five roles, five paired skills, nine project documents with a fresh knowledge index, the launcher and two checks, AGENTS.md, CLAUDE.md, .gitignore, memory limits and the manifest.

Every role requires `team-governance` and `living-documentation`. Init also installs `engineering-quality`, `security-privacy-review` and `independent-verification` for jobs that need them. Add `--skill NAME` to the init command for either extra skill, `ui-accessibility-review` or `existing-project-audit`. Each adds two files. Review and add their hashes yourself if a manifest already exists.

Keep the Blueprint folder available for the [guide](GUIDE.md), [setup and audit instructions](ONBOARDING.md), [checks](INSTALLED-CHECK.md), [brief](team-work/BRIEF-TEMPLATE.md), [report](team-work/REPORT-TEMPLATE.md) and migration templates. The project keeps its own current records and history.

If the manifest is missing, repeat the same init command from the Blueprint folder. It lists new and byte-identical managed copies. Review skipped customizations before adding their hashes. Init never replaces an existing manifest.

## Update an installed project

Finish every review for a job, then finish the job it reviewed. Do this for all open jobs before upgrading. Stop other writers. Never copy scripts by hand. Use the current Blueprint and the approved project manifest.

`update` refuses to replace files while a job is running or has no exit record.

**What changes after this upgrade.**

- A returned job with changes outside its paths or no scope result blocks its task. Changes to job records block all tasks. While idle, the owner restores trusted files, saves the printed decision as `owner.json`, previews a new job on the stopped task and runs the printed `confirm-owner` command after checking the decision. A decision saved before upgrading also needs confirmation. See the [owner steps](GUIDE.md#codex-settings-and-programs).
- A task or job ID that differs from an existing one only by case is refused. So are Windows short names in `--own`.
- A passing `--report` replacement may only add omitted skill names.
- A report or record with a repeated JSON key is refused or counted as a failure.
- **Before upgrading**, finish open work and back up both the job records and the launcher notes. Start and finish now require matching notes even when idle. Old records without notes can block the whole project. Preserve them outside the active job folders with owner approval, carry forward unresolved findings and repeat any work that needs new evidence. Never create notes by hand. Moving the project changes the paths in the fingerprints.
- Upgrade `scripts/job.py` and `scripts/check-installed.py` together while idle. The launcher now reads checked JSON bytes through the companion script. Do not mix launcher versions. Notes now live in a separate folder for each project. Notes stored directly in the old shared folder no longer count. Back them up with their records, then have the owner archive those old job folders outside the project and carry forward open findings. Do not copy old notes into the new folder.
- Use the same outside notes folder for every launcher. It defaults to `.agentic-team/records` in your user folder. If `AGENTIC_TEAM_LEDGER` points inside the project, select an outside location and restore only trusted notes. Per-job lock files stay there after return. Wait for the launcher to release its lock. If it was killed, stop leftover processes and follow the [killed-job instructions](GUIDE.md#start-and-finish-a-job).
- Jobs with granted `Check:` commands must run alone. Ordinary jobs with separate paths can still overlap. Archive only when all jobs are idle. The next run rebuilds the expected record list. Missing or changed records observed during a run still count if put back. Preserve any new notes renamed with `.untrusted-` in their names and review the affected completions with the owner. The launcher cannot stop processes left behind by a job.
- Narrow `--own` to avoid team files and folders that contain them, including `scripts` and the manifest.
- `AGENTS.md`, the team guide and the handoff gain a written receipt rule. Merge those two lines by hand. The `living-documentation` skill now tells roles without write access to report document changes; unchanged copies update automatically.

See [job checks](GUIDE.md#start-and-finish-a-job).

Preview the update from the Blueprint folder.

```powershell
Set-Location "C:\Projects\agentic-team-blueprint"
python -B scripts/job.py update --root "C:\Projects\MyProject" --preview
```

Update checks listed scripts, agents and skills against two SHA-256 hashes in `team-manifest.json`. The installed bytes must match the approved hash in `files`. They must also match the original Blueprint hash in `shipped`, allowing only the selected model ID in a role. Preview and apply list missing or customized copies under `Merge by hand` with their Blueprint sources.

Older manifests can lack `shipped`. Apply records matching current copies and recognizes the exact launcher and both check scripts from the first launcher version. Other versions need a hand merge. If either script needs merging, update the pair together before running the installed check. Older checkers reject the new field.

For open jobs that have matching launcher notes after an upgrade, reports need the task and job IDs and both required skills. If the review job received both skills but its otherwise complete passing report omits one that the reviewer used, finish that same review again with `--report` and a corrected report. If the review job itself predates the required skills, start a fresh review of the same job. Start a new build job if the build report lacks the required skills.

Before starting a replacement build or reviewing it, finish every returned review with overlapping paths on the same task. The launcher names the unfinished review and prints the command to finish it. For a review that predates the required skills, only a successful return with a JSON report showing `"verdict":"pass"`, `"blocking":[]` and no failed tests can skip this step. It still needs a fresh review. When a new build owns overlapping paths on the same task, the launcher names each unresolved `blocked.json` in both the build and review prompts. The new review does not close the old job.

If either copy of a required skill is missing from the manifest, preview and apply stop before writing. With owner approval, run the `init` command shown in the refusal from the Blueprint folder. It lists each file it creates, skips existing files and leaves the existing manifest unchanged. Review each listed path against its Blueprint template. For `living-documentation`, check both `.agents/skills/living-documentation/SKILL.md` and `.claude/skills/living-documentation/SKILL.md` against the full canonical skill. Add each approved SHA-256 hash to `files` as in step 5 and repeat the preview.

Check that every role declares both required skills when merging custom roles. Then check [Codex settings, programs and variables](GUIDE.md#codex-settings-and-programs). A project with other Codex settings, hooks, rules or a Python environment inside its folder must change them before the next job.

After approval, apply the same plan with the preview flag removed.

```powershell
Set-Location "C:\Projects\agentic-team-blueprint"
python -B scripts/job.py update --root "C:\Projects\MyProject"
```

Automatic replacements refresh both hashes. If interrupted, rerun preview and apply from the same Blueprint copy. The manifest keeps the planned hashes in `pending` until the update finishes. Only an exact match, including the selected model, counts as a finished write. Other edits stay in place for review. Keep the manifest under owner control and never edit the pending entries.

The updater leaves project documents, instructions, routing, memory limits and ignore rules in place. Compare them with this Blueprint, including the Security builder row and job ignore rules. For a model selection alone, approve only the `files` hash.

After reviewing a hand merge, the owner can record both the local copy and the Blueprint release used for that merge. Use a listed project-relative path with forward slashes. Repeat `--record-merge` for each reviewed file.

```powershell
Set-Location "C:\Projects\agentic-team-blueprint"
python -B scripts/job.py update --root "C:\Projects\MyProject" --record-merge scripts/job.py --preview
python -B scripts/job.py update --root "C:\Projects\MyProject" --record-merge scripts/job.py
```

This approves the named files exactly as they are and records their original Blueprint hashes. It only writes the manifest. Future updates can replace exact copies, including roles with just a model selection. Custom content still needs a hand merge when the Blueprint changes.

After the update and any approved merges, run both checks in the installed project.

```powershell
Set-Location "C:\Projects\MyProject"
python -B scripts/check-installed.py --root . --manifest team-manifest.json
python -B scripts/check-memory.py
```

Once both pass, review the changes and, with owner approval, commit the updated files and manifest together before starting new jobs.

## If you are stuck

| Problem | Next step |
|---|---|
| Setup or update stopped | Use the named Blueprint command. Review skipped files and approve hashes in `team-manifest.json` before dispatch. |
| Role, skill or routing error | Check the named file and `docs/team-work/README.md` with the owner. Verify approved hashes after edits. |
| Start refused | Correct the named option, brief or settings file. Wait for active jobs. Use a new job ID for a changed preview. |
| Launcher killed or job record damaged | Confirm the job stopped before the owner saves the printed `exit.json`. Restore the original `job.json` from a trusted copy. No job starts until it is readable. |
| Saved review unusable | Keep the original. Save the printed FAIL and run its finish command. Resolve the findings and get a fresh review. Only omitted skill names on a usable pass can be corrected. |
| Bad `--report` file | Fix the named file and its IDs, or retry the saved report without `--report`. |
| Review pending, failed or stale | Finish pending reviews, resolve `blocked.json` findings and run and finish the required roles with fresh job IDs against the same build. |
| Unconfirmed record or busy launcher | Wait for active jobs. Restore the named record and outside notes from a trusted backup. Run jobs with granted `Check:` commands alone. |
| Hard stop | Preserve the evidence and restore trusted files. While idle, the owner saves the printed `owner.json`, retries, checks the decision and runs the printed `confirm-owner` command. |
| Installed check failed | Correct what the `FAIL` line names and run the check again. |
