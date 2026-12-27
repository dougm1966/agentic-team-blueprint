# Project memory and document lifecycle

**Status:** Mandatory baseline for Blueprint adoption.

## Core rule

Project status is a snapshot, not a task log. Store history separately; retrieve it only when relevant. Never sacrifice an active requirement, unresolved risk, or evidence to meet a size limit.

## Memory layers and limits

| File | Maximum physical lines | Maximum UTF-8 bytes | Lifecycle |
|---|---:|---:|---|
| AGENTS.md | 100 | 12000 | Stable startup contract |
| CLAUDE.md | 50 | 4000 | Thin entry point |
| docs/PROJECT-STATUS.md | 100 | 10000 | Replace current snapshot |
| docs/KNOWLEDGE-INDEX.md | 200 | 20000 | Curated retrieval map |
| docs/EXECUTION-CHECKLIST.md | 200 | 20000 | Active and pending work only |
| docs/DECISIONS.md | 250 | 25000 | Current decisions and unresolved questions |
| docs/team-work/LESSONS.md | 150 | 15000 | Consolidated actionable lessons |
| docs/team-work/HANDOFF.md | 100 | 10000 | Current handoff only |

These are defaults. Owner-approved overrides are stored in memory-limits.json as per-file [line limit, byte limit] pairs; unspecified files retain defaults. The warning threshold defaults to 80%. Warnings require review but do not alone fail the check. Do not raise limits simply to accommodate task logs.

Limits include blank lines and headings. Byte caps prevent disguising oversized context as a few long lines. These are conservative size proxies, not measured model tokens.

Detailed specifications, task evidence and historical records may grow as needed, but must be split by subject/task and must not be loaded automatically.

## Startup and retrieval

- Lead: read the startup contract, current status and routing headers; use the knowledge index to locate relevant policies, queue entries and decisions. Read applicable requirements and full routing rules before dispatch. Never skip mandatory security or project policy.
- Worker: read its self-contained brief, routing headers and named relevant sources only. Do not recursively load referenced documents or historical task directories.
- Prefer exact paths, headings, task IDs, keyword searches and narrow excerpts. Retrieve full sections when needed for correctness.
- Default discretionary retrieved context budget: 8,000 tokens per lead task and 4,000 per worker assignment, estimated if no tokenizer is available. This excludes host-injected context, mandatory instructions and necessary source code. Record estimates and reasons for overruns; never omit required safety evidence to fit a budget.
- If more context is needed, narrow the question, delegate bounded extraction, or explicitly record why additional retrieval is necessary. Budget is not authorization to change scope or spend money.
- No automatic vector database, graph, embedding service or external data transfer is required. Search is local/repository-based by default.

## Mandatory completion procedure

The manager performs these steps before reporting any authorized task complete:

1. Preserve final brief, result, review, verification and permitted evidence in the existing task directory. Record exact revision and outcome. Mark the task complete only after required gates pass; otherwise retain its blocked or active status.
2. Remove completed entries from the active checklist only after confirming their durable task record exists. Keep one stable task ID and a discoverable historical path. Do not delete evidence.
3. Rewrite PROJECT-STATUS.md in place, retaining only current condition, active work, blockers, risks and immediate next actions. Do not append completed-task summaries, dated diary entries or prior snapshots.
4. Update the knowledge index only when canonical locations change. Link to categories or directories, not every historical task.
5. Keep current decisions authoritative; move superseded decisions to a dated record with replacement decision ID and reason. Preserve unresolved decisions.
6. Merge equivalent lessons into one actionable rule. Archive obsolete lessons with provenance; preserve distinct relevant lessons. Never promote a lesson into binding policy without required approval.
7. Replace HANDOFF.md with the current transfer state; keep any historical handoff evidence in the associated task record. Preserve dirty-path and ownership information until resolved.
8. Review the documentation diff and evidence, including new and staged files. Remove personal names and machine details. Shorten logs and replace local repository paths with `<repo>`. Run the read-only memory check. Move long histories into separate records without losing facts.
9. Record check result and unresolved limitations in the task report. A failed or unavailable check blocks a claim of full completion.

Apply the same lifecycle on handoff and before starting a new authorized task if the previous state is stale. Do not start unrelated maintenance work: if repair needs additional authority, stop and request approval.

## Archiving and deduplication

- Completed task history lives under docs/team-work/<task-id>/.
- Superseded decisions and lessons live under docs/archive/decisions/ and docs/archive/lessons/, with unique dated filenames and source references.
- Old status snapshots ordinarily remain in version control; preserve a separate snapshot only when needed for evidence.
- Do not copy sensitive records into public repositories. Archive according to the project's data policy; never assume unlimited retention of personal data.
- Archive first, verify preservation, then trim current documents. No irreversible deletion or destructive cleanup without owner approval.

## Enforcement

Run `python -I -S -B "$HOME/.agentic-team/launcher/v1/job.py" check-memory` from the repository root. The script checks required file presence, line and byte limits, completed checklist entries and obvious task-history headings in the status snapshot. In a Git checkout it also checks working copies of tracked Markdown, text, log, reStructuredText and AsciiDoc files for absolute user-folder paths. It reports the file and line without printing the matched text. It is read-only and exits nonzero on violations.

The check cannot determine semantic duplication, whether an archive contains every fact, or exact token consumption. The manager and independent verifier must review those issues. Native automatic hooks and CI are optional integration work; this policy requires the check at completion but does not claim that every agent runtime enforces it.
