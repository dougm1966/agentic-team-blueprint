<!-- Fifth independent check, of local commit 04f0105, by a Codex session on a different provider, 2026-12-30. Copied; trailing spaces removed. -->

CHANGES NEEDED

# ATB-007 — Independent recheck 5

Reviewed `main` at `04f0105` against `8c294c9`. The working tree is clean.

**The fallback defect is fixed.** The remaining problems concern instructions that could cause someone to use the wrong reviewer, change protected tests, or approve unfinished work.

## 1. Previous findings

| REVIEW-4 finding | Verdict | Evidence |
|---|---|---|
| 1. Inherited fallback permission | **FIXED** | `scripts/job.py:1261–1265,1622` |
| 2. Complete by-hand example | **NOT FIXED** | `docs/GUIDE.md:313–325`. Seven of the eight original gaps are resolved. The upstream instructions remain inaccurate, and the revised example introduces problems detailed below. |
| 3. Backup model selection | **FIXED** | `docs/team-work/README.md:27`, `scripts/job.py:176–180`. Both unresolved placeholders are refused. |
| 4. Codex-only review path | **FIXED** | `docs/team-work/README.md:28`. It explains which tasks can finish while the security app is unavailable. |
| 5. Older rules surviving upgrades | **FIXED** | `docs/ADOPTION.md:113`, `tests/test_setup.py:159–174`. Confirmed through an in-memory upgrade. |
| 6. Combined wording scan | **FIXED** | `tests/test_setup.py:25–28,108–116`. The mixed-sentence regression passes. |
| Public records | **FIXED** | `docs/team-work/ATB-004/REVIEW-FINAL.md:3`. Private-term test passed. |
| Project records | **FIXED** | `docs/PROJECT-STATUS.md:5`, `docs/team-work/HANDOFF.md:5`, `docs/EXECUTION-CHECKLIST.md:3`. The original contradictions are resolved. |
| Whitespace | **NOT FIXED** | `docs/GUIDE.md:311–325`. The earlier trailing spaces are gone, but 15 line-ending findings remain. Optional. |

## 2. Problems requiring correction

### High — A blocking review can be left unresolved

**Evidence:** `docs/GUIDE.md:322–325`

Step 4 asks the reviewer to identify blocking findings. The previous instruction explicitly required the builder to fix them. The revised instruction only describes what happens *after* a repair.

Step 7 then permits completion following a passing verifier result without explicitly checking for outstanding review blockers.

**Smallest fix:** Require resolution of every blocking finding, refreshed evidence and a fresh passing review before proceeding. Require both a clear review and passing verification before completion.

### High — The manual verification instructions can select the wrong provider

**Evidence:** `docs/GUIDE.md:284,324`, `AGENTS.md:18–20`, `canonical/roles.json:51–53`

Step 6 directs the verifier to the other provider whenever both apps are available. It omits the security exception.

Following that instruction literally could send a Claude security build to Codex for verification, contrary to the owner's decision.

**Smallest fix:** State that security verification stays on Claude, in a fresh session with the required stronger model and label. If Claude is unavailable, wait. Apply the other-provider instruction to ordinary work.

### Medium — The bug-fix brief gives the builder permission to change protected tests

**Evidence:** `docs/team-work/BRIEF-TEMPLATE.md:23,32`, `docs/GUIDE.md:313–314`, `AGENTS.md:29`

The template requires the bug-fix test to be among the builder's allowed writes. It later requires independently written acceptance tests to be excluded.

A newcomer cannot follow both instructions when the regression test is also an acceptance test.

**Smallest fix:** Assign protected test creation to the test writer. Give the implementation builder permission to run those tests and save the before-fix evidence, while excluding the protected tests from its writable files.

### Medium — The new staging instructions can produce an incomplete commit

**Evidence:** `docs/GUIDE.md:315–325`

`git add -A` stages the entire working tree before review, documentation updates and verification.

By the end of the example, the staged checklist can still contain the open task, while the completed documentation, review and verification remain unstaged. A normal commit at that point would save an incomplete record.

**Smallest fix:** Stage only approved task paths for evidence. Before the owner-approved commit, stage the final approved files again and inspect the staged changes.

### Medium — The routing instructions contradict the approved fallback

**Evidence:** `docs/team-work/README.md:23,27,44`, `scripts/job.py:205–207`, `tests/test_jobs.py:699–712`

Line 44 allows an ordinary Claude build only when the Builder row names Claude, or when that row is unset under manual operation.

