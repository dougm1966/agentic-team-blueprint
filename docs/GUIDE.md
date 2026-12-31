<div align="center">

# AGENTIC TEAM BLUEPRINT

### Turn an old, confusing AI setup into a team you can understand

**Written rules · Defined jobs · One shared memory · Templates for Claude Code and Codex**

[Start here](#start-here-your-next-step) · [The main story](#the-main-story-an-old-project-gets-a-fresh-start) · [Meet the team](#meet-the-team) · [Limits](#limits) · [What is coming](#where-this-is-going-coming-soon)

<table>
<tr>
<td align="center"><h2>6</h2>Team roles</td>
<td align="center"><h2>9</h2>Skills</td>
<td align="center"><h2>2</h2>Apps with templates</td>
<td align="center"><h2>7</h2>Scripts</td>
</tr>
</table>

**Status: the written framework and the check scripts exist. Loading the team inside Claude Code or Codex has not been tested yet.**

</div>

## What is this?

This repository is a kit of written instructions for building software with AI assistants.

An **AI assistant** (also called an **agent**) is a program such as Claude Code or Codex. It can read your files and change them when you ask.

A **repository** is a project folder that keeps the history of its changes.

The kit gives your assistant a way to work as a team: who plans, who builds, who checks, what needs your approval, and what gets written down.

The kit includes three checks and a job launcher. You decide when a job runs.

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

1. Get a copy of this repository. Keep it in its own folder, so it cannot overwrite your files. Check the [approved revision](ADOPTION.md) before setup.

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

4. Review the exact preview. Approve the setup and each proposed merge separately.

You do not need a new API key (a secret code that lets a program use a paid service). Your app can keep using the sign-in it already has.

A brand new project skips the audit. The assistant proposes a setup, and you approve it first.

<details><summary>Developer view: what onboarding does after you approve</summary>

Full steps: [docs/ONBOARDING.md](ONBOARDING.md) and [docs/ADOPTION.md](ADOPTION.md).

1. Run `init --preview` to list the exact additions and skips. After approval, run init with the same options without `--preview`. Get separate approval for each merge. Keep this guide and the templates in the Blueprint folder.
2. Init puts the selected templates where each app reads them.

   | From | To |
   | :--- | :--- |
   | `templates/claude/agents/` | `.claude/agents/` |
   | `templates/claude/skills/` | `.claude/skills/` |
   | `templates/codex/agents/` | `.codex/agents/` |
   | `templates/codex/skills/` | `.agents/skills/` |

   Keep `.agents/skills/` even for a Claude-only project. It holds the full text of each installed skill.
3. Replace `MODEL_ID_REQUIRED` in each role file the model table uses. Both builder rows use `team-builder`. Unused copies may keep the placeholder until needed. Choose a supported model before using any role, including during fallback.
4. Fill in [docs/PROJECT-POLICY.md](PROJECT-POLICY.md) with approved answers. List unanswered items and keep UNCONFIGURED until the owner confirms the policy is complete. Record the approval and date on the “Owner decisions and unresolved questions” line of that file, then update the manifest hash.
5. Never guess an `UNSET` setting; ask the owner. Review the hashes in `team-manifest.json` and run the [installed check](INSTALLED-CHECK.md).
6. Review all warnings and OPEN items. Verify role loading, model support and actual host permissions in a fresh session of each app in use before asking for approval for a pilot task.

Use [setup.py](ADOPTION.md) to preview setup and write the initial manifest. For an existing installation, run `python -I -S -B "<Blueprint folder>/scripts/setup.py" update --root PATH --preview` from the project root. Review additions, replacements, matching copies, hand merges and lock locations. Follow the [update instructions](ADOPTION.md#update-an-installed-project) to apply approved changes and record reviewed merges without entering hashes.

</details>

## What you can do today, and what is coming

| You want to... | Today | Status |
| :--- | :--- | :--- |
| Set up a team in a new project | [setup.py init](ADOPTION.md) | Tested in fixtures |
| Update approved team files | Outside update preview | [Preview and merge](ADOPTION.md#update-an-installed-project) |
| Check an old project before changing it | Read-only audit steps and report template | Available, not tried on a target project |
| Change an old project | Approval-gated migration steps | Available, not tried on a target project |
| Check that generated files match their source | `sync-team.py` | Script works and has unit tests |
| Keep project memory small | `check-memory.py` | Script works and has unit tests |
| Check installed roles, skills and hashes | `check-installed.py` | You approve the file list |
| Preview, run and check a job | `job.py` | [Start and finish a job](#start-and-finish-a-job) |
| See your setup as a visual report page | | (coming soon) |
| Build a team in one folder, `blueprint-team/` (coming soon) | | (coming soon) |
| Try the new team in a safe test copy | | (coming soon) |

## Meet the team

A **role** is a job with limits. There are six. You are the owner, above all of them.

```mermaid
flowchart TD
    O["YOU: goals and approvals"] --> M["MANAGER: plans and hands out work"]
    M --> A["ARCHITECT: hard decisions"]
    M --> B["BUILDER: makes the change"]
    M --> S["SECURITY AND PRIVACY REVIEWER: looks for risk"]
    M --> V["VERIFIER: checks that it works"]
    O --> U["AUDITOR: checks the team follows the rules"]
    U --> O
    U --> M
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
| Architect | Advises on hard design choices and, in the project's security app, security design | Change files or hand out work |
| Builder | Makes the approved change and tests it | Certify its own work |
| Security and privacy reviewer | Reviews the design and the real changes for risk | Fix what it reviews |
| Verifier | Checks the result against what you asked for in a fresh session using the active route | Fix the code it checks |
| Auditor | Checks, when you ask or on your schedule, whether the team followed the rules, and reports to you and the lead together | Change files or approve a build |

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
| auditor | `Read, Grep, Glob, Skill` |

- The launcher gives Claude builders and verifiers Bash only for the [checks named in the brief](#start-and-finish-a-job). Limit the shell with host permissions too.
- The launcher sets Codex sandbox and approval options. Check the actual host before use.
- "Must not" rules that are not covered by a tool list are instructions, not locks.

See [docs/PLATFORM-COMPATIBILITY.md](PLATFORM-COMPATIBILITY.md). That review compares against published documentation. It is not a runtime test.

</details>

## Skills: instructions for one kind of work

A **skill** is a short instruction file that a role loads when a job needs it.

The separate setup skill is outside the nine project skills. Init copies the first six skills below. Add others with `init --skill NAME` as described in [setup](ADOPTION.md#what-init-copies).

| Skill | What it covers |
| :--- | :--- |
| [Team governance](../canonical/skills/team-governance/SKILL.md) | Leading, file ownership, approvals, handoffs |
| [Engineering quality](../canonical/skills/engineering-quality/SKILL.md) | Small, focused changes and useful tests |
| [Security and privacy review](../canonical/skills/security-privacy-review/SKILL.md) | Permissions, data movement, secrets, risks |
| [Independent verification](../canonical/skills/independent-verification/SKILL.md) | Checking results with evidence |
| [Living documentation](../canonical/skills/living-documentation/SKILL.md) | Current records, memory upkeep, the learning loop |
| [Blueprint audit](../canonical/skills/blueprint-audit/SKILL.md) | Comparing what the team did with the project's records |
| [UI accessibility review](../canonical/skills/ui-accessibility-review/SKILL.md) | Keyboard use, focus, labels, contrast, screen sizes |
| [Existing-project audit](../canonical/skills/existing-project-audit/SKILL.md) | Reading an old setup and planning changes |
| [Repository care](../canonical/skills/repository-care/SKILL.md) | Branches, commit messages, stray files, releases; recommends cleanups for the owner to approve |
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
| [canonical/roles.json](../canonical/roles.json) | Six roles (`schema_version` 1) |
| `canonical/skills/*/SKILL.md` | Skill text |
| `templates/` | Generated files. Do not edit them by hand. |

How generation works:

- Claude agents are Markdown with a YAML header. Codex agents are TOML (a simple settings format).
- Codex gets a full copy of every skill.
- Claude preloads full copies of `team-governance` and `living-documentation` for every role. Other skills use a short **pointer** to `.agents/skills/<name>/SKILL.md`.

What the check does:

- Compares every generated file with what the sources would produce. Windows line endings are ignored.
- Fails on missing, changed or unexpected template files.
- Requires all nine skills and exactly six roles, and re-reads the generated TOML.

```shell
python -I -S -B scripts/sync-team.py
python -I -S -B scripts/sync-team.py --preview
```

The first command only reads. It exits with an error if something differs. `--preview` lists differences without failing on them. A `--write` option rebuilds the templates; use it only when you intend to change them.

New app formats can be added as adapters in the script. See [docs/SYNCHRONIZATION.md](SYNCHRONIZATION.md). Matching files do not prove that an app loads them correctly.

</details>

## Who leads

One app leads, plans and hands out work.

- Use the Builder row for ordinary builds. With --security yes, use the Security builder row and team-builder role, then a fresh, separate reviewer and verifier. All three use the security app named in the team guide, as do all security reviews. Label same-tool reviews "not cross-model" in the brief and report.
- If a provider flags a request, stop, tell the owner, and never reword or resend it.

- To switch, tell the assistant "Switch lead to Claude" or "Switch lead to Codex".
- For ordinary tasks, one app can build and check when it is your only app, or while the other is out of usage. Start fresh, use a stronger model for the check and label the work "not cross-model".
- No work is handed out until you have set the lead and the route.

<details><summary>Developer view: routing settings</summary>

The only live settings are five lines at the top of [docs/team-work/README.md](team-work/README.md):

```text
ACTIVE LEAD: UNSET
ACTIVE ROUTE: UNSET
SINGLE-APP FALLBACK: ON
SECURITY APP: Claude
LAUNCHER: OFF
```

Only the owner changes them. The launcher accepts `blended` and `single-app` routes. The same file holds the table of which model does which role. See [model choices](ADOPTION.md#model-choices) for the shared builder file and security routing. These are rules the assistant follows; no program switches apps for you.

</details>

## A job by hand

This is one whole job with the launcher off, which is the default. `T1` is the task folder name. The steps follow [AGENTS.md](../AGENTS.md) and the team guide; where those say more, they win. A task the small tasks rule covers (see "Small tasks" in AGENTS.md) may use that shorter fast lane instead.

**Before the first job.** [Setup](ADOPTION.md) is finished: the owner has set the lead and the route in `docs/team-work/README.md`, `docs/PROJECT-POLICY.md` is filled in, the role files name real models, the changed files' hashes are recorded, the installed check passes and the team files are committed. Helpers are started as the installed team roles (`team-builder`, `team-security-reviewer`, `team-verifier`), each in a fresh session that reads only its brief and the files it names. Before starting each one, look at the app's own usage display. Every helper returns its report as text and the lead saves it. Where a role file says `--security yes`, read it as "for security work". Run the commands from the project root.

1. **Brief.** The lead creates `docs/team-work/T1/evidence/` and copies `docs/team-work/BRIEF-TEMPLATE.md` from the Blueprint folder to `docs/team-work/T1/BRIEF.md`. It fills in the goal, the files the builder may change, the commands helpers may run, the numbered acceptance checks, the acceptance test files (on their own line, not among the builder's files), the documents to update and the stop conditions. If a role's row in the model table is still UNSET, the brief names the app and model the owner chose. The lead adds a line for the task to `docs/EXECUTION-CHECKLIST.md`, for example `- [ ] T1: greeting punctuation`. The owner approves the brief. For security work, the reviewer in step 4 also reads the brief now.
2. **Acceptance tests.** The lead copies the same template to `docs/team-work/T1/TESTS-BRIEF.md` for one job: write the tests. Its only allowed files are the test files, and it names the source files to read. For a bug fix, also allow `docs/team-work/T1/evidence/before-fix.txt`. Before implementation, run the new test and save its failing output there. If an automated test is impossible, record why, the reproduction steps and the observed failure instead. The lead starts a builder helper: "You are the team builder. Read `docs/team-work/T1/TESTS-BRIEF.md`. Write one test for each numbered acceptance check. Change only the files it allows. Return the list of test files as text."
3. **Build.** The lead starts the builder: "You are the team builder. Read `docs/team-work/T1/BRIEF.md` and the files it names. Change only the files it allows. You may run the acceptance tests, not edit them. Return as text: a dated line saying which brief you received, what you did, each check you ran with its result, and the documents that now need updating." The builder does not commit. The lead saves the answer as `docs/team-work/T1/RESULT.md`, then saves the evidence. Stage only the files the two briefs allow; staging makes new files show up:

   ```shell
   git add -- src/greet.py tests/test_greet.py
   git diff --cached --output=docs/team-work/T1/evidence/diff.txt -- src/greet.py tests/test_greet.py
   ```

4. **Review.** The lead starts the security and privacy reviewer: "You are the team security reviewer. Read `docs/team-work/T1/BRIEF.md`, `docs/team-work/T1/RESULT.md` and `docs/team-work/T1/evidence/diff.txt`. Change nothing. Return your findings as text and mark each one blocking or not." The lead saves the answer as `docs/team-work/T1/REVIEW.md`. After each blocking review, apply the stopping rules before another repair. After two failed reviews, consult the architect before rebuilding. After three failures from the same cause, stop, report each attempt and ask the owner. Otherwise, the builder fixes the problem, the lead saves fresh evidence and a fresh reviewer checks again. Continue only after a review with no blocking finding.
5. **Documents.** The lead makes the document updates the brief and the result name, and leaves the checklist line in place.
6. **Check.** For ordinary blended work the lead starts the verifier in the other provider's app. The brief says: "You are the team verifier. Read `docs/team-work/T1/BRIEF.md`, `RESULT.md`, `REVIEW.md` and `evidence/diff.txt` in the same folder. Run the acceptance tests and the commands the brief allows yourself. Read the documents the brief names and check they were updated. Change nothing. Return PASS or FAIL for each numbered acceptance check as text." The lead saves the answer as `docs/team-work/T1/VERIFICATION.md`. Three cases keep the verifier in the builder's app, in a fresh session on a stronger model, with "not cross-model" and the reason in the brief and the report: a one-app project, the other app out of usage while `SINGLE-APP FALLBACK` is `ON` (with it `OFF`, wait), and security work, which stays on the security app or waits for it.
7. **Finish.** A task is finished only with a review that has no blocking finding and a verification where every check is PASS. On FAIL, keep the checklist entry and apply the stopping rules before another attempt. The builder corrects authorized implementation problems and the lead corrects documentation problems. Refresh the evidence and repeat steps 4 to 6 with fresh helpers. On PASS the lead runs `git status --short --ignored` and compares the changed files with the briefs, adds the outcome to `docs/team-work/T1/RESULT.md`, removes the checklist line, runs the learning loop its role describes and the memory check below. It runs `git status -sb`: this shows unpushed commits only when the branch has an upstream; without one, report the push status as unknown. After the owner agrees to a commit, stage the final files again, including the task folder and updated documents, and read `git diff --cached` to confirm it holds only this task before committing.

   ```shell
   python -I -S -B "<Blueprint folder>/scripts/setup.py" check-memory
   ```

Nothing automatic confirms these steps happened. The launcher exists for people who want that enforced.

## Start and finish a job

**This section applies only when a project has turned the optional launcher on** (`LAUNCHER: ON` in its team guide). With the launcher off, the lead hands each helper a written brief and starts it fresh. A reviewer and then a verifier check the result against the brief using the active route. See [A job by hand](#a-job-by-hand). Setup, updates and the closing checks run through `scripts/setup.py` in the Blueprint folder and need no launcher.

### Trust model

- On Windows run these commands in PowerShell, not Command Prompt. Command Prompt can run a `python` file planted in the project.
- The owner trusts the host, a known-good idle Blueprint at installation, the outside Python interpreter and standard library, Git and the selected model programs. Use host permissions to protect program paths, settings, the per-user installation, its hashes and the outside notes and locks from job writes. The owner chooses the environment, job scope and security classification.
- Install only from a reviewed commit. The installer uses Git from outside the Blueprint, refuses uncommitted changes reported by Git and prints the commit it installs. Match that ID to the approved revision. An edit hidden by Git's `assume-unchanged` flag can still be installed. A clean status cannot prove review, detect ignored files or prevent edits during installation.
- The launcher disables `core.fsmonitor` on its Git calls. At return it compares `.git/config`, the `.git/hooks` tree and `.git/info/exclude` under the project root. Changes there stop the job. If the `.git/hooks` folder itself is a link, the launcher refuses to start the job. It does not inspect the rest of Git's private files or follow a worktree's `.git` file to another folder. Other Git settings could still make Git run a program with your rights before a change is reported. Confirm that your app blocks job writes to `.git` and any separate Git directory.
- Treat **every project file** as changeable during a job. This includes the Blueprint when it is the project, ignored files, scripts, role and model settings, the project manifest and job records. The owner approves the starting state. Project hashes help detect changes. A job that changes both a file and its project hash can change what another tool sees. Keep approved copies outside the project. The launcher never uses those hashes to select its own code.
- [Install once per user](ADOPTION.md) and run every command from the project root. The default entry is `$HOME/.agentic-team/launcher/v1/job.py`. An absolute `AGENTIC_TEAM_HOME` replaces `$HOME/.agentic-team`. Keep the installation and records outside **all** projects. The same rule applies to this Blueprint. Project script names are compatibility notices only in adopted projects. Never launch from them or reinstall from a working copy while jobs run.
- Every example uses `python -I -S -B` and a quoted outside path. `-I` excludes the current and script directories, user site and Python environment overrides such as `PYTHONPATH`. `-S` skips site startup and `-B` prevents bytecode writes. The outside entry checks its own bytes and the installed files against `hashes.json` before loading helpers. It compiles the checked source bytes directly, including the installed checker and its model-default reader. It never searches the project or Python caches for those files. On drift, stop and reinstall the trusted release. The entry itself and its hash list need host protection.
- Jobs may edit only their approved paths. The launcher compares snapshots and validates evidence. Host permissions must enforce what jobs can actually touch. **Code running with your own account rights is outside this guarantee.** A Claude job with `Check:` lines runs programs with your own rights, so it is outside this guarantee. Such programs can replace the verifier or its hashes, alter records or locks, invoke owner commands or keep running after the launcher exits. No hash check can authenticate the owner or prove an already replaced entry point ran honestly.

### Run a job

From the adopted project root, check [installation](ADOPTION.md), routing and usage. Use a unique job ID per task. Provide at least one `--skill` and one `--own`. Repeat as needed. Preview and start automatically include `team-governance` and `living-documentation` from the role. Finish requires both names and all other job skills in the report. Use relative paths with forward slashes. The lead classifies security once for the task. The example uses a Codex Builder for ordinary work. For security work use the owner-approved `SECURITY APP` for every role and every security review. For the default, `SECURITY APP: Claude`, use `--role builder --tool claude --security yes`. If the owner selects Codex, use `--tool codex` instead. The Security builder row must match that app's `team-builder` file. Both review rows must name that app for security work. A lead on the other app can start those jobs. An architect job needs the security app in the Architect row. A security manager job needs it as lead. Codex as the security app has only been checked with a stand-in for the model, not a real job.

```shell
python -I -S -B "$HOME/.agentic-team/launcher/v1/job.py" start --task T1 --job build --role builder --tool codex --skill engineering-quality --own src/item.py --brief docs/team-work/T1/BRIEF.md --security no
```

**Website release checklist**

- [ ] Inspect the upload list and public web directory. Team files must never be uploaded to or served by a website. Exclude `.claude`, `.codex`, `.agents`, `docs`, `scripts/job.py`, `team-manifest.json`, `memory-limits.json` and all other team files. Publish only the site output.
- [ ] Check that `docs/team-work/*/jobs/` stays private. Reports can describe weaknesses in full. Git ignore rules do not protect a website or remove already tracked files.

Preview records the prompt and argument list under `docs/team-work/T1/jobs/build/`. Codex lists MCP servers with plugins and other features off, disables only the names returned, then checks again for enabled servers and features. See [Codex settings](#codex-settings-and-programs). Check the preview and repeat with `--run`. A running job reserves its paths across tasks. Choose application paths such as `src`. The launcher refuses a path that includes or overlaps the manifest, team guide, launcher or any file listed in the manifest. For example, use a specific application script instead of all of `scripts`.

Ordinary jobs on different tasks can run together when their paths do not overlap. The launcher holds an operating-system lock for each run until it finishes writing the result. An `exit.json` file cannot release that lock. A stopped launcher releases its lock automatically. An unfinished comparison blocks all tasks until [the owner resolves the open run](#recover-an-open-run).

The launcher validates every `Check:` line before calling either tool. Only Claude builders and verifiers receive Bash permissions from these lines. Put one exact command per line in the brief and include only the checks that apply.

```text
Check: python -m unittest discover -s tests
Check: npm test
Check: npm run lint
Check: npm run typecheck
Check: git diff --check
```

After a Claude job with `Check:` commands returns, the launcher runs each of those commands itself and records the exit codes in `exit.json`. A check that fails, or that the launcher cannot start, fails the job whatever its report says. Files a check writes count as the job's changes. Codex jobs are not covered yet, and this has not been checked on a live job.

Without a `Check:` line the launcher omits Bash. Unsupported checks, absolute paths, parent traversal and linked paths stop preview. Claude receives `--setting-sources user,project` so it can find project agents and skills. It skips `.claude/settings.local.json`. In `.claude/settings.json`, keep only `permissions.deny` and `permissions.ask` as lists of strings. An empty object also works. Preview and launch name every refused key without printing values. Remove all other keys, including empty hooks or allow lists, and retry preview. Helpers, hooks, plugins and environment settings can run commands or change a job. User and managed policy can still affect permissions. The deny list covers Docker, Git commits and other repository changes, package installation and publishing, deletion and common network commands. Tests and project scripts can run other code. Check host permissions and isolate the work.

Claude's file rules are `Read(./**)` and, for roles that write, `Edit(./**)`. Every Claude job is also denied reading `.env` and `.env.*` files anywhere in the project, including `.env.example`. This deny rule has not been checked on a live installation yet, and Codex jobs have no matching rule, so keep real secrets out of the project folder where you can. They stop the file tools outside the project folder. Read rules also cover search, and edit rules cover new files. Commands from `Check:` lines are not limited by these rules.

**Run jobs with granted commands alone.** When a Claude builder or verifier gets a `Check:` command, wait for all other jobs to return before running it. While it runs, preview, start and finish tell you to wait and retry. Every job record it changes counts against it, even if it writes a matching note. The launcher also compares the project’s outside notes on return. It preserves new notes with an inactive `.untrusted-` suffix and stops the job. Keep these files for the owner to inspect. Restore any missing notes from a trusted backup. A brief that gives the role no shell access does not cause this restriction.

### Codex settings and programs

Codex launches stop if `.codex/config.toml` holds anything except `model`, `model_reasoning_effort`, `model_reasoning_summary` and `model_verbosity` as strings. `.codex/hooks.json` must be absent or an empty object, and `.codex/rules` must hold no files. The same applies to parent folders up to the Git root, because Codex reads them too. Move other settings to your own Codex settings. The team's `.codex/agents` files keep working. The launcher also passes `--ignore-rules`, turns hooks and web search off and clears extra writable folders. A Codex version that does not know the `hooks` feature stops the launch.

The launcher finds `git`, `claude` and `codex` once and uses their full paths. It refuses any copy inside the project, and any Python inside the project that runs the launcher or a `python` check. If your virtual environment is in the project folder, use one outside it. On Windows, `claude` and `codex` must be `.exe` programs.

**Jobs inherit your environment variables.** The launcher removes names that look like secrets, such as `GITHUB_TOKEN` or `DATABASE_URL`, and prints the removed names. It keeps the variables of the tool it starts, such as `ANTHROPIC_API_KEY` for Claude. A secret under an ordinary name still reaches the job, so start jobs from a terminal without secrets. A test that needs a removed variable must get it another way.

The launcher compares files at job start and return. Git supplies tracked files and untracked files it does not ignore. The general scan skips linked paths and dependency folders. Under `scripts/` and `.git/hooks/` the launcher walks every entry, including ignored caches, dependencies and empty directories. It records link targets without following them. It always includes `team-manifest.json`, the files it lists and the team guide, even when Git ignores them. Changes the comparison can see outside the job's scope block it unless a concurrent writer owns those paths. A later edit cannot erase a recorded violation.

A second Git listing finds `.gitignore` files even if they ignore themselves or sit in ignored folders. It skips ignored `.gitignore` files directly inside `.pytest_cache`, `.mypy_cache` and `.ruff_cache`. Tracked and normally visible files still count. The general scan also skips `.gitignore` files under `.venv` and `node_modules`. Other tools that create their own `.gitignore` outside the approved paths and these exceptions still stop the job.

A job can still hide new files by making Git ignore them, for example with a rule in an owned `.gitignore`. The comparison can see the rule change without seeing every file it hides. Before accepting work, run `git status --ignored` and check for unexpected files.

**Keep the launcher notes with your project backups.** The launcher records a fingerprint of each record it writes in `.agentic-team/records` in your user folder. You can set `AGENTIC_TEAM_LEDGER` to a different folder outside the project. Use the same location for every launcher. Leave the lock files in place. The operating system tracks which ones are held. Each project has its own folder there for notes, locks and `expected.json`. Older notes kept directly in the shared folder no longer count. See [upgrading](ADOPTION.md#update-an-installed-project) before switching versions.

**Archive old job folders only when every launcher is idle.** The first run after all returns and owner recoveries lists the records present. Never archive with an open run. The launcher adds each new record as it writes it. While any job runs, a missing, moved or changed record blocks new starts and finishes. Putting it back does not clear an observed problem. The returning job records it in `exit.json`, even if the record came back. Check all completed jobs named in the warning before relying on them. If a folder changed and the launcher cannot tell which file moved, check every file it names. If the outside list is missing or damaged, wait for all launchers to return, preserve the evidence and have the owner check the affected jobs and restore trusted records and notes. After the first dispatch, `expected.required` prevents rebuilding a lost list. Restore the trusted outside list before retrying.

The launcher uses the file list and bytes it checked to decide whether a job may start or finish. Preview, start and finish check the records for every task, even when idle. A record without a matching note cannot prove a pass. Keep personal notes outside `jobs/`. Preserve unexpected files for investigation. Restore the exact trusted records and notes before retrying. Never archive a required original to clear a stop. If it is lost, follow the [owner-approved fresh start](#owner-approved-fresh-start). A warning names potentially affected completed jobs on the task, including jobs that might still be valid.

**A hard stop holds until the owner confirms a decision.** Changes outside owned paths, a missing scope result or a damaged review stop that task. Changes to job records stop every task. A new job ID cannot clear a stop.

1. Wait for every job to return. Preserve evidence, check any named completions and restore trusted files. Stop any leftover processes.
2. The owner saves the printed object as `owner.json` in the named job folder, replacing `OWNER DECISION` with the actual decision. Keep the fingerprint of the stop unchanged.
3. Preview a new job on the stopped task without `--run`. The launcher repeats the records named in `exit.json` beside the confirmation command. Restore each expected original, including failed reviews. Preserve unexpected additions separately. Check the decision and the exact task and job. The owner runs the printed command while idle, for example `python -I -S -B "$HOME/.agentic-team/launcher/v1/job.py" confirm-owner --task T1 --job build --sha256 HASH`. It refuses confirmation if a named original is missing or differs from the outside list. Editing the decision requires fresh confirmation.
4. Retry while idle. Use a new ID for a failed job. Confirmation leaves that failure in place. A decision is never used while a job is running.

**IDs ignore case.** `T1` and `t1` are the same task on every system. Use the first spelling. Task and job IDs hold only English letters, digits, `-` and `_`. Owned paths must use full names, not Windows short names such as `FOLDER~1`.

**What comparisons cannot tell you.** They cannot reconstruct deleted evidence or identify which overlapping process made a change. Checks compare file contents, file identity and timestamps, including the timestamps on job folders. A change made and undone between checks can escape notice if it leaves no visible difference. Keep independent backups.

### Recover an open run

Before dispatch the launcher marks the task and job in the project’s outside `expected.json`. It keeps a separate mark for each overlapping job. It tries the record comparison even if the application snapshot fails. It clears its mark automatically only after both comparisons finish and the exit is saved. A failed snapshot, unreadable record tree, failed exit write or killed launcher can leave a mark behind. An idle lock alone never clears it.

1. Stop leftover processes and wait for all launchers. Preserve the project and outside evidence. Retry the refused operation to see the open task, job and changed paths. Until resolved, the old list still applies across tasks. Preview, dispatch, finish and update apply stay blocked.
2. Restore missing or changed records and notes from trusted copies. Preserve unexpected files outside the active folders. Check the work and any affected completions. If the evidence cannot be restored, keep this project stopped. Never reset the list by hand.
3. Retry. The owner saves the printed object as `owner.json` in the named folder and replaces `OWNER DECISION` with the actual decision. The stop fingerprint identifies the saved exit or, if none was saved, the original `running.json`.
4. Retry again, check the printed task, job and decision, then have the owner run the exact outside `confirm-owner` command. It checks the decision bytes and expected records again. A changed decision needs a new hash. Each confirmation resolves only the named mark. If the exit was missing the launcher records a failed exit. Resolve any other marks before finishing those jobs. Obtain fresh reviews for failed work.

On macOS and Linux a process with your rights may be able to delete an open lock file. This has not been tested. Always keep independent backups.

#### Owner-approved fresh start

If a job is cut off, for example by a restart, the project stays blocked until the owner completes recovery. If a record is lost and has no backup, there is no supported way to reopen that project's job history. Back up job records and launcher notes together.

1. Stop all launchers and leftover processes. Keep the original project blocked. Preserve it and its outside notes, locks and remaining evidence together. Never delete or rebuild the old list, invent missing records or mark the job passed.
2. Have the owner record what was lost, which completions are uncertain and every unresolved finding. Obtain explicit approval for a fresh start at a new project path and for the trusted source revision to use.
3. Start from that revision in a separate clean folder. Keep old job folders and notes out of it. Follow [adoption](ADOPTION.md), including the existing-project audit and approval. Verify the installed files, memory and permissions. The new path gets its own outside notes.
4. Carry forward unresolved findings. Repeat affected work and independent checks under new task and job IDs. Give old passes no credit. Have the owner accept the new evidence before resuming dependent work.

### Review and finish a job

Reviews are stricter. Everything inside the owned paths is hashed, including files Git ignores and `vendor`, `node_modules` or `venv` folders. Links are recorded by their target and not followed. Outside `scripts/` the only omissions are untracked Python caches, including `.pyc` files in `__pycache__`, and `.pytest_cache`, `.mypy_cache` and `.ruff_cache`. Clear them before a release. Own source folders, not whole apps, if tests or builds write files beside the source. Otherwise each run makes the review stale. Owned paths cannot hold another Git repository or job records.

The launcher also checks ignored settings. It records only names and modification times for `.env` and `.env.*`. It compares SHA-256 hashes for `.claude/settings*.json`, `.codex/config.toml`, `.codex/hooks.json` and `.codex/rules`. Changes to these files always count as outside scope, even inside owned folders. The exit record lists paths. Restoring the original state before return or preserving an environment file's timestamp can hide a change.

After return, update the status and handoff, write the review brief and start a fresh verifier with the same owned paths. For ordinary blended work use the other tool. For security work use `--security yes` throughout. Run separate fresh verifier and security-reviewer jobs on the owner-approved `SECURITY APP`. Use a stronger model than the builder for verification.

```shell
python -I -S -B "$HOME/.agentic-team/launcher/v1/job.py" start --task T1 --job check --role verifier --tool claude --skill independent-verification --own src/item.py --brief docs/team-work/T1/CHECK.md --security no --review build --run
python -I -S -B "$HOME/.agentic-team/launcher/v1/job.py" finish --task T1 --job check
python -I -S -B "$HOME/.agentic-team/launcher/v1/job.py" finish --task T1 --job build
```

The launcher saves the reply as `report.json` in the job folder. It removes a single surrounding JSON code fence on success. A verifier might return this object.

```json
{"task":"T1","job":"check","skills":["team-governance","living-documentation","independent-verification"],"tests":[{"command":"python -m unittest","exit":0}],"verdict":"pass","blocking":[]}
```

For a reporting correction, keep the original and save the corrected JSON object in the project. A builder or reviewer must have returned a usable pass with matching IDs, test evidence and any required label. A passing replacement may only add omitted skill names, and only if the job used them. Every other field must match `report.json`. A reviewer's skill omission can be corrected this way. A builder that omits a required skill needs a new job. Repeated keys in a report are refused. An empty, prose, mismatched or incomplete review needs a recorded failure and a fresh review. Use a project-relative path. The report must hold the same `task` and `job` IDs as the job, so a report from another job is refused. A correction cannot turn a saved failure into a pass. A failing verdict, an open blocking finding or a failed test needs a new job.

```shell
python -I -S -B "$HOME/.agentic-team/launcher/v1/job.py" finish --task T1 --job check --report docs/team-work/T1/corrected.json
```

Use `"tests":[]` with a written `"no_tests"` reason when appropriate. Include `"label":"not cross-model"` for single-app and same-tool security reviews. Every test must exit 0. Preserve findings and evidence. Recorded blockers require a fresh review. Run finish for every review you start, including failed ones. The build cannot complete while a started review has no recorded finish. Finish records a crashed review as failed and closes a stale one. Both need a fresh review. For an open mark, follow [open run recovery](#recover-an-open-run). Only for an older missing exit without an open mark, first confirm the job stopped. The owner then saves `{"exit":1,"ended":0,"outside":null}` as `exit.json` in that job folder and runs finish. This exact hand-saved exit records a failure only. It cannot confirm other records. A killed review needs a fresh review. Finish checks the saved scope result and rechecks only owned content for changes. Edits and deletions there require a fresh review. Finish the builder after the reviews pass, then follow the project closing rules.

A handoff is not done until the receiver confirms it in writing: a dated line by the receiving role in the handoff record naming what it received. A receiver without write access states that line in its result, and the job that receives the result records it. The line reads `Received YYYY-MM-DD, <role>: <what was received>`. The launcher does not check it: it cannot tell which note in a free-text record is a handoff, who received it or whether the line is true, so a check would pass any dated line. The lead checks it.

Fast lane is manual. The active lead skips the separate builder brief, security review and separate reports only for eligible small tasks. One fresh verifier still checks the work and documents. Security work always uses the full process.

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
python -I -S -B "<Blueprint folder>/scripts/setup.py" check-memory
```

It only reads. It fails on a missing, empty or oversized file, a finished checkbox left in the active checklist, or a task-history heading in the status file. It also flags absolute user-folder paths in tracked documents. Check new and staged evidence yourself for names and machine details. Use `<repo>` for local paths. It warns at 80% of a limit. Change limits in [memory-limits.json](../memory-limits.json). Use `--root` to check another project folder.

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
- The launcher runs one job at a time per invocation. It relies on the lead for usage, security classification, honest reports and scope.
- Checks catch mistakes. A determined person can bypass them. They cannot judge conflicting instructions or prove review quality.
- The scripts are not a security sandbox. Run them only on folders you trust.
- No time or cost savings have been measured. No security certification is claimed.

## What has been tested

| Item | Evidence |
| :--- | :--- |
| Template match check and memory check | Run on this repository: both pass |
| Scripts | Python fixtures include fake CLI output. No real jobs run in tests. |
| Role loading in Claude Code or Codex | **Not verified** |
| Delegation, lead switching, permissions | **Not verified** |
| Adopting into a real project | **Not verified** |

<details><summary>Developer view: run the checks yourself</summary>

You need Python 3.11 or newer. On some systems the command is `python3`. After [installing the user copy](ADOPTION.md), run these from the trusted, idle Blueprint folder:

```shell
python -I -S -B scripts/sync-team.py
python -I -S -B "<Blueprint folder>/scripts/setup.py" check-memory
python -m unittest discover -s tests -v
python -I -S -B "<Blueprint folder>/scripts/setup.py" check-installed --help
```

No extra packages are needed.

`check-installed.py` checks paired roles, declared skills and approved file fingerprints. See [installed checks](INSTALLED-CHECK.md) and [validation](VALIDATION.md).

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
│   ├── setup.py            Previews, sets up, updates and checks projects
│   ├── sync-team.py        Builds and checks templates
│   ├── check-memory.py     Checks document size and upkeep
│   ├── check-installed.py  Checks roles, skills and approved copies
│   ├── job.py              Launcher source, never a project command
│   ├── launcher.py         Installed as the outside entry point
│   └── project-stub.py     Refusal notice for old commands
└── tests/                  Unit tests
```

More reading: [architecture](BLUEPRINT.md) · [knowledge index](KNOWLEDGE-INDEX.md) · [project status](PROJECT-STATUS.md) · [manager prompt](GOAL-PROMPT.md) · [template notes](../templates/README.md)

</details>

## License

[MIT License](../LICENSE). You may use, change and share it. It comes with no warranty.

---

<div align="center">

**Look first. Approve what you understand. Check the result.**

</div>
