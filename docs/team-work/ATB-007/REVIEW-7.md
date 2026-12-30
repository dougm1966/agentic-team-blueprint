<!-- Seventh independent check, of local commits e142fda and b0b3ac3, by a Codex session on a different provider, 2026-12-30. Copied; trailing spaces removed. -->

# ATB-007 — Independent recheck 7

Reviewed `77ff01a` through `e142fda`, excluding skills from Part A. Reviewed the setup skill separately at `b0b3ac3`.

| Review | Verdict |
|---|---|
| Part A — Previous corrections | **CHANGES NEEDED** |
| Part B — Setup skill | **CHANGES NEEDED** |

The previous corrections are nearly complete. The setup skill needs more work before a newcomer can safely use it independently.

# Part A — Recheck 7

## 1. Previous findings

| REVIEW-6 finding | Verdict | Evidence |
|---|---|---|
| Ordinary Claude build fallback | **FIXED** | `docs/team-work/README.md:44` |
| Verification when fallback is OFF | **FIXED** | `docs/GUIDE.md:324` |
| Test writer can save failing evidence | **FIXED** | `docs/GUIDE.md:314` |
| Restricted evidence diff and final staging inspection | **FIXED** | `docs/GUIDE.md:319,325` |
| Mandatory stopping points during repairs | **NOT FIXED** | `docs/GUIDE.md:322,325` |

The five previously resolved findings from REVIEW-5 remain resolved.

## 2. Required corrections

### A1. The repair loop can bypass both stopping points

`docs/GUIDE.md:322,325`
`AGENTS.md:15,23`

The new stopping instructions appear in step 7. Step 4 explicitly keeps repeating until the review has no blocking findings. A reader following that sequence might never reach step 7.

The architect must be consulted before another build following two failed reviews.

**Replace the final two sentences of step 4 with**

> After each blocking review, apply the stopping rules before another repair. After two failed reviews, consult the architect before rebuilding. After three failures from the same cause, stop, report each attempt and ask the owner. Otherwise, the builder fixes the problem, the lead saves fresh evidence and a fresh reviewer checks again. Continue only after a review with no blocking finding.

### A2. The new bug-fix instructions omit the manual evidence exception

`docs/GUIDE.md:314`
`docs/team-work/BRIEF-TEMPLATE.md:23`

The revised instruction requires a new automated test for every bug fix. The template explicitly permits documented reproduction when automation is impossible.

**Replace the bug-fix sentence with**

> For a bug fix, also allow `docs/team-work/T1/evidence/before-fix.txt`. Before implementation, run the new test and save its failing output there. If an automated test is impossible, record why, the reproduction steps and the observed failure instead.

### A3. The repair instruction assigns every failure to the builder

`docs/GUIDE.md:325`
`AGENTS.md:38`
`canonical/roles.json:32–33`

A failed documentation check belongs to the lead. The builder may have no permission to change those documents.

**Replace the sentence beginning “On FAIL” with**

> On FAIL, keep the checklist entry and apply the stopping rules before another attempt. The builder corrects authorized implementation problems and the lead corrects documentation problems. Refresh the evidence and repeat steps 4 to 6 with fresh helpers.

I found no further substantive disagreements in the changed lines against the five requested authorities.

PART A: CHANGES NEEDED

---

# Part B — Setup skill draft

## 1. What works

All named repository references exist at the reviewed revision. The setup entry point supports every advertised action.

| Command | Result |
|---|---|
| `git init` | Valid |
| `setup.py init --root .` | Supported |
| `setup.py update --root . --preview` | Supported |
| `setup.py update --root .` | Supported |
| `setup.py check-installed --root . --manifest team-manifest.json` | Supported |
| `setup.py check-memory` | Supported |
| Python SHA-256 calculation | Verified against PowerShell |

The optional launcher is unnecessary for these commands.

## 2. App compatibility

| Configuration | Assessment |
|---|---|
| Claude-only | Supported, but missing stronger-verifier instructions |
| Codex-only | Incomplete because the default security app remains Claude |
| Both apps | Supported, but required role assignments are insufficiently explained |

These are source findings. Native app execution was not tested.

## 3. Required corrections

### B1. There is no documented way to install the skill

`skills/blueprint-setup/SKILL.md:20–24`
`README.md:49–67`
`docs/GUIDE.md:95–108`

The existing instructions explain cloning the Blueprint and prompting an assistant. Neither explains installing `blueprint-setup` as a skill.

The skill is also absent from the locally recorded `origin/main` revision.

**Add to the README's Start section once published**

> Install the `blueprint-setup` skill from `dougm1966/agentic-team-blueprint`, path `skills/blueprint-setup`. For manual installation, copy that entire folder into `~/.claude/skills/` for Claude Code or `~/.agents/skills/` for Codex. Keep a separate, complete Blueprint repository copy for the setup scripts. Reopen your app, confirm the skill is available, open your project and say “Set up the Blueprint in this project.”

### B2. Existing projects can bypass the mandatory audit

`SKILL.md:26–43`
`docs/ADOPTION.md:3`
`docs/EXISTING-PROJECT-AUDIT.md:7–15,60–79`

The draft suggests installing beside an existing team. That bypasses the required migration review and can introduce duplicate agents or competing instructions.

**Replace line 41 with**

> If the project contains application code, instructions, agents, skills, configuration, documentation or existing team records, or its status is uncertain, follow `docs/EXISTING-PROJECT-AUDIT.md` first. Present the migration report and obtain approval for the exact changes before modifying anything. Preserve useful existing capabilities.

### B3. It does not actually select a team suited to the project

