---
name: blueprint-setup
description: Set up or update the Agentic Team Blueprint in the current project. Use when the owner says "set up the Blueprint in this project", "add the agent team here" or "update the Blueprint team". Looks at the project first, asks a few questions, shows the exact changes and asks for approval before setup. Works in Claude Code and Codex.
---

# Set up the Blueprint in this project

DRAFT. Tried on practice projects, once in Codex, not yet on a real project.

You are giving the owner's project a small AI team with written rules. The owner may not be a programmer: ask few questions, use plain words and show one clear list. Ask for one approval for the proposed setup and separate approval wherever an existing file needs merging or another action requires it.

## Rules that never bend

- Look first. Write, move or delete nothing until the owner says yes to the exact list.
- Never overwrite or delete the project's own agents, skills, instructions or records. Never edit a file setup skipped without a separate yes for that merge.
- Never install the job launcher or other software on the user account. The launcher is an optional extra the owner can ask for later.
- Never read or print secrets, such as `.env` files or app settings that hold keys.
- Never guess a setting. Ask.

## 1. Check the tools and find the two folders

- Confirm Git and Python 3.11 or newer run on this computer. If not, stop and say what is missing.
- The project is the folder the owner has open. Confirm its path.
- Use a separate, complete copy of `agentic-team-blueprint` outside the project. Ask before cloning one. In that folder, stop unless `git status --short` prints nothing and `python -I -S -B scripts/sync-team.py --check` passes. Confirm that `git rev-parse HEAD` identifies the reviewed Blueprint revision the owner approved. Stop if the revision is unknown, unapproved or different.
- In PowerShell, start each group of commands with `Set-Location` to the folder they run in.

## 2. Look at the project, changing nothing

- What is it? Read the README, the main source folders, the dependency files and the test setup. For an empty project, ask what it will be.
- Is it a Git repository? Are there uncommitted changes?
- Is the Blueprint already here? Look at `team-manifest.json` and the team files together (`AGENTS.md`, `docs/team-work/`, `.claude/agents`, `.codex/agents`, `.agents/skills`).
- Does it have its own agents, skills or instruction files?

Then choose one path. Read the guides in the separate Blueprint folder.

- **Damaged installation:** if Blueprint files are present and the manifest is missing, unreadable or pending, or a listed file is missing or changed, stop normal setup. Follow “Recover an installation” in `docs/ADOPTION.md` with owner approval. Never recreate or edit a pending manifest. Resume only after recovery is verified.
- **Empty or brand new project:** go to step 3.
- **Blueprint installed and listed files agree with the manifest:** go to step 6, even if an older project lacks an entire app's folder or files the current Blueprint ships.
- **Anything else** (existing code, instructions, agents, skills or team records; or you are unsure): follow `docs/EXISTING-PROJECT-AUDIT.md` in the Blueprint folder first. Prepare the report and full manifest, including hashes, yourself. Summarize the report in step 3 and get approval for the exact migration plan in step 4. Keep useful existing work.

## 3. Ask the owner, in one go

Start with questions 1–3. Ask at most four questions in the whole first reply, each with one question mark. Use plain words. Avoid or explain model, session, release, repository, branch and framework.

1. Propose the apps, lead and security app together. Ask for approval in one question. For Codex alone, propose Codex for all three. Use known choices and invite corrections.
2. Offer one “Recommended team” with real names from the apps. Group jobs by AI version and explain why. Ask “Use this team?” One yes accepts it all. Follow “Model choices” in `docs/ADOPTION.md`. Find exact IDs yourself and never ask the owner for them.
3. Propose a sensible answer for every line of `docs/PROJECT-POLICY.md` in one short plain list. Use the project’s own details, including tools and test command. Follow `docs/ADOPTION.md`. Ask “Is this policy complete and correct?” One yes accepts the list. Invite corrections.

Next summarize the migration report in at most three plain sentences. Keep hashes and the full manifest out of this reply. Use no tables or per-folder counts. End with step 4’s exact file list and fourth question.

Use `single-app` for one app and `blended` for both. Recommend only optional skills that fit, as described in `docs/ADOPTION.md`. Say that the Blueprint does not yet design custom roles. List the project's own agents and skills that stay in use.

