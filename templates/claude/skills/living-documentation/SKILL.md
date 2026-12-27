---
name: living-documentation
description: Reusable living-documentation guidance for an authorized task.
---

- Maintain canonical policy, architecture, decisions, checklist and evidence; avoid redundant documents.
- Preserve dated historical evidence.
- Record revision, truth label, handoff and next action.
- A role without write access (reviewers, verifiers and any read-only job) does not edit documents. It reports in its result exactly which documents need updating and what each should say, and the job that receives the report makes the edits.

Canonical authority: AGENTS.md and docs/team-work/README.md in the adopted project.

## Required completion maintenance

Follow docs/MEMORY-POLICY.md. Archive verified task evidence before removing completed queue entries. Replace project status and handoff; never append a task log. Consolidate lessons, archive superseded decisions, use the index for targeted retrieval, and pass the read-only memory check before claiming completion. Report any failure or unavailable check.

## Learning loop

Every task can improve the instructions that guided it. Run this loop for every task.

1. **Report.** End every worker and checker report with a `Doc/skill fixes found` section. Write `None` if there are none. For each fix, give the file, the wrong text, the proposed text, the evidence and the class.
2. **Collect.** The lead copies each fix into the queue in docs/team-work/LESSONS.md. Also record: a check that failed because of a wrong instruction, an owner correction, and a fix that failed two times because of a wrong instruction.
3. **Classify.**
   - *Correction:* broken link, stale path or name, typo, or a fact with a cited source. No owner approval is needed.
   - *Owner item:* owner figures (prices, fees, dates) and policies, including anything promised to end users. Never a correction, even with a source. The owner decides.
   - *Rule change:* any new or changed standing instruction, approval, boundary or routing. It needs the owner's exact approval before placement.
4. **Place.** The approved writer finds the file that already owns the rule and changes it there. Do not add a second copy. Create a new skill only when no owner fits. Edit canonical sources, then synchronize.
5. **Check.** Someone other than the writer (preferably another model family) checks the edit and searches for stale references and conflicting text.
6. **Close.** Mark the queue item with the date, the destination file and the check result. Owner items and rule changes stay open until the owner approves them.

**Queue duty:** the lead reads the queue at the start and end of each session. A handoff waits while checked items are not placed. An empty queue is a valid result.