`SKILL.md:10,28–33,51`
`README.md:32,163`
`docs/ADOPTION.md:44–46`
`scripts/job.py:42,1807–1824`

The draft examines team files and Git state. It never examines the application's technology or requirements before selecting skills.

Default installation supplies six skills. Nine are available.

**Replace line 10 with**

> The Blueprint provides six standard roles, six default skills and three optional skills. Inspect the project's purpose, source code, dependencies and test configuration, or ask what a new project will do. Recommend only relevant optional skills and explain why. Include each approved optional skill using `--skill NAME` during initialization.

### B4. Codex-only setup can leave required reviews unavailable

`SKILL.md:56–57`
`docs/team-work/README.md:12,25–28,43–45`
`scripts/job.py:129–147,195–219`

The shipped security app is Claude. A Codex-only user must explicitly choose Codex for that responsibility.

The draft also omits the stronger verification model and blended assignment requirements.

**Replace steps 4.1 and 4.2 with**

> Ask which apps the owner uses, which leads, which handles security work and which supported models each role uses. For one app, set `single-app`, obtain approval to name that app as `SECURITY APP`, and choose a stronger verifier than the builder. For both apps, set `blended`, place the verifier opposite the ordinary builder and the Auditor opposite the manager. Put security responsibilities on the approved security app. Record the choices in the team guide and corresponding role files. Keep both sets of installed files.

### B5. The approval request precedes important configuration decisions

`SKILL.md:39–59`
`docs/ADOPTION.md:3–15`
`scripts/job.py:1848–1867`

The owner approves a list before choosing models, policy and routing. Subsequent instructions could modify files that initialization deliberately skipped.

**Replace line 43 with**

> Before writing anything, collect the owner's configuration choices and show the exact additions, edits, skipped files, Git initialization if needed and proposed manifest changes. Ask “Shall I make exactly these changes?” Wait for approval. Never edit a skipped file without separate approval for its proposed merge.

### B6. Setup prerequisites and source verification are missing

`SKILL.md:20–24,47–54`
`docs/ADOPTION.md:3–10`
`scripts/setup.py:22–28`

The script warns about an unclean Blueprint source but continues. The draft never instructs the assistant to stop.

**Add before step 2**

> Confirm Git and Python 3.11 or newer are available. Verify that the Blueprint is a separate, clean, reviewed Git checkout. From that folder run `python -I -S -B scripts/sync-team.py --check`. Stop on failure or an unapproved source revision. On Windows, begin each command sequence with `Set-Location` to the intended folder.

### B7. Update instructions omit recovery and existing-launcher requirements

`SKILL.md:65–72`
`docs/ADOPTION.md:54–76,111–125`

The draft jumps directly from preview to application. It omits backups, unfinished work, missing roles, existing launcher installations and preservation of project-specific routing.

**Replace step 5's instructions with**

> Follow “Update an installed project” in `docs/ADOPTION.md` from the beginning. Confirm work is idle, preserve a recoverable backup and identify the existing launcher setting. Preview and explain replacements, missing files, manual merges and manifest changes. Obtain approval before applying them. Preserve existing launcher settings. If an installed launcher requires maintenance, stop and obtain separate approval.

### B8. Update application can write outside the project

`SKILL.md:14–16,68–69`
`scripts/job.py:406–409,431–445,536–543,959–962,1182–1186,1970–1972`

Applying an update can create a project lock and a records directory containing `records.guard` under the user's account. Preview does not disclose these writes.

This matters because the skill promises exact approval before anything is written.

**Replace line 16 with**

> Never install the launcher or other software on the user's account. Before applying an update, disclose and obtain approval for any required project lock and external records files, normally under `~/.agentic-team/records/`. Stop if those writes are not approved.

### B9. Passing checks do not establish a working team

`SKILL.md:74–83`
`scripts/check-installed.py:78–97,425–429`
`docs/ADOPTION.md:14–25`

The installed check can print PASS alongside unresolved model selections. It also cannot establish that the applications actually loaded the agents.

**Replace line 81 with**

> Both checks must pass. Review every warning and OPEN item. Unused app models may remain unset. Confirm the selected apps can load the roles, their chosen models are supported and the expected permissions are in effect. Report anything unverified or unresolved. Do not declare the team ready until required settings and checks are complete.

### B10. A manifest alone does not establish a valid installation

`SKILL.md:31`
`docs/ADOPTION.md:50,62,73`
`scripts/job.py:1980–1990`

An existing installation can have a missing, incomplete or outdated manifest. Automatically choosing initialization or update from file presence can send the owner down the wrong path.

**Replace line 31 with**

> Inspect the manifest and existing Blueprint files together. For a valid installation, preview the update. For missing, damaged, incomplete or conflicting installations, stop normal setup and follow the recovery or migration instructions in `docs/ADOPTION.md` with owner approval.

PART B: CHANGES NEEDED

---

## Optional

- Carry forward REVIEW-6's three documentation suggestions concerning the script count, folder map and PowerShell example.
- Offer a recommended configuration for approval so newcomers do not have to understand every role before answering.
- Separate initial skill installation from project setup in the README.

## Verification limits

- Local revision `e142fda`, clean working tree, nine commits ahead of locally recorded `origin/main`.
- Python 3.12.8. All four setup command help checks exited successfully.
- No installation, updates, live app testing, security testing, network access, edits or commits.
- No additional reviewer was delegated. GPT-6 Luna was unavailable in the exposed model choices.

## For the owner

The previous corrections are nearly finished, but the repair instructions still need tightening. The setup skill has a useful foundation, but someone unfamiliar with the Blueprint could still install an incomplete or conflicting team. I would correct these findings before publishing the skill for general use.
