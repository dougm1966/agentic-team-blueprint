<!-- Fourth independent check, of local commit 8c294c9, by a Codex session on a different provider, 2026-12-30. Copied; trailing spaces removed. -->

CHANGES NEEDED

**ATB-007 — Independent recheck 4**

Verified `main` at `8c294c9`, against parent `d7a7de5`. The working tree is clean. The launcher is optional and defaults to OFF, but two significant problems remain.

## High severity

### 1. A saved fallback reason can override a later OFF setting

**Evidence:** `scripts/job.py:1259–1267,1284,1621` and `tests/test_jobs.py:715–717`.

I reproduced this with both providers in memory.

1. A builder runs with fallback ON and `--fallback usage`.
2. The owner switches fallback OFF.
3. A verifier on the builder's provider starts without `--fallback usage`.
4. The verifier inherits the builder's reason. The finishing check accepts it.

The existing test explicitly accepts inheritance of the builder's reason.

**Smallest fix:** Require the blended verifier's own saved usage reason and ON setting. Add a regression test covering fallback being switched OFF between building and verification. Preserve the one-app and security exceptions.

### 2. The by-hand example still cannot be followed exactly

**Evidence:** `docs/GUIDE.md:311–319`, `templates/claude/agents/team-security-reviewer.md:5`, `canonical/skills/living-documentation/SKILL.md:8`, `canonical/roles.json:14`.

The rewritten example fixes the order of acceptance tests, review, documentation and verification. My walkthrough found these remaining problems.

| Step | Problem | Smallest fix |
|---|---|---|
| Setup | An empty project needs Git initialized before the required commit. `docs/ADOPTION.md:9–13,25` | State that prerequisite explicitly. |
| Brief | `T1` and its `evidence` folder do not exist after setup. `scripts/job.py:1830–1843` | Tell the lead to create both. |
| Acceptance tests | The test writer receives the implementation brief, whose allowed paths exclude those tests. `docs/GUIDE.md:313–314`, `AGENTS.md:29` | Give the test writer a separate bounded brief. |
| Build | Plain `git diff` omits new files, including newly created tests. `docs/GUIDE.md:315`, `canonical/roles.json:14` | Include the complete contents of new files in the evidence. |
| Review | The read-only Claude reviewer is told to write `REVIEW.md`. `docs/GUIDE.md:316` | Have the reviewer return its report and the lead save it. |
| Verification | The verifier is also told to write its report despite the required documentation skill. `docs/GUIDE.md:318` | Have the lead save the returned verification. |
| Retry | After verification fails, the instructions skip rebuilding the evidence before another review. `docs/GUIDE.md:319` | Refresh the evidence after every repair. |
| Finish | `git status -sb` needs a configured upstream to show unpushed commits. `docs/GUIDE.md:319` | Explain what to report when no upstream exists. |

All 93 local documentation links I checked resolved. Both named report templates exist in the separate Blueprint folder.

## Medium severity

### 3. Backup model instructions remain incomplete

**Evidence:** `docs/team-work/README.md:13,27`, `docs/GUIDE.md:318`, `scripts/job.py:204,1353,1406`.

The guide says to run by hand when the role files name identical models. It misses another case where the files name different models, but those models differ from the owner's approved backup choices.

The launcher always takes the model from the role file. I also confirmed that fallback routing accepts `MODEL_ID_REQUIRED` as the selected model when the ordinary routing table is complete.

**Smallest fix:** Explicitly require manual operation whenever either backup model differs from its role file. Reject unresolved model placeholders before launching. Explain the exception to the launcher-ON requirement.

### 4. A Codex-only project has no clear ordinary review path

**Evidence:** `docs/team-work/README.md:12,24–28`, `docs/GUIDE.md:316`, `scripts/job.py:140–147,193–196`, `AGENTS.md:51–53`.

A one-app project is allowed, but ordinary work outside the fast lane still requires a separate security reviewer. That reviewer must use the security app, which defaults to Claude.

**Smallest fix:** Explicitly explain which ordinary tasks can finish when Claude is unavailable and which must wait. Preserve the owner's Claude-only security decision.

### 5. Upgrade instructions leave conflicting older rules in place

**Evidence:** `docs/ADOPTION.md:62–64,113`, `CHANGELOG.md:9–10`, `scripts/job.py:1900–1903`, `fb1fa4e:docs/team-work/README.md:12,56,65`.

The previous single-app breaking change is resolved. However, the updater preserves older instructions requiring launcher-based work and blocking UNSET assignments. The historical upgrade test does not verify that those instructions were reconciled.

**Smallest fix:** Add an explicit upgrade checklist for merging the new launcher, fallback and manual-work rules, including refreshing approved hashes.

### 6. The wording scan still misses combined instructions

**Evidence:** `tests/test_setup.py:19–27,100–116`.

All three sentences from REVIEW-3 are now caught. However, I reproduced a false negative when an unconditional launcher requirement and unrelated conditional wording appear on the same line.

**Smallest fix:** Evaluate individual sentences and add a mixed-sentence regression case.

## Low severity

- **Public records:** The private-term test passed. I found no private project names, client names, personal paths or direct owner quotations in the reviewed changes. An older tracked report still contains the owner's first name at `docs/team-work/ATB-004/REVIEW-FINAL.md:3`. Replace it with “the owner.”
- **Project records:** `docs/PROJECT-STATUS.md:5–7` reports conflicting next steps. `docs/team-work/HANDOFF.md:3–5` still describes ATB-004, and `docs/EXECUTION-CHECKLIST.md:3–15` has no ATB-007 entry. Reconcile these before closing.
- **Whitespace:** `git diff --check` reports line-ending issues and four trailing-space findings in `REVIEW-3.md:9,16,29,38`.

## REVIEW-3 results

| Previous finding | Verdict |
|---|---|
| Saved same-provider reviews | **Partially fixed** |
| Complete by-hand example | **Partially fixed** |
| Single-app upgrade warning | **Original problem resolved** |
| Three missed wording examples | **Fixed**, with a remaining coverage gap |

## What I ran

**Passed**

- 30 generated templates against canonical sources.
- Both memory-check entry points.
- 19 selected read-only test methods and assertions, including the private-term scan.
- All 16 fallback flag combinations across provider, route, fallback setting and security classification.
- Setup refusal checks and 93 local documentation links.
- In-memory verification of the 39-file fresh installation inventory.

**Confirmed through in-memory execution**

- Explicit `--fallback usage` is refused on single-app routes, with fallback OFF, and with `--security yes`.
- Ordinary same-provider blended verification fails when neither job has a saved reason.
- Valid fallback and one-app verification work.
- The inherited-reason defect reaches the final review acceptance check.

**Read only:** Actual `job.json` persistence at `scripts/job.py:1377–1382,1427–1432`, launcher installation, manifest updates and historical upgrade implementation.

**Could not run:** The complete suite, actual installation, filesystem-based upgrade, live provider jobs or CI. Those require writes or external access. No files were changed, no commits were made and no network was used.

## For the owner

The Blueprint can now be used without installing the launcher. The automatic checker can still accept an exception after you turn it off, and the manual instructions ask some helpers to do things they cannot do. I recommend fixing those problems before publishing this version.
