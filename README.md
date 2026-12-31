<div align="center">

<img src="assets/banner.svg" alt="Agentic Team Blueprint: team members wearing name badges" width="100%">

[![Checks](https://github.com/dougm1966/agentic-team-blueprint/actions/workflows/checks.yml/badge.svg)](https://github.com/dougm1966/agentic-team-blueprint/actions/workflows/checks.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-ffd84d?style=for-the-badge)](LICENSE)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Claude Code](https://img.shields.io/badge/Claude_Code-supported-D97757?style=for-the-badge&logo=claude&logoColor=white)
![Codex](https://img.shields.io/badge/Codex-supported-000000?style=for-the-badge)
![Status: early](https://img.shields.io/badge/status-early-c8372d?style=for-the-badge)

### Stop vibe coding. Give your AI assistant a team, a process and a second opinion.

[🚀 Start](#start) · [👥 Team](#team) · [✅ What it does today](#today) · [🧱 What is enforced](#enforced) · [🔭 Roadmap](#soon) · [💡 Credits](#-ideas-this-is-built-on) · [📚 Full guide](docs/GUIDE.md)

</div>

> [!NOTE]
> 🚧 **Early version, honestly labeled (0.1.0).** The rules are in use on the author's own projects. The job launcher has 250+ automated tests and one recorded job on a real project; launcher jobs in Codex have **not been verified yet**. Every claim below says whether it is enforced, written or planned. See the [changelog](CHANGELOG.md).

## 👋 What is it?

A kit that makes an AI coding assistant work the way a careful senior engineering team works: **one plans, one builds, others check with fresh eyes, and you approve the important steps.**

It comes in two layers:

- **Written rules** that any assistant can follow: look before changing, stay in scope, prove the work, keep the project's records current.
- **An optional job launcher** that enforces the rules that matter most, for people who want stricter checks. It starts each helper with limited access, compares the project before and after, and refuses to finish a job that was not independently checked.

It needs no paid service of its own and no extra packages. The launcher is plain Python.

**Today every project gets the same team:** six roles and a set of nine skills, some of them optional. The team files go into your project's `.claude/` and `.codex/` folders, because that is where those apps look for them. A team designed for your project, kept in one folder, is [planned](#soon) and not built.

## 😩 The problems it is built for

| Without it | With it |
|:--|:--|
| One assistant writes the code and tells you it works | The builder never approves its own work. A fresh checker does |
| "I fixed it" with no proof | Every report says what was read, what was tested and what was not checked |
| A small request turns into a rewrite | Each job owns named files. A change outside them stops the job |
| A failing test gets quietly loosened | Tests are never weakened to pass. For risky work, the builder cannot touch the acceptance tests |
| A long chat forgets what was decided | Short jobs with written briefs and handoffs. Status is a picture of now, not a diary |
| The assistant deploys, deletes or spends without asking | Those steps need your yes |
| An old project full of stale AI notes | A read-only audit first. Nothing changes until you approve the plan |

<a name="start"></a>
<img src="assets/h-start.svg" alt="Start in 3 steps" width="100%">

**You need:** Git, Python 3.11 or newer, and Claude Code or Codex. On Windows, use PowerShell.

**1.** 📥 Get a copy, in its own folder:

```shell
git clone https://github.com/dougm1966/agentic-team-blueprint
```

**2.** 💬 Open your project in Claude Code or Codex and tell it where that folder is.

**3.** 📋 Paste this:

```text
Initialize the Agentic Team Blueprint for this project.
Investigate read-only first and follow the onboarding guide.
Ask for approval before changing files.
```

**Then** ✅ approve each setup step as it asks. The assistant checks the project, asks which models to use and previews the exact files before setup. Approve each merge into an existing file separately. Nothing else is installed. The job launcher is an optional extra you can [turn on later](docs/ADOPTION.md#optional-the-job-launcher).

**Prefer a skill?** For Claude Code, copy the whole [`blueprint-setup` folder](skills/blueprint-setup/SKILL.md) into `~/.claude/skills/`. For Codex, copy the whole `blueprint-setup` folder into `~/.agents/skills/`. Reopen Codex and confirm that `blueprint-setup` appears in its available skills before continuing. The Codex folder was confirmed on one Windows PC only. This setup skill is separate from the nine project skills. Keep this repository as a separate folder too, because the skill runs its setup script. Reopen Claude Code if you use it, open your project and say *“Set up the Blueprint in this project.”* The skill is a draft. It has been tried on practice projects, once in Codex, and not yet on a real project. The exact commands are in the [setup steps](docs/ADOPTION.md).

<a name="team"></a>
<img src="assets/h-team.svg" alt="Your team" width="100%">

| | Teammate | Job | Never |
|:-:|:--|:--|:--|
| 🧭 | **Manager** | Plans, hands out work, reports to you | Writes app code, except small tasks |
| 📐 | **Architect** | Advises on hard choices. Called before a new module, a data model change or a second failed review | Changes files |
| 🔨 | **Builder** | Makes the approved change | Approves its own work |
| 🔒 | **Reviewer** | Looks for security and privacy risk | Fixes what it reviews |
| ✅ | **Verifier** | Checks the result in a fresh session using the active route | Edits the code it checks |
| 🔎 | **Auditor** | Checks, when you ask or on your schedule, whether the team is following the rules, and reports to you and the lead together | Edits files or approves builds |

You are the **owner**. You approve scope, routing and every consequential step.

<a name="how"></a>
<img src="assets/h-how.svg" alt="How it works" width="100%">

<img src="assets/flow.svg" alt="1 Look: it only reads. 2 Tell: what it found. 3 You say yes, or you stop. 4 Change: only that. 5 Check: with fresh eyes." width="100%">

<a name="today"></a>
## ✅ What it does today

| Area | What you get | How it holds |
|:--|:--|:--|
| 🔍 **Look before you change** | A read-only audit of an existing project and a migration plan you approve | Written rule |
| 🧭 **Bounded jobs** | Every job has a brief, named files it may change, allowed checks and a stopping point | Launcher |
| ✋ **One writer at a time** | Two jobs cannot own overlapping files | Launcher |
| 🕵️ **Independent checking** | A job cannot finish without a separate, passing verifier job. For ordinary blended work, the verifier uses the other provider's app. With one app, an approved usage fallback or security work, the check uses a stronger model and is labelled "not cross-model" with the reason. Self-review is refused | Launcher |
| 🧪 **Honest testing** | Test what users can observe, pick the test by risk, never weaken a test to pass. Bug fixes save proof the bug existed | Written rule |
| 🛡️ **Protected acceptance tests** | For risky work a separate job writes the tests, and the builder's job stops if it changes them | Launcher, when set up that way |
| 🔒 **Security work** | A security job needs both a security reviewer and a verifier, on the app you name for security | Launcher |
| 🤫 **Secrets** | Claude jobs cannot read `.env` files. Variables that look like secrets are removed before a job starts | Launcher |
| ⚡ **Small tasks fast lane** | The lead makes a small, low-risk change itself. One fresh checker still checks it | Written rule |
| 🔁 **Either app can lead** | Say "Switch lead to Claude" or "Switch lead to Codex" | Written rule |
| 🧠 **A team that learns** | A six-step learning loop on every task: report a wrong instruction, collect it in a lessons queue, classify it, fix it in the one file that owns the rule, have someone else check the fix, close it. Rule changes wait for your approval. It learns from your project's own work, not from the internet | Written rule |
| 🗂️ **Memory that stays small** | Size limits on the documents every session reads | Check script |
| 🔄 **Named loops** | Twelve repeating loops, each with a trigger, an owner, a gate and a stop condition, [listed on one page](docs/LOOPS.md) | Written rule |
| 🧬 **One source for both apps** | Roles and skills are written once and generated for Claude Code and Codex | Check script |
| 📦 **Merged and pushed** | Finished work is reported, and a merge is recommended at a good stopping point | Written rule |
| 🧹 **Repository care** | An optional skill checks branches, commit messages, stray files and releases, and recommends cleanups for you to approve | Written rule |
| 🛑 **You stay in charge** | Deploying, deleting, spending, migrations and credentials need your yes | Written rule |

<a name="enforced"></a>
## 🧱 What is enforced, and what is not

**Enforced by the launcher, if you turn it on, for jobs it starts:**

- A job cannot start while the lead, the route or a model is unset.
- Read-only roles get read-only access. Shell commands are limited to the exact checks named in the brief.
- A change outside a job's own files stops the job until you decide what to do.
- A review that is missing, failed, out of date or written by the builder does not count.
- Job records are fingerprinted, so a changed or missing record is noticed.
- The launcher runs from outside your project and checks its own files before it runs.

**Not enforced:**

- **Written rules are instructions, not locks.** To really block an action, use your app's own permission settings.
- For a Claude Code job with `Check:` commands, the launcher reruns those commands itself and fails the job if one fails. For Codex jobs, and for tests not named as `Check:` commands, results are still what the assistant says it ran.
- The launcher is not a security sandbox. Read the [trust model](docs/GUIDE.md#trust-model) before relying on it.

## 🧩 Which apps it works with

| App | Written rules | Team roles | Job launcher |
|:--|:-:|:-:|:-:|
| **Claude Code** | ✅ | ✅ | ✅ |
| **Codex** | ✅ | ✅ | ✅ |
| Other assistants that read project files | ✅ | Not yet | Not yet |

Use the owner-approved `SECURITY APP` for the Security builder, every security review and verification of security work. Claude is the default. A Codex-only project needs the owner's approval to select Codex.

The Blueprint depends on the app, not the model inside it. Support for more apps is on the roadmap below.

## 🧾 What has been tested

| Item | Evidence |
|:--|:--|
| Launcher, checks and updates | 250+ automated tests, run on every push. They use real Git and a stand-in for the model |
| Generated roles and skills match their source | Checked on every push |
| In use on real projects | Team files found in ten of the author's own projects, at different stages of setup. Five have the full setup with the launcher; nine have task records. No independent results yet |
| A real launcher job in Claude Code | One recorded job on a real project. The launcher found a file written outside the job's allowed files and marked the job failed |
| A real launcher job in Codex | **Not verified yet** |
| The setup skill | Followed by fresh agents on four practice projects, and run once in the Codex app on a small practice project. Not yet used on a real project |
| Team roles loading in Codex | In that practice project a fresh Codex session started the verifier role by name, on the model set in its file, and listed the six project skills. What the helper may write was not tested |
| Team roles loading in Claude Code | **Not verified yet** for this version |
| Switching the lead between apps | **Not verified yet** |
| The audit and migration on a real project | Existing projects were adopted. Whether each followed the full written audit was **not checked** |
| Time, token or cost savings | **Not measured** |

<a name="soon"></a>
<img src="assets/h-soon.svg" alt="Coming soon" width="100%">

<img src="assets/soon.svg" alt="Coming soon, not built yet: a visual report, one blueprint-team folder, a safe test copy, and release and debugging skills." width="100%">

**Nothing in this section is built yet.** It is the plan, and it may change.

| Planned | What it would mean for you |
|:--|:--|
| 🧠 **A team designed for your project** | Read your code or your product requirements, then propose the roles and skills that project needs. Reuse the agents and skills you already have where they are good |
| 📁 **One `blueprint-team/` folder** | The team lives in one place, and the files each app needs are generated from it. Your existing files are not touched while you try it |
| 🌐 **More apps** | Google Gemini, xAI Grok and apps that reach many models through OpenRouter. First step: find out what each app supports |
| ▶️ **The launcher runs the checks for Codex jobs too** | Today it reruns them for Claude Code jobs only |
| 🚦 **Risk levels** | Work on logins, payments, databases or deploys is recognized and sent to the stronger process without anyone having to remember |
| 📊 **Visual report page** | One page showing what your project has, what conflicts and what is missing |
| 🧪 **Safe test copy** | Try the team on a copy of your project, without your secrets |
| ↩️ **Adopt with backup and restore** | Move the team into the real project, and undo it if needed |
| 🧰 **Release and debugging skills** | Proposed, not yet confirmed |

## 💡 Ideas this is built on

The Blueprint started as a different project and was rebuilt around one idea: an AI team's knowledge and rules should live in plain folders and files that a person can read. These are the ideas it draws on. Naming someone here credits their idea. It does not mean they endorse or are involved with this project.

| Idea | From | Where it shows up here |
|:--|:--|:--|
| **Folder structure as the architecture** | Jake Van Clief and David McDermott, [*Interpretable Context Methodology: Folder Structure as Agentic Architecture*](https://arxiv.org/abs/2603.16021) (2026) | The foundation. Roles, skills, briefs, handoffs and status are plain files in known folders |
| **Agents assume, overbuild and wander out of scope** | Andrej Karpathy, [notes on coding with agents](https://x.com/karpathy/status/2015883857489522876) | State assumptions, make the smallest change, stay inside the job's files |
| **Seven rules for senior engineers coding with AI** | theSeniorDev, [*How Senior Engineers code with AI: 7 Iron Rules*](https://www.youtube.com/watch?v=J9Mto-SW6VA) | Tests as specifications, independent checking, short jobs with handoffs, turning failures into safeguards |
| **Functional core, imperative shell** | Gary Bernhardt, the talk [*Boundaries*](https://www.destroyallsoftware.com/talks/boundaries) (2012) | Keep decisions in plain functions and input/output at the edges |
| **The test pyramid** | Described by [Martin Fowler](https://martinfowler.com/bliki/TestPyramid.html), who credits Mike Cohn | Background for the testing rules. The Blueprint picks tests by risk and does not prescribe a mix |
| **The lethal trifecta** | Simon Willison, [*The lethal trifecta for AI agents*](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/) (2025) | Jobs get limited access, secrets are withheld and outbound commands are blocked |
| **AGENTS.md** | An [open convention](https://agents.md/), stewarded by the Agentic AI Foundation under the Linux Foundation | The file every Blueprint project's rules live in |

<details>
<summary>🛠️ <b>Developer view</b></summary>

<br>

| Path | What it is |
|:--|:--|
| [`canonical/`](canonical/roles.json) | The one source for roles and skills |
| `templates/` | Generated Claude Code and Codex files |
| [`scripts/sync-team.py`](scripts/sync-team.py) | Builds and checks the templates |
| [`scripts/check-memory.py`](scripts/check-memory.py) | Keeps project documents small |
| [`scripts/check-installed.py`](scripts/check-installed.py) | Detects changed installed files |
| [`scripts/setup.py`](scripts/setup.py) | Sets up, updates and checks a project from this folder. No launcher needed |
| [`scripts/job.py`](scripts/job.py) | The optional job launcher: start, finish and update |
| [Per-user launcher](docs/ADOPTION.md) | [Preview, run and check jobs](docs/GUIDE.md#start-and-finish-a-job) |

Run these from this folder. None of them needs the launcher. To install the optional launcher, see [setup](docs/ADOPTION.md#optional-the-job-launcher).

```shell
python -I -S -B scripts/sync-team.py
python -I -S -B scripts/setup.py check-memory
python -m unittest discover -s tests -v
```

**Skills:** team governance, engineering quality, security and privacy review, independent verification, living documentation, blueprint audit, UI accessibility review, existing-project audit, repository care.

Read the [📚 full guide](docs/GUIDE.md) for limits, formats and test evidence.

</details>

> 🗣️ **Does it save tokens? Does it stop scope creep?** We have not measured it. Try it and [tell us](https://github.com/dougm1966/agentic-team-blueprint/issues).

<div align="center">

📄 [MIT License](LICENSE) · **Look first. Approve what you understand. Check the result.**

</div>
