<!-- Sixth independent check, of local commit 77ff01a, by a Codex session on a different provider, 2026-12-30. Copied; trailing spaces removed. -->

CHANGES NEEDED

# ATB-007 — Independent recheck 6

Reviewed `77ff01a` against its direct parent `04f0105`. Read all six changed files in full. Ignored the newer HEAD.

**Five of the seven previous findings are fixed.** Two remain, and the revised instructions introduce additional conflicts.

## 1. Previous findings

| REVIEW-5 finding | Verdict | Evidence |
|---|---|---|
| Unresolved blocking reviews | **FIXED** | `docs/GUIDE.md:322–325` |
| Wrong verification provider for security work | **FIXED** | `docs/GUIDE.md:324` |
| Builder allowed to modify protected acceptance tests | **FIXED** | `docs/team-work/BRIEF-TEMPLATE.md:23,32`, `docs/GUIDE.md:315` |
| Incomplete or unrelated staged changes | **NOT FIXED** | `docs/GUIDE.md:318–319,325` |
| Ordinary Claude build fallback | **NOT FIXED** | `docs/team-work/README.md:44–45` |
| Incorrect upstream instructions | **FIXED** | `docs/GUIDE.md:325` |
| Manual versus launcher `Check:` instructions | **FIXED** | `docs/team-work/BRIEF-TEMPLATE.md:19–21` |

## 2. Required corrections

### High — The fallback correction changed the wrong rule

`docs/team-work/README.md:44–45`

Line 44 still prohibits Claude from performing an ordinary build when the Builder row names Codex. The edit changed the verifier rule on line 45.

The launcher explicitly permits this fallback in `scripts/job.py:205–207`, and `tests/test_jobs.py:699–712` covers that exact situation.

**Smallest fix:** Add the approved out-of-usage fallback exception to line 44.

### High — Manual verification can disregard fallback being OFF

`docs/GUIDE.md:324`, `AGENTS.md:18`, `docs/team-work/README.md:23`

Step 6 permits same-provider verification whenever the other app is out of usage. The governing rule requires `SINGLE-APP FALLBACK: ON`.

**Smallest fix:** Add “while SINGLE-APP FALLBACK is ON” and instruct the lead to wait when it is OFF.

### Medium — The test writer cannot save the required evidence

`docs/GUIDE.md:314`, `docs/team-work/BRIEF-TEMPLATE.md:23`, `canonical/roles.json:32`

The template requires the test writer to save `evidence/before-fix.txt`. Step 2 restricts that helper to test files and explicitly forbids every other change.

**Smallest fix:** For bug fixes, include `evidence/before-fix.txt` among the test writer’s allowed files and require the failing test to run before implementation.

### Medium — Staging is improved but still incomplete

`docs/GUIDE.md:318–319,325`

The new `git add` correctly names individual files. However, `git diff --cached` still captures unrelated changes already staged, and the final step never requires inspection of the restaged commit.

**Smallest fix:** Restrict the evidence diff to the approved paths and require a final `git diff --cached` inspection before committing.

### Medium — The repair loop omits mandatory stopping points

`docs/GUIDE.md:322,325`, `AGENTS.md:15,23`

The revised instructions repeatedly send failed work back for repair without stating when to consult the architect or stop for the owner.

**Smallest fix:** Consult the architect after two failed reviews. Stop and ask the owner after three failures from the same cause.

## 3. Windows PowerShell and counts

All five commands in the manual walkthrough parsed successfully in both Windows PowerShell 5.1 and PowerShell 7.6.11.

A newcomer can follow the normal sequence, but the exceptions above prevent a reliable walkthrough in every documented situation.

| Item | Advertised | Verified |
|---|---:|---|
| Roles | 6 | Correct |
| Skills | 9 | Correct |
| Scripts | 5 | Correct for the five primary scripts listed in `README.md:196–200` |

The repository contains seven Python files under `scripts/`, including the launcher entry point and compatibility notice.

## Optional

- `docs/GUIDE.md:16` — Rename “Scripts” to “Primary scripts” for clarity.
- `docs/GUIDE.md:628–634` — Add the missing `setup.py` to the folder map.
- `docs/GUIDE.md:311–319` — Include an explicit `Set-Location` example for Windows newcomers.

## Verification limits

Source and documentation review only. PowerShell syntax was checked in memory. No staging, commits, filesystem changes, network access or security testing occurred.

## For the owner

Most of the previous problems are fixed, but the instructions still contain contradictions that could stop a job or allow an incorrect approval. I recommend correcting those five items before publishing this version.