The new regression test specifically uses Claude while the ordinary Builder row names Codex because Codex is out of usage. The launcher correctly allows this, but the written instruction prohibits it.

**Smallest fix:** Add the approved out-of-usage fallback as an explicit exception to line 44.

## 3. Fallback reproduction

I executed both revisions in memory using the actual routing and final review acceptance functions.

| Scenario | Result |
|---|---|
| `8c294c9` — ON during build, OFF before verification | Incorrectly accepted on both providers |
| `04f0105` — same sequence | **Refused** at review start and final acceptance |
| OFF with explicit `--fallback usage` | Refused |
| ON without the verifier's own usage reason | Refused |
| ON with valid usage reason | Passed |
| Ordinary cross-provider verification | Passed |
| One-app verification with fallback OFF | Passed |
| Claude security build with both required reviews | Passed |
| Claude security build missing either review | Refused |
| Codex security work under the shipped Claude setting | Refused |
| Unresolved fallback model | Refused |
| All 16 provider, route, fallback and security combinations | Passed |

The launcher verifies that models differ. Determining whether the selected model is stronger remains a written responsibility, correctly acknowledged in `docs/team-work/ATB-007/RESULT.md:63`.

**Important distinction:** `scripts/job.py:1585–1588` requires only a verifier for ordinary launcher jobs. I confirmed that ordinary launcher completion can occur without a security review. The lead must still enforce the separate task-level review requirement in `docs/team-work/README.md:28`.

## 4. Windows PowerShell walkthrough

I traced setup from an empty project through the first manual job.

All 16 relevant command examples parsed successfully in **Windows PowerShell 5.1 and PowerShell 7.6**. Both hash commands produced identical results. The quoted Git exclusion was passed correctly in both shells.

The setup prerequisite, task folders, separate testing brief, new-file evidence, read-only reports and retry instructions are now present.

Two additional instructions remain misleading.

- **`docs/GUIDE.md:325`** — `git status -sb` requires a configured upstream to show the ahead count. I reproduced a branch with no upstream displaying only `## main`. Explain that without an upstream the push status is unknown. A project without an upstream can still be pushed after approval.
- **`docs/team-work/BRIEF-TEMPLATE.md:21` and `docs/GUIDE.md:313`** — The template requires Claude shell checks on `Check:` lines, while the manual guide says to leave them empty. Qualify the template instruction with `LAUNCHER: ON`. Manual jobs should list authorized commands in the ordinary commands field.

I found no PowerShell-specific syntax failure in the supplied commands.

## 5. Verification results

| Check | Result |
|---|---|
| Canonical template synchronization | PASS — 30 templates |
| Synchronization preview | PASS |
| Both memory-check entry points | PASS |
| Eight directly runnable unit tests | PASS |
| Seventeen additional test methods using read-only substitutes for writable fixtures | PASS |
| Private-term scan | PASS |
| Python source compilation in memory | PASS |
| Local documentation links | PASS — 141 checked |
| Simulated fresh installation | PASS — 39 files, 29 managed files |
| Simulated Claude-only, Codex-only and two-app setup | PASS |
| Simulated repeat initialization and update preview | PASS |
| Simulated historical upgrade from `fb1fa4e`, including Auditor addition | PASS |
| Standard `git diff --check` | FAIL — 15 CRLF findings |
| Whitespace check allowing CRLF | PASS |

**Could not run:** The complete 271-test suite, real filesystem installation and upgrade, actual staging and committing, native provider jobs, live role loading, permission enforcement or CI. These require writes or external access.

The in-memory checks establish the tested behavior without establishing full installation or live runtime compatibility.

No files were changed, no commits were made and no network was used.

## Optional

These do not affect the verdict.

- `docs/GUIDE.md:13–16` still displays five roles and seven skills. Update the introductory counts.
- `docs/PROJECT-STATUS.md:3` says four unpushed commits. Local Git shows six relative to the cached `origin/main`.
- `docs/GUIDE.md:311–325` retains CRLF whitespace warnings. Normalize the affected lines or establish a consistent repository policy.
- `tests/test_setup.py:165–174` replaces the historical instructions wholesale during its simulated merge. A stronger regression test would also confirm preservation of customized project settings.

## For the owner

The automatic backup permission problem is fixed. The manual instructions still contain mistakes that could let unfinished work pass or send a review to the wrong app. I recommend correcting those instructions before publishing this version.
