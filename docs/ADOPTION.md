# Set up a project

1. Use Python 3.11+ and a separate Blueprint copy. Check for a [damaged installation](#recover-an-installation) first. For an intact installation, follow the [update steps](#update-an-installed-project). For other existing or uncertain projects, complete the [read-only audit](EXISTING-PROJECT-AUDIT.md) and get the owner's approval for the migration first.
2. Use a clean Blueprint checkout outside the target project. Stop if `git status --short` shows changes. Confirm that `git rev-parse HEAD` identifies the reviewed Blueprint revision the owner approved. Stop if the revision is unknown, unapproved or different. On Windows use PowerShell. Replace the example paths and use your Blueprint folder wherever a command says `<Blueprint folder>`. Stop if a check fails.

   ```powershell
   Set-Location "C:\Projects\agentic-team-blueprint"
   git status --short
   git rev-parse HEAD
   python -I -S -B scripts/sync-team.py --check
   Set-Location "C:\Projects\MyProject"
   python -I -S -B "<Blueprint folder>/scripts/setup.py" init --root . --preview
   ```

3. Preview with `--skill NAME` for each proposed optional skill. Start the first reply with the [questions](#questions-for-the-owner), then summarize the audit in at most three plain sentences. Show every file to create, including the manifest, and every existing file to skip. Use no tables, hashes or per-folder counts in this reply. Review warnings about `CLAUDE.md` limits and missing `.gitignore` rules for `docs/team-work/.jobs.lock`, `docs/team-work/*/jobs/`, `__pycache__/` and `*.pyc`. Check equivalent patterns and exceptions.

   Ask for one approval for the proposed setup and separate approval wherever an existing file needs merging or another action requires it. Show each proposed merge separately. Leave all other skipped files unchanged. Include `git init` in the plan for a new project without Git. Job snapshots require a Git working tree.

   After approval, run `git init` only if needed. Run the same preview command without `--preview`, keeping the same skill options. Compare the output with the approved list. Setup installs nothing on your user account.

4. Record the approved lead, route, security app and model table in `docs/team-work/README.md`. Follow [model choices](#model-choices) for the role files. Fill in the approved answers in `docs/PROJECT-POLICY.md`. List unanswered items for the owner. Keep the status UNCONFIGURED until the owner confirms the policy is complete. Record the confirmation and its date on the “Owner decisions and unresolved questions” line, then change the status to CONFIGURED. Update the policy's manifest hash in step 5.
5. Inspect `team-manifest.json`. The [installed check](INSTALLED-CHECK.md) prints any missing team rules for a custom `AGENTS.md`. Show the missing lines and get separate approval to append them word for word under a new heading. Preserve the project's own instructions. For each approved change or merge, including `AGENTS.md`, enter the lowercase SHA-256 hash under `files` using forward slashes. Every listed file you edit in step 4, such as the team guide, the project policy or a role file, makes the installed check report drift until you enter that file's new hash here. Repeat the command for each one. The Python command prints the same hash on any system.

   ```powershell
   Set-Location "C:\Projects\MyProject"
   (Get-FileHash docs/team-work/README.md -Algorithm SHA256).Hash.ToLowerInvariant()
   python -c "import hashlib,sys; print(hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest())" docs/team-work/README.md
   python -I -S -B "<Blueprint folder>/scripts/setup.py" check-installed --root . --manifest team-manifest.json
   python -I -S -B "<Blueprint folder>/scripts/setup.py" check-memory
   ```

6. Both checks must pass. Review every warning and OPEN item. The check skips an unused app’s role files only if the model table has rows and every app entry is Claude or Codex, ignoring case. Otherwise it checks both. If it prints `OPEN:`, offer the recommended team again without asking for IDs. Confirm that each app in use loads its roles, supports the selected models and applies the [expected permissions](INSTALLED-CHECK.md#permission-validation). Mark anything unverified as pending. Do not declare the team ready while required settings or checks remain unresolved. With the owner's approval, commit the team files before a separately approved pilot task.

## Questions for the owner

Use at most four questions in the first reply, each with one question mark. Propose the apps, lead and security app in one question. Offer one “Recommended team” with real names from those apps. Group jobs by AI version and explain the choices briefly. Follow [model choices](#model-choices) and look up IDs yourself. A plain “yes” to “Use this team?” accepts the whole set.

For the third question, propose one short plain list covering every line of `docs/PROJECT-POLICY.md`. Use what you found and suggest cautious defaults for gaps. Adapt these examples to the project.

- Goal and limits: maintain the current tool. Ask before adding features.
- Design: follow the README and existing code.
- Source: use this folder and the current Git work area, named as found.
- Tools: name the language, libraries and package tools you found.
- Where to work: this computer only.
- Data: keep project data private and local.
- Access: reserve protected changes for separate approval.
- Spending and secrets: use approved local tools only, spend nothing and leave keys alone.
- Checks: quote the test command and propose a temporary folder.
- Publishing and deletion: ask first for each action.
- Documentation: the team updates project notes. The owner approves publication.
- Decisions: list known decisions and open points, or propose none outstanding.

Ask “Is this policy complete and correct?” One yes accepts all the answers. Invite corrections. Keep unanswered items open. Use the fourth question for approval of the exact setup and migration plan. Ask separately for each merge afterwards.

Recommend optional skills only where they fit and explain why. Use `ui-accessibility-review` for screens or pages, `repository-care` for a repository others will see and `existing-project-audit` for a project with its own team. Every project gets six roles and six skills. The setup skill is separate from the nine project skills. The Blueprint does not yet design custom roles.

## Model choices

Use the owner-approved `SECURITY APP` for the Security builder, every security review and verification of security work. Claude is the default. A Codex-only project needs the owner's approval to select Codex. Security work waits if the selected app is unavailable.

Use the Builder row for ordinary work. Builder and Security builder share one `team-builder` file per app. If both use the same app, they must use the same model. The security reviewer always uses the security app. For security work, the verifier also uses that app on a stronger model than the builder. Explain any routing change needed before that work starts. The Auditor must use a different model from the manager.

For a `blended` route, put the ordinary verifier in the other app from the builder and the Auditor in the other app from the lead. For `single-app` or an approved usage fallback, use a fresh verifier on a stronger model than the builder. Label same-app reviews "not cross-model" with the reason. For a security build, use separate fresh sessions for the reviewer and verifier. If the ordinary verifier uses a different app, arrange the security route with the owner first. With the launcher on, the Verifier row must name the security app for that work.

Replace `MODEL_ID_REQUIRED` with supported model IDs in `.claude/agents` for Claude and `.codex/agents` for Codex. Each role needs a real model in its app's file before its first job. The team guide records those choices. With `LAUNCHER: ON` the owner must approve every row before any job. With `LAUNCHER: OFF`, the default, a row may stay UNSET if the owner names the app and model in each brief.

## Optional: the job launcher

The launcher starts each helper with limited access, compares the project before and after, and refuses to finish a job without a passing independent check. Turn it on only if you want that. With owner approval, close launchers on **all** projects sharing the installation, install it once for your user account, then set `LAUNCHER: ON` in the team guide and choose the exact model for every routing row:

```powershell
Set-Location "C:\Projects\agentic-team-blueprint"
python -I -S -B scripts/sync-team.py --install-launcher
```

Stop if the installer prints a different commit than the owner approved. Then follow [Start and finish a job](GUIDE.md#start-and-finish-a-job). The launcher also accepts `init`, `update`, `check-installed` and `check-memory`, the same as `setup.py`.

The installer refuses a destination inside the Blueprint or a folder with a team manifest. It verifies the generated templates, copies the launcher, helpers and setup files to `$HOME/.agentic-team/launcher/v1` and writes `hashes.json` last. Every outside command checks the installed hashes. Reinstall from a known-good, idle Blueprint if verification fails. Never approve a changed runtime by editing the hash list. With an absolute `AGENTIC_TEAM_HOME` override, substitute that folder for `$HOME/.agentic-team` throughout. Keep it outside every project. See the [trust model](GUIDE.md#trust-model).

## What init copies

A fresh project gets 39 files. The separate setup skill is outside the nine project skills. They include both sets of six roles, six paired skills, nine project documents with a fresh knowledge index, one refusal notice at `scripts/job.py`, AGENTS.md, CLAUDE.md, .gitignore, memory limits and the manifest.

Every role requires `team-governance` and `living-documentation`. Init also installs `engineering-quality`, `security-privacy-review`, `independent-verification` and `blueprint-audit` for jobs that need them. Add `--skill NAME` to the init command for any extra skill: `ui-accessibility-review`, `existing-project-audit` or `repository-care`. Each adds two files. Review and add their hashes yourself if a manifest already exists.

Keep the Blueprint folder available for the [guide](GUIDE.md), [setup and audit instructions](ONBOARDING.md), [checks](INSTALLED-CHECK.md), [brief](team-work/BRIEF-TEMPLATE.md), [report](team-work/REPORT-TEMPLATE.md) and migration templates. The project keeps its own current records and history.

## Recover an installation

If Blueprint files are present but the installation is incomplete, damaged, missing its manifest or has a pending update, stop normal setup. Get owner approval for recovery. Preserve the current files, manifest and job records before making changes.

- **Pending update.** Never recreate or edit a pending manifest. Use the same approved Blueprint revision to preview and resume the [interrupted update](#update-an-installed-project). If recovery fails, restore the matching backups together while idle.
- **Missing manifest.** Restore the approved manifest from a trusted copy. If none is available, audit the existing files and get approval for the recovery plan first. Use the [installed checks](INSTALLED-CHECK.md#approved-baseline) to review the baseline. Preview any recovery with the original skills before running `init` to rebuild a missing manifest. Review skipped files and approve the hashes of customized copies separately.
- **Missing or damaged files.** Compare them with the approved manifest and trusted backups. Restore the matching copies or follow the approved [update steps](#update-an-installed-project) for missing roles or skills. Review custom files with the owner before merging.

Run both checks from setup step 5 and review the results against the approved plan. Resume only after recovery is verified.

## Update an installed project

Finish every review for a job, then finish the job it reviewed. Use a trusted outside installation. For a legacy project with no trusted launcher, stop the jobs, preserve the original evidence and have the owner carry unresolved findings forward for fresh jobs. Never execute the old project scripts to recover work.

1. Stop all launchers and leftover processes across projects sharing the user installation. Resolve [open runs](GUIDE.md#recover-an-open-run) and hard stops with the owner. Preserve a recoverable backup of the project, manifest, uncommitted work, job records and any matching outside launcher files and notes. A commit alone may be insufficient. Preserve the previous release for recovery. Do not combine versions.

   Projects from before this release have job records without launcher notes. With owner approval, move those `docs/team-work/*/jobs` folders to a backup outside the project before applying the update, and carry unresolved findings forward. Keep records with matching project notes in place. Never manufacture notes. If required originals were lost, follow the [owner-approved fresh start](GUIDE.md#owner-approved-fresh-start).

2. With owner approval, work from a clean, reviewed Blueprint folder. Check `git rev-parse HEAD` against the approved revision as in setup step 2. Stop if the revision is unknown, unapproved or different. The preview writes nothing. Applying an update writes `docs/team-work/.jobs.lock` in the project and `records.guard` in its outside records folder. Show the actual project lock and outside records location, including configured overrides, and obtain approval before applying the update. On Windows use PowerShell. Replace the example paths. Stop on any failure. A project with `LAUNCHER: ON` first reinstalls the launcher from this Blueprint folder with `python -I -S -B scripts/sync-team.py --install-launcher`, checks the printed commit against the approved revision, and may then run the same commands through it; see [Optional: the job launcher](#optional-the-job-launcher).

   The records folder defaults to `~/.agentic-team/records/`. If `AGENTIC_TEAM_HOME` is set, use its `records/` folder. `AGENTIC_TEAM_LEDGER` overrides both. Each project has its own subfolder there. Include the actual folder and matching notes in the backup.

   **Adding the Auditor to a five-role project.** A five-role project keeps working as it is. To add the Auditor, preview `init` from the project root and get owner approval before running it again: it skips every existing file and adds only what is missing. Review the two new agent files and the two `blueprint-audit` skill files, set their model, add their hashes under `files` in `team-manifest.json`, and add an Auditor row to the routing table. Keep the project's own launcher setting: under `SECURITY APP` add `LAUNCHER: ON` if the project already uses the launcher, otherwise `LAUNCHER: OFF`. The team guide has now changed, so refresh its hash under `files` in `team-manifest.json` too, then run `check-installed`. Follow [model choices](#model-choices) for the project's route.

   **What changes for an existing project.** No setting needs changing. A one-app project (`ACTIVE ROUTE: single-app`) keeps working as before; give its verifier a stronger model than its builder. On a blended route the launcher refuses an Auditor row that names the lead's app. When one app runs out of usage, a blended project with `SINGLE-APP FALLBACK: ON` carries on with the remaining app by adding `--fallback usage` to each launcher job; with `OFF` the work waits.

   ```powershell
   Set-Location "C:\Projects\agentic-team-blueprint"
   git status --short
   git rev-parse HEAD
   python -I -S -B scripts/sync-team.py --check
   Set-Location "C:\Projects\MyProject"
   python -I -S -B "<Blueprint folder>/scripts/setup.py" update --root "C:\Projects\MyProject" --preview
   ```

   If preview says `living-documentation` is missing, first preview the printed `init` command with `--preview`. With owner approval, run the printed `init` command without the preview flag. Review the two new files, add their hashes to `team-manifest.json` and preview again. Compare `.agents/skills/living-documentation/SKILL.md` and `.claude/skills/living-documentation/SKILL.md` with the full canonical skill. Init skips existing files and leaves the manifest unchanged. Review skipped copies too. Put each approved lowercase SHA-256 hash under `files` using the method in setup step 5. The same rule applies to any missing required skill.

3. Review the plan with the owner. Get separate approval for each hand merge. The three old entry points under `scripts/` become copies of a small refusal notice. The updater preserves customized or unlisted files. Back those up, compare them with `scripts/project-stub.py` in the trusted release and replace legacy team entry points with that notice only after approval. Record listed hand merges as shown below. For missing roles, skills or launcher notices preview and use outside init with owner approval, inspect each file and add only approved hashes. Init no longer creates local checker scripts. With owner approval, archive obsolete checker notices and remove their entries from both `files` and `shipped` after update recovery is complete. Keep unrelated application scripts. Replace old launcher and checker commands in local instructions, saved commands and automation. Merge the outside memory command into `docs/MEMORY-POLICY.md` and `docs/team-work/README.md`.
4. Apply the reviewed plan, finish any approved merges and run both outside checks as shown below. Do not dispatch until the checks pass. If installation was interrupted, repeat the installation from the same trusted source. If recovery requires rollback, restore the matching backups together while idle.

**Changes to job records**

- Preview, start, finish and update apply refuse an interrupted run. Stop leftover processes, restore every missing original and follow [open run recovery](GUIDE.md#recover-an-open-run). A hand-saved exit alone never closes a mark. Each interrupted run requires its own confirmed owner decision.
- A returned job with changes outside its paths or no scope result stops its task. Changes to job records stop all tasks. See the [owner steps](GUIDE.md#codex-settings-and-programs).
- A task or job ID that differs from an existing one only by case is refused. So are Windows short names in `--own`.
- A passing `--report` replacement may only add omitted skill names.
- A report or record with a repeated JSON key is refused or counted as a failure.
- Start and finish require matching notes even when idle. Old records without notes can block the whole project. Repeat any work that needs new evidence. Moving the project changes the paths in the fingerprints.
- Keep only project-specific notes in use. Back up old shared notes and archive the corresponding legacy job folders with owner approval. Never copy shared notes into a project folder.
- Use the same outside notes folder for every launcher. Use the records location in step 2. If `AGENTIC_TEAM_LEDGER` points inside the project, select an outside location and restore only trusted notes. Per-job lock files stay there after return. Wait for the launcher to release its lock. If it was killed, stop leftover processes and follow the [killed-job instructions](GUIDE.md#start-and-finish-a-job).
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

Automatic replacements refresh both hashes. If interrupted, rerun preview and apply from the same Blueprint copy. The manifest keeps the planned hashes in `pending` until the update finishes. Only an exact match, including the selected model, counts as a finished write. Other edits stay in place for review. Keep the manifest under owner control. Never recreate or edit a pending manifest.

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
