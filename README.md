<div align="center">

<img src="assets/banner.svg" alt="Agentic Team Blueprint: a manager, architect, builder, reviewer and verifier wearing name badges" width="100%">

[![License: MIT](https://img.shields.io/badge/license-MIT-ffd84d?style=for-the-badge)](LICENSE)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Claude Code templates](https://img.shields.io/badge/Claude_Code-templates-D97757?style=for-the-badge&logo=claude&logoColor=white)
![Codex templates](https://img.shields.io/badge/Codex-templates-000000?style=for-the-badge)
![Status: early](https://img.shields.io/badge/status-early-c8372d?style=for-the-badge)

### Turn an old, confusing AI setup into a team you can understand

[🚀 Start](#start) · [👥 Team](#team) · [🔭 Coming soon](#soon) · [📚 Full guide](docs/GUIDE.md)

</div>

> [!NOTE]
> 🚧 **Early version.** The written rules and check scripts work. Loading the team inside Claude Code or Codex is **not tested yet**.

## 👋 What is it?

A kit of written instructions that helps your AI assistant work like a **team**: one plans, one builds, others check, and **you approve** the important steps.

Have an old project with messy notes? The assistant **looks first**, tells you what it found, and changes nothing until you say yes.

<a name="start"></a>
<img src="assets/h-start.svg" alt="Start in 3 steps" width="100%">

**You need:** Git, Python 3.11 or newer, and Claude Code or Codex. Security work runs on one app you choose. It ships set to Claude Code, because Codex has flagged security reviews. On Windows, use PowerShell.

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

**Then** ✅ approve each setup step as it asks. The assistant looks at your project first, then installs the job launcher once for your user account, copies the team files into the project, and asks which model each role uses. The exact commands are in the [setup steps](docs/ADOPTION.md).

<a name="team"></a>
<img src="assets/h-team.svg" alt="Your team" width="100%">

| | Teammate | Job | Never |
|:-:|:--|:--|:--|
| 🧭 | **Manager** | Plans, hands out work, reports to you | Writes app code, except small tasks |
| 📐 | **Architect** | Advises on hard choices | Changes files |
| 🔨 | **Builder** | Makes the approved change | Approves its own work |
| 🔒 | **Reviewer** | Looks for security and privacy risk | Fixes what it reviews |
| ✅ | **Verifier** | Checks the result with fresh eyes | Edits the code it checks |

<a name="how"></a>
<img src="assets/h-how.svg" alt="How it works" width="100%">

<img src="assets/flow.svg" alt="1 Look: it only reads. 2 Tell: what it found. 3 You say yes, or you stop. 4 Change: only that. 5 Check: with fresh eyes." width="100%">

### ✨ What you get today

- 🔍 **Look before you change:** a read-only audit of an old project
- 🔁 **Either app can lead:** say "Switch lead to Claude" or "Switch lead to Codex"
- 🧠 **A team that learns:** wrong instructions get reported and fixed
- 🗂️ **Memory that stays small:** status is a picture of now, not a diary
- 🛑 **You stay in charge:** deploying, deleting and spending need your yes

These are written instructions, not locks. To really block an action, use your app's own permission settings. Switching leads and the audit of an old project have not been tested on a real project yet.

<a name="soon"></a>
<img src="assets/h-soon.svg" alt="Coming soon" width="100%">

<img src="assets/soon.svg" alt="Coming soon, not built yet: a visual report, one blueprint-team folder, a safe test copy, and release and debugging skills." width="100%">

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
| [Per-user launcher](docs/ADOPTION.md) | [Preview, run and check jobs](docs/GUIDE.md#start-and-finish-a-job) |

Run these from this folder. The second line installs the launcher for your user account, and the third needs it.

```shell
python -I -S -B scripts/sync-team.py
python -I -S -B scripts/sync-team.py --install-launcher
python -I -S -B "$HOME/.agentic-team/launcher/v1/job.py" check-memory
python -m unittest discover -s tests -v
```

**Skills:** team governance, engineering quality, security and privacy review, independent verification, living documentation, UI accessibility review, existing-project audit.

Read the [📚 full guide](docs/GUIDE.md) for limits, formats and test evidence.

</details>

> 🗣️ **Does it save tokens? Does it stop scope creep?** We have not measured it. Try it and [tell us](https://github.com/dougm1966/agentic-team-blueprint/issues).

<div align="center">

📄 [MIT License](LICENSE) · **Look first. Approve what you understand. Check the result.**

</div>
