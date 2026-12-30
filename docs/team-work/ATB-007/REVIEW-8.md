<!-- Eighth independent check, of local commits e142fda..32e3085, by a Codex session on a different provider, 2026-12-30. Copied; trailing spaces removed. -->

# ATB-007 — Independent recheck 8

Reviewed `e142fda..32e3085`, including REVIEW-7 and all requested sources.

| Review | Verdict |
|---|---|
| Part A — Guide corrections | **PASS** |
| Part B — Setup skill | **CHANGES NEEDED** |

The three guide corrections are right. The setup skill has improved considerably, but several instructions could still lead a newcomer into an incomplete or conflicting installation.

## Part A — Guide corrections

| Correction | Result | Evidence |
|---|---|---|
| Stopping rules inside the repair loop | **Fixed** | `docs/GUIDE.md:322`, `AGENTS.md:15,23` |
| Manual evidence when automated testing is impossible | **Fixed** | `docs/GUIDE.md:314`, `BRIEF-TEMPLATE.md:23` |
| Documentation failures assigned to the lead | **Fixed** | `docs/GUIDE.md:325`, `AGENTS.md:38`, `canonical/roles.json:32–33` |

All three corrections match the previous recommendations and the governing instructions.

PART A: PASS

---

## Part B — Previous findings

| Finding | Status | Remaining issue |
|---|---|---|
| B1 — Skill installation | **Partial** | Codex installation folder remains unspecified. |
| B2 — Existing-project audit | **Closed** | Mandatory audit and approval are present. |
| B3 — Project-specific skill selection | **Closed** | Project inspection and optional skill recommendations are present. |
| B4 — App and model routing | **Partial** | Conflicting instructions and incomplete model mapping. |
| B5 — Approval before changes | **Partial** | Skipped files and manual merges remain ambiguous. |
| B6 — Prerequisites and trusted source | **Partial** | The reviewed revision requirement is missing. |
| B7 — Update and recovery | **Partial** | The backup advice can leave required records behind. |
| B8 — Writes outside the project | **Closed** | Normal update writes are disclosed. |
| B9 — Readiness verification | **Partial** | Model warnings and actual app permissions are insufficiently checked. |
| B10 — Damaged installations | **Open** | Recovery can still be routed through normal initialization. |

## Required corrections

### 1. Give Codex users an actual installation folder

`README.md:69`

Telling a beginner to find the folder in another document leaves the installation instructions incomplete.

**Replace the Codex parenthetical with**

> For Codex, copy the whole `blueprint-setup` folder into `~/.agents/skills/`. Reopen Codex and confirm that `blueprint-setup` appears in its available skills before continuing.

See the local evidence below.

### 2. Require an approved Blueprint revision

`SKILL.md:24` · `docs/ADOPTION.md:4` · `scripts/setup.py:25–28`

A clean checkout can contain an unreviewed revision. The script itself only warns about an unclean source.

**Add**

> Confirm that `git rev-parse HEAD` identifies the reviewed Blueprint revision the owner approved. Stop if the revision is unknown, unapproved or different.

### 3. Resolve conflicting security-app instructions

`SKILL.md:48–49` · `docs/ADOPTION.md:14` · `docs/ONBOARDING.md:11` · `scripts/job.py:129–147,195–204`

The skill correctly permits Codex-only projects. The onboarding and adoption instructions still require Claude in several places.

A Codex-only owner following both documents receives contradictory directions.

**Replace the unconditional Claude requirements with**

> Use the owner-approved SECURITY APP for the Security builder, every security review and verification of security work. Claude is the default. A Codex-only project needs the owner's approval to select Codex.

Apply the same correction to `docs/INSTALLED-CHECK.md` and `docs/GUIDE.md:440`.

### 4. Explain how seven model assignments fit six role files

`SKILL.md:43,48–49,74–75` · `scripts/job.py:195–219,1255–1258`

The skill invites separate model choices for Builder and Security builder. Both use the same `team-builder` file within an app.

A blended project also needs to know what happens when its ordinary verifier is outside the security app.

**Add**

> Builder and Security builder share one `team-builder` file per app. If both use the same app, they must use the same model. The security reviewer always uses the security app. For security work, the verifier also uses that app on a stronger model than the builder. Explain any routing change needed before that work starts. The Auditor must use a different model from the manager.

### 5. Make skipped-file approval consistent

`SKILL.md:14–15,56–61,74–78` · `scripts/job.py:1845–1867`

The skill says skipped files remain unchanged, then instructs the assistant to edit existing routing, policy, agent and instruction files.

The special case for `AGENTS.md` helps, but other existing files have the same problem.

**Replace the skipped-file instruction with**

> List every existing file setup will skip. For each one that needs editing, show the proposed merge separately and obtain approval for it. Leave every other skipped file unchanged. Review setup warnings, including missing `.gitignore` rules, before continuing.

Also replace the introduction's promise of **“one yes”** with:

> Ask for one approval for the proposed setup and separate approval wherever an existing file needs merging or another action requires it.

### 6. Complete the project-policy process

`SKILL.md:76` · `docs/PROJECT-POLICY.md:3–16` · `docs/GUIDE.md:311`

The skill expressly leaves the policy status `UNCONFIGURED`, even if the owner has supplied every answer. It provides no instruction for completing that requirement.

**Replace step 5.3 with**

