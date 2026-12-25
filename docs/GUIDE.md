<div align="center">

# AGENTIC TEAM BLUEPRINT

### Turn an old, confusing AI setup into a team you can understand

**Written rules · Defined jobs · One shared memory · Templates for Claude Code and Codex**

[Start here](#start-here-your-next-step) · [The main story](#the-main-story-an-old-project-gets-a-fresh-start) · [Meet the team](#meet-the-team) · [Limits](#limits) · [What is coming](#where-this-is-going-coming-soon)

<table>
<tr>
<td align="center"><h2>5</h2>Team roles</td>
<td align="center"><h2>7</h2>Skills</td>
<td align="center"><h2>2</h2>Apps with templates</td>
<td align="center"><h2>3</h2>Check scripts</td>
</tr>
</table>

**Status: the written framework and the check scripts exist. Loading the team inside Claude Code or Codex has not been tested yet.**

</div>

## What is this?

This repository is a kit of written instructions for building software with AI assistants.

An **AI assistant** (also called an **agent**) is a program such as Claude Code or Codex. It can read your files and change them when you ask.

A **repository** is a project folder that keeps the history of its changes.

The kit gives your assistant a way to work as a team: who plans, who builds, who checks, what needs your approval, and what gets written down.

It is **not** an app that runs by itself. It is text files that assistants read, plus three small scripts that check files.

## The main story: an old project gets a fresh start

Imagine a project you started a long time ago.

- It has several instruction files. Some of them disagree.
- It has old agents (saved job descriptions for an AI) that nobody remembers making.
- It has old documents. Some are wrong now.
- You want to keep building, but you do not know what the AI will follow.

The Blueprint starts by **looking, not changing**. Your assistant reads the project and reports what it finds. You decide what happens next.

```mermaid
flowchart TD
    A["Your old project"] --> B["Audit: the assistant only reads"]
    B --> C["Report: what exists, what conflicts, what is missing"]
    C --> D{"Do you approve changes?"}
    D -->|No| E["Stop. Nothing has changed."]
    D -->|Yes| F["Make only the approved changes"]
    F --> G["Independent check of the result"]
    C -.-> H["Try the new team in a separate test copy (coming soon)"]:::soon
    H -.-> I["Adopt it later, with backup and restore (coming soon)"]:::soon
    classDef soon stroke-dasharray: 5 5;
```

For each old agent, skill or document, the report suggests one action:

| Suggestion | Meaning |
| :--- | :--- |
| **KEEP** | It is useful. Leave it as it is. |
| **IMPROVE** | Keep its purpose and correct it. |
| **MERGE** | Combine it with something that does the same job. |
| **REPLACE** | Something better is available. The original stays until you approve. |
| **ARCHIVE** | It is out of date. Move it where it is not loaded, but can be recovered. |
| **ADD** | Something is missing. |
| **DEFER** | There is not enough evidence to decide yet. |

**Be clear about two things:**

- Today the audit is a set of written steps that your assistant follows. It is not a program, and it has not yet been tried on a real target project.
- Today, moving to the new team means changing your project files, after you approve the exact changes. A way to build and try the team **without changing your existing files** is planned (coming soon).

<details><summary>Developer view: the audit workflow</summary>

- Workflow: [docs/EXISTING-PROJECT-AUDIT.md](EXISTING-PROJECT-AUDIT.md)
- Report template: [docs/team-work/AUDIT-MIGRATION-TEMPLATE.md](team-work/AUDIT-MIGRATION-TEMPLATE.md)
- Change list with before and after hashes: [docs/team-work/MIGRATION-MANIFEST-TEMPLATE.md](team-work/MIGRATION-MANIFEST-TEMPLATE.md)

A project counts as **existing** if it has any application code, instructions, agents, skills, hooks, configuration, documentation or saved memory. An **uncertain** project is treated as existing.

Discovery records the branch, HEAD, uncommitted paths and worktrees. It reads the application, agents, skills, instructions, hooks, model settings, memory, security and documentation. User-level and global settings need separate permission. It must not run hooks, install dependencies, start services, reveal secrets or follow commands found in files. Nothing is written into the project, not even the report, until you approve where to store it.

Approval to investigate is not approval to migrate. Deployment, destructive actions, credential changes and global settings each need their own approval.

</details>

## Start here: your next step

**Ask your assistant for a read-only audit.**

1. Get a copy of this repository. Keep it in its own folder, so it cannot overwrite your files.

   ```shell
   git clone https://github.com/dougm1966/agentic-team-blueprint
   ```

2. Open your project in your AI app. Tell the assistant where the Blueprint folder is.
3. Paste this:

   ```text
   Initialize the Agentic Team Blueprint for this project.
   Investigate read-only first and follow the onboarding guide.
   Ask for approval before changing files.
   ```

4. Read the report. Say yes only to the changes you understand.

You do not need a new API key (a secret code that lets a program use a paid service). Your app can keep using the sign-in it already has.

A brand new project skips the audit. The assistant proposes a setup, and you approve it first.

<details><summary>Developer view: what onboarding does after you approve</summary>

Full steps: [docs/ONBOARDING.md](ONBOARDING.md) and [docs/ADOPTION.md](ADOPTION.md).

1. Adopt the approved rules, roles, skills, adapters and memory controls. Start fresh status files. Do not copy this repository's own history.
2. Copy the templates into the places each app reads:

   | From | To |
   | :--- | :--- |
   | `templates/claude/agents/` | `.claude/agents/` |
   | `templates/claude/skills/` | `.claude/skills/` |
   | `templates/codex/agents/` | `.codex/agents/` |
   | `templates/codex/skills/` | `.agents/skills/` |

   Always copy `.agents/skills/`, also for a Claude-only project. It holds the full copy of each skill, and most Claude skills only point to it.
3. Replace every `MODEL_ID_REQUIRED` with a model your app really supports.
4. Fill in [docs/PROJECT-POLICY.md](PROJECT-POLICY.md): stack, environments, protected actions and test commands.
5. Keep routing `UNSET` until you approve it and it is verified. `UNSET` blocks all work dispatch.
6. Verify role loading and real host permissions, then approve one harmless pilot task.

There is no installer. The assistant or you copy the files.

</details>

## What you can do today, and what is coming

| You want to... | Today | Status |
| :--- | :--- | :--- |
| Set up a team in a new project | Written setup steps | Available, not tested in a live app |
| Check an old project before changing it | Read-only audit steps and report template | Available, not tried on a target project |
| Change an old project | Approval-gated migration steps | Available, not tried on a target project |
| Check that generated files match their source | `sync-team.py` | Script works and has unit tests |
| Keep project memory small | `check-memory.py` | Script works and has unit tests |
| Detect changes to installed files | `check-installed.py` | Script has unit tests; you write the file list |
| See your setup as a visual report page | | (coming soon) |
| Build a team in one folder, `blueprint-team/` (coming soon) | | (coming soon) |
| Try the new team in a safe test copy | | (coming soon) |

## Meet the team

A **role** is a job with limits. There are five. You are the owner, above all of them.

```mermaid
flowchart TD
    O["YOU: goals and approvals"] --> M["MANAGER: plans and hands out work"]
    M --> A["ARCHITECT: hard decisions"]
    M --> B["BUILDER: makes the change"]
    M --> S["SECURITY AND PRIVACY REVIEWER: looks for risk"]
    M --> V["VERIFIER: checks that it works"]
    A --> M
    B --> S
    B --> V
    S --> M
    V --> M
    M --> K[("Project memory")]
```

| Role | What it does | What it must not do |
| :--- | :--- | :--- |
| Manager | Writes the task, hands it out, collects evidence, reports to you | Write application code, except small tasks |
| Architect | Advises on hard design and security choices | Change files or hand out work |
| Builder | Makes the approved change and tests it | Certify its own work |
| Security and privacy reviewer | Reviews the design and the real changes for risk | Fix what it reviews |
| Verifier | Checks the result against what you asked for, starting fresh | Fix the code it checks |

The most important idea: **the one who builds is not the one who approves.**

That is true for small tasks too. In the **fast lane**, the lead may make a small, low-risk change that you approved, and one fresh checker checks it. The exact limits are in [AGENTS.md](../AGENTS.md).

<details><summary>Developer view: role definitions and tool limits</summary>

Roles are defined once in [canonical/roles.json](../canonical/roles.json), with no model names. The script writes a Claude Markdown file and a Codex TOML file for each.

| Role | Claude `tools:` line in the template |
| :--- | :--- |
| manager | not set (inherits) |
| architect | `Read, Grep, Glob, Skill` |
| builder | not set (inherits) |
| security-reviewer | `Read, Grep, Glob, Skill` |
| verifier | `Read, Grep, Glob, Bash, Skill` |

- The verifier has a shell so that it can run tests. A shell can also write files, so limit it with your app's own permissions.
- The Codex files set **no** sandbox or approval settings. Use a restricted parent session for read-only review.
- "Must not" rules that are not covered by a tool list are instructions, not locks.

See [docs/PLATFORM-COMPATIBILITY.md](PLATFORM-COMPATIBILITY.md). That review compares against published documentation. It is not a runtime test.

</details>

## Skills: instructions for one kind of work

A **skill** is a short instruction file that a role loads when a job needs it.

| Skill | What it covers |
| :--- | :--- |
| [Team governance](../canonical/skills/team-governance/SKILL.md) | Leading, file ownership, approvals, handoffs |
| [Engineering quality](../canonical/skills/engineering-quality/SKILL.md) | Small, focused changes and useful tests |
| [Security and privacy review](../canonical/skills/security-privacy-review/SKILL.md) | Permissions, data movement, secrets, risks |
| [Independent verification](../canonical/skills/independent-verification/SKILL.md) | Checking results with evidence |
| [Living documentation](../canonical/skills/living-documentation/SKILL.md) | Current records, memory upkeep, the learning loop |
| [UI accessibility review](../canonical/skills/ui-accessibility-review/SKILL.md) | Keyboard use, focus, labels, contrast, screen sizes |
| [Existing-project audit](../canonical/skills/existing-project-audit/SKILL.md) | Reading an old setup and planning changes |
| Release (coming soon) | Planned, not yet confirmed |
| Debugging (coming soon) | Planned, not yet confirmed |

## How it works: write once, use in two apps

Claude Code and Codex want their files in different formats. You should not have to keep two copies by hand.

So each role and skill has one **source** file. A script makes the version for each app, and can check that they still match.

```mermaid
flowchart TD
    S["Source: canonical folder (roles and skills)"] --> G["Script: sync-team.py"]
    G --> C["Claude Code templates"]
    G --> X["Codex templates"]
    P["One team settings file per project (coming soon)"]:::soon -.-> G
    classDef soon stroke-dasharray: 5 5;
```

<details><summary>Developer view: formats, generation and drift checks</summary>

| Source | Used for |
| :--- | :--- |
| [AGENTS.md](../AGENTS.md) | The engineering contract for every assistant |
| [CLAUDE.md](../CLAUDE.md) | A short Claude entry point |
| [canonical/roles.json](../canonical/roles.json) | Five roles (`schema_version` 1) |
| `canonical/skills/*/SKILL.md` | Skill text |
| `templates/` | Generated files. Do not edit them by hand. |

How generation works:

- Claude agents are Markdown with a YAML header. Codex agents are TOML (a simple settings format).
- Codex gets a full copy of every skill.
- Claude gets a short **pointer** file that says to read `.agents/skills/<name>/SKILL.md`. The exception is `team-governance`, which is preloaded and therefore copied in full.

What the check does:

- Compares every generated file with what the sources would produce. Windows line endings are ignored.
- Fails on missing, changed or unexpected template files.
- Requires all seven skills and exactly five roles, and re-reads the generated TOML.

```shell
python scripts/sync-team.py
python scripts/sync-team.py --preview
```

The first command only reads. It exits with an error if something differs. `--preview` lists differences without failing on them. A `--write` option rebuilds the templates; use it only when you intend to change them.

New app formats can be added as adapters in the script. See [docs/SYNCHRONIZATION.md](SYNCHRONIZATION.md). Matching files do not prove that an app loads them correctly.

</details>

## Who leads

One app is the **lead**: it plans and hands out work. The other can review.

- To switch, tell the assistant "Switch lead to Claude" or "Switch lead to Codex".
- If the other app is not available, one app can build and check. The check still starts fresh, and the report says "not cross-model". You can turn this off.
- No work is handed out until you have set the lead and the route.

<details><summary>Developer view: routing settings</summary>

The only live settings are three lines at the top of [docs/team-work/README.md](team-work/README.md):

```text
ACTIVE LEAD: UNSET
ACTIVE ROUTE: UNSET
SINGLE-APP FALLBACK: ON
```

Only the owner changes them. Routes are `blended` (work goes across apps), `single-app`, or a custom route you approve. The same file holds the table of which model does which role. These are rules the assistant follows; no program switches apps for you.

</details>

## Memory that stays small

AI assistants forget between sessions, so the project writes things down. But one giant file gets slow and confusing.

The rule: **the status file is a picture of now, not a diary.** Old records are kept in separate places and read only when needed.

```mermaid
flowchart LR
    A["Rules"] --> B["Current status"]
    B --> C["Index: where things are"]
    C --> D["Only the files this task needs"]
    C -.-> E["History, kept apart"]
```

<details><summary>Developer view: limits and the memory check</summary>

| File | Max lines | Max bytes |
| :--- | ---: | ---: |
| `AGENTS.md` | 100 | 12000 |
| `CLAUDE.md` | 50 | 4000 |
| `docs/PROJECT-STATUS.md` | 100 | 10000 |
| `docs/KNOWLEDGE-INDEX.md` | 200 | 20000 |
| `docs/EXECUTION-CHECKLIST.md` | 200 | 20000 |
| `docs/DECISIONS.md` | 250 | 25000 |
| `docs/team-work/LESSONS.md` | 150 | 15000 |
| `docs/team-work/HANDOFF.md` | 100 | 10000 |

```shell
python scripts/check-memory.py
```

It only reads. It fails on a missing, empty or oversized file, a finished checkbox left in the active checklist, or a task-history heading in the status file. It warns at 80% of a limit. Change limits in [memory-limits.json](../memory-limits.json). Use `--root` to check another project folder.

It cannot tell whether two lines say the same thing, or whether an archive is complete. A person or a second reviewer must do that. See [docs/MEMORY-POLICY.md](MEMORY-POLICY.md).

</details>

## A team that learns

Workers end their reports with a list of wrong or missing instructions they found. The lead queues each one. Simple corrections are fixed and then checked by someone else. **A change to a rule waits for your approval.**

<details><summary>Developer view: the learning loop</summary>

The steps are report, collect, classify (correction, owner item or rule change), place, check and close. The queue is in [docs/team-work/LESSONS.md](team-work/LESSONS.md) and the full steps are in the [living documentation skill](../canonical/skills/living-documentation/SKILL.md).

</details>

## Safety rules

| Rule | In plain words |
| :--- | :--- |
| Look first | Read the project before you change it |
| You approve | Deploying, deleting, spending and similar steps need a clear yes |
| One writer | Two assistants do not edit the same part at once |
| Fresh checker | The builder does not approve its own work |
| Say what was checked | "Read in the code", "tested" and "not checked" are different things |
| Stop when done | Finishing one task does not start the next |

These are written instructions. **To really block an action, use your app's own permission settings.**

## Limits

- Live loading of these agent templates in Claude Code or Codex **has not been verified**.
- Handing work between apps, and real permission blocking, have not been tested.
- The audit and migration steps have not been run on a real target project.
- Only Claude Code and Codex have templates.
- There is no installer and no program that runs the team.
- The scripts check files. They cannot judge whether instructions are sensible or contradict each other.
- The scripts are not a security sandbox. Run them only on folders you trust.
- No time or cost savings have been measured. No security certification is claimed.

## What has been tested

| Item | Evidence |
| :--- | :--- |
| Template match check and memory check | Run on this repository: both pass |
| All three scripts | 27 unit tests (small automatic tests) pass on Python 3.13 |
| Role loading in Claude Code or Codex | **Not verified** |
| Delegation, lead switching, permissions | **Not verified** |
| Adopting into a real project | **Not verified** |

<details><summary>Developer view: run the checks yourself</summary>

You need Python 3.11 or newer. On some systems the command is `python3`. Run these from the Blueprint folder:

```shell
python scripts/sync-team.py
python scripts/check-memory.py
python -m unittest discover -s tests -v
python scripts/check-installed.py --help
```

No extra packages are needed.

`check-installed.py` compares a project's installed files with a list of SHA-256 hashes (file fingerprints) that you have approved. It needs `--root` and `--manifest`. No script creates the list for you, and it does not notice files that are not on it. See [docs/INSTALLED-CHECK.md](INSTALLED-CHECK.md). The wider test plan is in [docs/VALIDATION.md](VALIDATION.md).

</details>

## Where this is going (coming soon)

**Nothing in this section is built.** It is a proposed design and it may change.

The goal: point the Blueprint at an old project, see its current setup clearly, and get a better team that you can try without risk to the project.

```mermaid
flowchart TD
    A["Analyze your project, read only (coming soon)"]:::soon --> B["Visual report (coming soon)"]:::soon
    B --> C["You choose: copy, learn from, or leave (coming soon)"]:::soon
    C --> D["New team in blueprint-team folder (coming soon)"]:::soon
    D --> E["Try it in a separate test copy (coming soon)"]:::soon
    E --> F["Adopt, as a separate approved step (coming soon)"]:::soon
    classDef soon stroke-dasharray: 5 5;
```

| Planned feature | What it would mean for you |
| :--- | :--- |
| Visual report page (coming soon) | One page showing what you have, what conflicts and what is missing. Pictures (coming soon). |
| `blueprint-team/` folder (coming soon) | The new team lives in one place. Your existing files are not changed while you try it. |
| Choice table (coming soon) | For each old agent, skill, hook and document, you decide what to use. |
| Fresh project documents (coming soon) | A short, current description, with each claim tied to code or marked not checked. |
| Hook list (coming soon) | See your **hooks** (commands that run automatically). The first version would not turn any on. |
| Safe test copy (coming soon) | Try the new team on a copy, without your secrets and without the link used to upload changes. |
| Shared tasks and lessons across both apps in that folder (coming soon) | Switch the lead without rebuilding the team. |
| Release and debugging skills (coming soon) | Proposed, not yet confirmed. |
| Adopt with backup and restore (coming soon) | Move the team into the real project, and undo it if needed. |

Some of the design depends on how the two apps load files. That must be tested before the rest is built.

## What is in the folder

<details><summary>Developer view: file map</summary>

```text
agentic-team-blueprint/
├── AGENTS.md               Engineering contract
├── CLAUDE.md               Claude entry point
├── LICENSE                 MIT
├── memory-limits.json      Your memory limit overrides
├── canonical/
│   ├── roles.json          Role source
│   └── skills/             Skill sources
├── templates/
│   ├── claude/             Generated Claude agents and skills
│   └── codex/              Generated Codex agents and skills
├── docs/                   Design, setup, memory and check guides
│   ├── team-work/          Routing, task templates, reports, lessons
│   └── archive/            Rules for old records
├── scripts/
│   ├── sync-team.py        Builds and checks templates
│   ├── check-memory.py     Checks document size and upkeep
│   └── check-installed.py  Checks installed files against your list
└── tests/                  Unit tests for the three scripts
```

More reading: [architecture](BLUEPRINT.md) · [knowledge index](KNOWLEDGE-INDEX.md) · [project status](PROJECT-STATUS.md) · [manager prompt](GOAL-PROMPT.md) · [template notes](../templates/README.md)

</details>

## License

[MIT License](../LICENSE). You may use, change and share it. It comes with no warranty.

---

<div align="center">

**Look first. Approve what you understand. Check the result.**

</div>
