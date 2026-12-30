---
name: blueprint-setup
description: Set up or update the Agentic Team Blueprint in the current project. Use when the owner says "set up the Blueprint in this project", "add the agent team here" or "update the Blueprint team". Looks at the project first, asks a few questions, shows one list, waits for one yes, then adds a team suited to the project. Works in Claude Code and Codex.
---

# Set up the Blueprint in this project

DRAFT. Followed by test agents on two throwaway projects; not yet tried on a real project or in the Codex app.

You are giving the owner's project a small AI team with written rules. The owner may not be a programmer: ask few questions, use plain words, show one clear list and wait for one yes.

## Rules that never bend

- Look first. Write, move or delete nothing until the owner says yes to the exact list.
- Never overwrite or delete the project's own agents, skills, instructions or records. Never edit a file setup skipped without a separate yes for that merge.
- Never install the job launcher or other software on the user account. The launcher is an optional extra the owner can ask for later.
- Never read or print secrets, such as `.env` files or app settings that hold keys.
- Never guess a setting. Ask.

## 1. Check the tools and find the two folders

- Confirm Git and Python 3.11 or newer run on this computer. If not, stop and say what is missing.
- The project is the folder the owner has open. Confirm its path.
- The Blueprint folder is a separate, complete copy of the `agentic-team-blueprint` repository, outside the project. If there is none, ask before cloning one. It must be a clean Git checkout: `git status --short` there prints nothing. From that folder run `python -I -S -B scripts/sync-team.py --check`. Stop if either check fails.
- In PowerShell, start each group of commands with `Set-Location` to the folder they run in.

## 2. Look at the project, changing nothing

- What is it? Read the README, the main source folders, the dependency files and the test setup. For an empty project, ask what it will be.
- Is it a Git repository? Are there uncommitted changes?
- Is the Blueprint already here? Look at `team-manifest.json` and the team files together (`AGENTS.md`, `docs/team-work/`, `.claude/agents`, `.codex/agents`, `.agents/skills`).
- Does it have its own agents, skills or instruction files?

Then choose one path:

- **Empty or brand new project:** go to step 3.
- **Blueprint installed and its files agree with the manifest:** this is an update. Go to step 6.
- **Anything else** (existing code, instructions, agents, skills or team records; a damaged or partial Blueprint; or you are unsure): follow `docs/EXISTING-PROJECT-AUDIT.md` in the Blueprint folder first. Show the owner its report and get a yes for the exact changes before changing anything. Keep what is useful in what they already have. Then continue at step 3 with the approved plan.

## 3. Ask the owner, in one go

1. Which apps do you use here: Claude Code, Codex or both? Which one leads?
2. Which model should each role use? Offer a recommendation to approve, so they need not know the roles: a strong model for the manager, architect, security reviewer and verifier; a cheaper one for the builder and security builder; and for the Auditor, with one app, a different model from the manager's.
3. What needs your approval in this project, and how are its tests run?

Work out the rest yourself and say it in the list:

- **One app:** route `single-app`. The verifier uses a stronger model than the builder. Security work is done by the app named as `SECURITY APP`, which ships as Claude, so a Codex-only owner must approve naming Codex there and in the table's Security builder row, or security work waits.
- **Both apps:** route `blended`. Put the verifier in the other app from the builder and the Auditor in the other app from the lead. Security work goes to the security app.
- **Optional skills that fit this project.** Every project gets six roles and six skills. Recommend each of these only where it fits, and say why: `ui-accessibility-review` for a project with screens or pages; `repository-care` for a repository other people will see; `existing-project-audit` for a project that had its own team. The Blueprint does not yet design custom roles. Say so, and list the project's own agents and skills that stay in use.

## 4. Show one list and wait for a yes

Show, in plain words:

- What setup adds, about 39 files plus two for each optional skill: `AGENTS.md`, `CLAUDE.md`, `.gitignore`, `memory-limits.json`, `team-manifest.json`, a notice file at `scripts/job.py`, nine documents under `docs/`, six roles each in `.claude/agents` and `.codex/agents`, and six skills each in `.claude/skills` and `.agents/skills`. Setup has no preview, so name these groups.
- Which of those already exist here. Setup skips them and leaves them unchanged.
- If the project has its own `AGENTS.md`: that you will add the Blueprint's team rules at the end of it under a new heading, changing none of the owner's wording. The installed check fails without them.
- Every setting and model you will record, the optional skills and why, and `git init` if needed.

Ask: "Shall I make exactly these changes?" Wait.

## 5. Set up

From the project root, with the real Blueprint path. Add `--skill NAME` once for each approved optional skill.

```shell
git init
python -I -S -B "<Blueprint folder>/scripts/setup.py" init --root .
```

Skip `git init` in an existing repository. Then record the approved choices:

1. At the top of `docs/team-work/README.md`: the lead, the route and, if approved, the security app. In its table: the app and model for each role.
2. The model line in each role file of the apps in use: `.claude/agents` for Claude, `.codex/agents` for Codex. Leave the other app's files as they are.
3. `docs/PROJECT-POLICY.md`: the lines the owner has answered. Leave the others and its status line as they are, and report the file as unfinished.
4. An existing `AGENTS.md` that setup skipped: run the installed check from step 7, and add each rule it reports missing, word for word, at the end of the file under a heading such as `## Agentic Team Blueprint rules`.
5. For every file you changed, its new hash under `files` in `team-manifest.json` (not under `shipped`; add an entry for a merged `AGENTS.md`):

   ```shell
   python -c "import hashlib,sys; print(hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest())" docs/team-work/README.md
   ```

Go to step 7.

## 6. Update

Follow "Update an installed project" in the Blueprint's `docs/ADOPTION.md` from its first step. In short: confirm no work is in progress, keep a backup the owner can restore (a commit is enough), and note the project's `LAUNCHER` setting so it stays as it is. Run the preview, which writes nothing, and explain what it lists:

```shell
python -I -S -B "<Blueprint folder>/scripts/setup.py" update --root . --preview
```

Applying the update writes a lock file in the project and one small guard file under `~/.agentic-team/records/` on the user account. Say so in the list and get a yes before running the same command without `--preview`. Files marked "Merge by hand" keep the project's content; merge them with the owner. If the project uses the launcher and it needs reinstalling, stop and get a separate yes.

## 7. Check, then report

```shell
python -I -S -B "<Blueprint folder>/scripts/setup.py" check-installed --root . --manifest team-manifest.json
python -I -S -B "<Blueprint folder>/scripts/setup.py" check-memory
```

Both must say PASS. An `OPEN` line about models lists roles with no model in either app's files and may suggest one; it is only a suggestion. It is fine when the only files still holding `MODEL_ID_REQUIRED` belong to an app the owner does not use. Anything else is unfinished. Ask the owner to confirm their app lists the team roles (in Claude Code, `/agents`).

Report in a few lines: what was added, what was left alone, what is unverified or still to decide, and that nothing is committed. Do not call the team ready while a required setting or check is open. Ask before committing. Do not start any task.

Afterwards the lead follows the project's `AGENTS.md` and `docs/team-work/README.md`. One whole job, step by step, is "A job by hand" in the Blueprint's `docs/GUIDE.md`.
