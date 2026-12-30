---
name: blueprint-setup
description: Set up or update the Agentic Team Blueprint in the current project. Use when the owner says "set up the Blueprint in this project", "add the agent team here" or "update the Blueprint team". Looks first, proposes a short list, waits for a yes, then adds the team's roles, skills and rules. Works in Claude Code and Codex.
---

# Set up the Blueprint in this project

DRAFT. Not yet reviewed or tried on a real project.

You are setting up a small AI team in the owner's project: six roles, nine skills and written rules. The owner approves every change. Speak plainly and keep lists short.

## Rules that never bend

- Look first, change nothing. Nothing is written, moved or deleted until the owner says yes to the exact list.
- Never overwrite or delete the project's own agents, skills, instructions or records. Setup skips files that exist.
- Never install the job launcher or anything else on the user account. The launcher is an optional extra the owner can ask for later.
- Never read or print secrets, such as `.env` files or app settings that hold keys.
- Never guess a setting. Ask the owner.

## 1. Find the two folders

- The project is the folder the owner has open. Confirm its path.
- The Blueprint folder is a separate copy of the `agentic-team-blueprint` repository, outside the project. If you cannot find one, ask the owner where it is. If they have none, ask before cloning it into a folder outside the project.
- Stop if the project folder is inside the Blueprint folder, or the other way round.

## 2. Look, without changing anything

Record what is there:

- Is it a Git repository? Are there uncommitted changes?
- `team-manifest.json` at the project root. If present, the Blueprint is already installed: this is an update.
- Existing `AGENTS.md`, `CLAUDE.md`, `.claude/agents`, `.claude/skills`, `.codex/agents`, `.agents/skills`, and any other team or agent files.
- Which apps the owner uses here: Claude Code, Codex or both.

## 3. Tell the owner what you found and what you propose

One short list:

- No team yet: the files setup will add, and the existing files it will leave alone.
- Blueprint already installed: run the update preview (step 5) and show its list. Files marked "Merge by hand" keep the project's own content.
- A different team already here: say what exists, that setup adds the Blueprint beside it and changes none of it, and that combining the two is a separate job the owner can ask for (the Blueprint's `docs/EXISTING-PROJECT-AUDIT.md`).

Then ask: "Shall I go ahead with exactly this list?" Wait for a yes.

## 4. New setup, after the yes

Run from the project root. Use the real Blueprint path in place of `<Blueprint folder>`.

```shell
git init
python -I -S -B "<Blueprint folder>/scripts/setup.py" init --root .
```

Skip `git init` if the project is already a repository. Then:

1. Ask the owner three things: which app leads (Claude or Codex), whether they use both apps (blended) or one (single-app), and which model each role uses in each app they use.
2. Record the answers: the lead and route lines at the top of `docs/team-work/README.md`; the model line in each role file under `.claude/agents` or `.codex/agents`; the same models in the guide's table.
3. Help the owner fill in `docs/PROJECT-POLICY.md`: the stack, the test commands, what needs approval.
4. For every listed file you changed, put its new hash under `files` in `team-manifest.json`:

   ```shell
   python -c "import hashlib,sys; print(hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest())" docs/team-work/README.md
   ```

## 5. Update, after the yes

```shell
python -I -S -B "<Blueprint folder>/scripts/setup.py" update --root . --preview
python -I -S -B "<Blueprint folder>/scripts/setup.py" update --root .
```

Show the preview before the second command. For files marked "Merge by hand", follow "Update an installed project" in the Blueprint's `docs/ADOPTION.md`, with the owner.

## 6. Check, then report

```shell
python -I -S -B "<Blueprint folder>/scripts/setup.py" check-installed --root . --manifest team-manifest.json
python -I -S -B "<Blueprint folder>/scripts/setup.py" check-memory
```

Both must say PASS. If one fails, show the owner the message and stop.

Report in a few lines: what was added, what was left alone, what the owner still has to decide, and that nothing is committed. Ask before committing the team files. Do not start any task.

## How work runs afterwards

The lead follows the project's `AGENTS.md` and `docs/team-work/README.md`. A whole job, step by step, is in "A job by hand" in the Blueprint's `docs/GUIDE.md`.