## 4. Show the exact list and ask for approval

From the project root, use the real Blueprint path and add `--skill NAME` once per proposed optional skill.

```shell
python -I -S -B "<Blueprint folder>/scripts/setup.py" init --root . --preview
```

Show every file the preview would create, including the manifest. List every existing file setup will skip. Show each proposed merge separately in a later reply. Include the exact missing `.gitignore` lines after checking equivalent rules and exceptions. Append just those lines on the owner's separate yes. Setup itself never edits an existing `.gitignore`. Leave all other skipped files unchanged and review every warning.

Include every setting and model, the optional skills and why, and `git init` if needed. For a skipped `AGENTS.md`, compare it with the Blueprint's rules and show the missing lines to append under a new heading. See `docs/ADOPTION.md` for the checks and merge steps.

Ask: "Shall I make exactly these changes?" Wait for setup and migration approval. Ask for separate approval for each merge in a later reply.

## 5. Set up

From the project root, with the real Blueprint path. Add `--skill NAME` once for each approved optional skill.

```shell
git init
python -I -S -B "<Blueprint folder>/scripts/setup.py" init --root .
```

Skip `git init` in an existing repository. Use the preview's options and check the output against the approved list. Then record the approved choices:

1. At the top of `docs/team-work/README.md`: the lead, the route and, if approved, the security app. In its table: the app and model for each role.
2. Set the model in each role file its table row uses, under `.claude/agents` for Claude or `.codex/agents` for Codex. Both builder rows use `team-builder`. Leave unused copies alone.
3. Fill in `docs/PROJECT-POLICY.md` with the approved answers. List unanswered items and keep UNCONFIGURED until the owner confirms the policy is complete. Record that confirmation and its date on the “Owner decisions and unresolved questions” line, then change the status to CONFIGURED.
4. For a skipped `AGENTS.md`, run the installed check from step 7. Append only the approved missing rules word for word under a new heading. Get separate approval for any further changes.
5. For every file you changed, its new hash under `files` in `team-manifest.json` (not under `shipped`; add an entry for a merged `AGENTS.md`):

   ```shell
   python -c "import hashlib,sys; print(hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest())" docs/team-work/README.md
   ```

Go to step 7.

## 6. Update

Follow "Update an installed project" in the Blueprint's `docs/ADOPTION.md` from its first step. Confirm no work is in progress and keep the project's `LAUNCHER` setting. Preserve a recoverable backup of the project, manifest, uncommitted work, job records and any matching outside launcher files and notes. A commit alone may be insufficient. Run the preview and explain what it lists:

```shell
python -I -S -B "<Blueprint folder>/scripts/setup.py" update --root . --preview
```

Show every creation, replacement, matching copy to record, hand merge and lock location in the preview. Include any outside records override. Get approval for that list, then repeat without `--preview`. If it prompts, answer `yes` only after the owner has approved that list. The updater records the hashes. Never type or paste one. For each hand merge, show the proposed edits and get a separate yes. After review, repeat the update command with `--record-merge PATH --preview` and then `--record-merge PATH` for each approved hand merge or model change. Get separate approval for any launcher reinstall.
If a required project document such as `CLAUDE.md` is missing and unlisted, use the separate `init` preview and approval in the update guide before step 7.

## 7. Check, then report
```shell
python -I -S -B "<Blueprint folder>/scripts/setup.py" check-installed --root . --manifest team-manifest.json
python -I -S -B "<Blueprint folder>/scripts/setup.py" check-memory
```

Both checks must pass. Review warnings and OPEN items. A complete model table lets the check set aside unused role copies. An unset or unreadable table makes it check both apps. If the check prints `OPEN:`, offer the recommended team again. Never ask for model IDs.

Confirm role loading, model support and permissions in a fresh session of each app in use because a running session does not pick up new role files. See `docs/INSTALLED-CHECK.md` for permission checks.

Report what was added, skipped or merged and mark anything unverified as pending. Do not declare the team ready while required settings or checks remain unresolved. Say that nothing is committed. Ask before committing. Do not start any task.

Afterwards the lead follows the project's `AGENTS.md` and `docs/team-work/README.md`. One whole job, step by step, is "A job by hand" in the Blueprint's `docs/GUIDE.md`.
