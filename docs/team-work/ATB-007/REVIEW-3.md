<!-- Third independent check, of local commit d7a7de5, by a Codex session on a different provider, 2026-12-30. Copied; trailing spaces removed. -->

CHANGES NEEDED

**ATB-007 — Third independent check.** Verified `main` at `d7a7de5`.

## High

**1. Provider independence — NOT FIXED completely.**
`scripts/job.py:173–175,1248–1256,1608`

New jobs correctly refuse same-provider checking without owner approval. However, the finishing check accepts an otherwise valid, previously saved single-app verification with fallback `OFF`. I reproduced this in memory using different models from the same provider.

**Smallest fix:** Check the saved fallback setting in `review_route()` before accepting ordinary same-provider verification. Preserve the security exception.

**2. Launcher-off instructions — NOT FIXED completely.**
`docs/GUIDE.md:131–134,311–314`, `docs/ADOPTION.md:14`, `docs/team-work/README.md:42,61–63`, `AGENTS.md:29,38`

The original blocking messages are fixed. However, a newcomer following the manual example encounters three problems.

- Model rows may remain unset, yet setup requires replacing every model placeholder and ordinary Claude builds require a populated Builder row.
- The supposedly complete example skips the separate reviewer and required acceptance-test preparation.
- The lead updates documents after verification, although the verifier must check those updates before passing.

**Smallest fix:** Explain manual model selection with unset rows and rewrite the example to follow the existing review and closing rules.

## Medium

**3. Five-role upgrade compatibility — FIXED, with an undocumented breaking change.**
`docs/ADOPTION.md:59–61`, `CHANGELOG.md:8–9`, `scripts/job.py:173–175,1886–1889`

Five-role projects can upgrade without adding the Auditor. The missing guide hash instruction is **FIXED**.

However, an existing single-app project with fallback `OFF` now refuses even ordinary builder jobs. Neither upgrade document clearly warns about this. Older guides also shipped with fallback `ON`, which the updater preserves.

**Smallest fix:** Explicitly explain both cases and require the owner to confirm fallback or choose blended routing before resuming work.

**4. Test coverage — NOT FIXED completely.**
`tests/test_setup.py:78–99`

The scans caught all three original blocking statements. In-memory mutations escaped detection:

- “Without the launcher, UNSET blocks dispatch.”
- “UNSET stops all jobs.”
- “Every job must use the launcher.”

**Smallest fix:** Add regression cases for these statements and distinguish conditional instructions from unconditional requirements.

## Other REVIEW-2 findings

| Finding | Verdict | Evidence |
|---|---|---|
| Security reviewer restriction | FIXED | `scripts/job.py:1250` |
| Auditor documentation and skill | FIXED | `docs/GUIDE.md:185,202`, `scripts/job.py:1339–1341` |
| Launcher upgrade ordering | FIXED | `tests/test_jobs.py:1487–1514` |
| Actual previous-release upgrade test | FIXED | `tests/test_setup.py:115–165` |

## Ran versus read

**Passed:** 30 templates, memory check, private-term scan, four instruction tests and both upgrade-order tests. No private names or personal paths found in shipped files or ATB-007 records.

**Simulated:** Both providers, direct checks, blended and single-app routes, security exceptions, saved reviews, wording mutations and twelve previous-release replacements.

**Read:** Both requested diffs and workflow. `fetch-depth: 0` is reasonable for the historical upgrade test and adds no write permissions. No other material test weakening found.

**Not run:** Filesystem-writing suite, live providers or CI. No changes, commits or network access.

## Doc/skill fixes found

The manual guide and upgrade warnings above need correction.

## In plain English

The new checks generally work when starting fresh jobs. An older review can still count without the required permission, and the manual instructions skip important steps. I recommend correcting those problems before release.