> Fill in the approved answers in `docs/PROJECT-POLICY.md`. List unanswered items for the owner. Keep the status UNCONFIGURED until the owner confirms the policy is complete, then record that approval and update its manifest hash.

### 7. Route damaged installations through recovery

`SKILL.md:36–38` · `docs/ADOPTION.md:50,73,111` · `scripts/check-installed.py:229–234`

The current instructions send damaged or partial installations through an audit and then back to normal initialization.

An interrupted update with a `pending` manifest requires recovery from the same Blueprint revision. Initialization cannot finish that recovery.

**Insert before the existing-project branch**

> If Blueprint files are present but the installation is incomplete, damaged, missing its manifest or has a pending update, stop normal setup. Follow the applicable recovery instructions in `docs/ADOPTION.md` with owner approval. Never recreate or edit a pending manifest. Resume only after recovery is verified.

### 8. Correct the update backup advice

`SKILL.md:88–94` · `docs/ADOPTION.md:56–60,87`

The statement **“a commit is enough”** is incorrect for projects with ignored job records, untracked work or outside launcher records.

The external guard location can also be overridden.

**Replace the backup and external-write wording with**

> Preserve a recoverable backup of the project, manifest, uncommitted work, job records and any matching outside launcher files and notes. A commit alone may be insufficient. Show the actual project lock and outside records location, including configured overrides, and obtain approval before applying the update.

### 9. Correct the meaning of OPEN and strengthen readiness verification

`SKILL.md:103–105` · `scripts/check-installed.py:78–97,414–429`

The checker reports a role when **either** app's file still contains a placeholder, or the routing table has an unset entry. It can print PASS alongside those conditions.

Seeing an agent listed also does not establish that its selected model works or that its permissions are correct.

**Replace line 103 with**

> Both checks must pass. Review every warning and OPEN item against the routing table and both sets of role files. Unused app files may retain MODEL_ID_REQUIRED. Confirm that each app in use loads its roles, supports the selected models and applies the expected permissions. Mark anything unverified as pending. Do not declare the team ready while required settings or checks remain unresolved.

PART B: CHANGES NEEDED

---

## Walkthrough results

| Scenario | Assessment |
|---|---|
| Claude-only | Basic setup works. Shared builder model and unfinished policy need clarification. |
| Codex-only | Conflicting Claude requirements can stop setup. |
| Both apps | Ordinary routing works. Security verification needs clearer instructions. |
| Empty project | File counts and initialization instructions are correct. Policy completion remains unresolved. |
| Existing project with its own agents | Audit is correctly required. Skipped-file merges need clearer approval. |
| Existing Blueprint update | Normal preview and update commands are correct. Backup and damaged-installation recovery need correction. |

## Answers to your three questions

### 1. Which user folder does Codex load skills from?

**This Codex session exposes skills from both locations.**

| Folder | Confirmed locally |
|---|---|
| `~/.agents/skills/` | Yes |
| `~/.codex/skills/` | Yes |

Both directories exist, and my supplied skill catalog identifies available skills from each.

I recommend documenting `~/.agents/skills/` for manual installation.

I cannot confirm the official preferred location, discovery precedence, compatibility across Codex versions or successful loading of this particular skill without additional documentation or native testing.

### 2. Should init get `--preview`?

**Yes. Add it.**

The file groups are honest enough for an empty project. They are insufficient for an exact migration approval involving existing files.

The installer already calculates the destination paths before writing.

I estimate a **small change of approximately 40–80 implementation lines**, plus tests and documentation.

The preview should show:

- Files to create.
- Existing files to skip.
- Manifest creation or preservation.
- Selected optional skills.
- Required manual merges.
- Confirmation that nothing was written.

Until then, the assistant should present exact paths for existing-project migrations.

### 3. Does “other provider's app” mislead one-app owners?

**Yes.** The explanatory column contradicts the configuration they just selected, even though the launcher ignores that column.

`docs/team-work/README.md:40–41`

Use these reasons instead:

| Role | Replacement wording |
|---|---|
| Verifier | Independent acceptance following the active route |
| Auditor | Independent evidence check following the active route |

The surrounding instructions already explain the provider and model requirements.

## Optional

- Correct the guide's script count from five to seven and add `setup.py` to its folder map.
- Add a PowerShell example showing `Set-Location`.
- Clarify that the setup skill is separate from the nine project skills.
- Update the project-status snapshot before publication. It currently says four local commits, while Git reports twelve.

## Verification performed

| Check | Result |
|---|---|
| Reviewed revision | `32e3085` |
| Working tree | Clean |
| Local branch | `main`, 12 commits ahead of locally recorded `origin/main` |
| Python | 3.12.8 |
| Template synchronization | PASS — 30 templates |
| Blueprint memory check | PASS |
| All four setup command help checks | PASS |
| Python and PowerShell SHA-256 comparison | Match |
| Default installation file mapping | 39 files |
| Each optional skill | Two additional files |
| All optional skills selected | 45 files |
| Referenced setup sources and templates | Present |

The locally recorded `origin/main` does not contain the setup skill yet. Remote status was not checked.

No installation, update, native app execution, security testing, network access, file changes or commits were performed. GPT-6 Luna was unavailable in the exposed model choices, so no additional reviewer was delegated.

## For the owner

The three guide corrections are finished and correct.
The setup skill is close, but a beginner could still get stuck or approve an incomplete installation.
I recommend fixing the remaining instructions and adding the file preview before publishing it for general use.
