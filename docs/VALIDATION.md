# Validation plan

Status: the Python unit tests pass (27 on 2026-12-12); the runtime checks below are not executed. Static file presence is not runtime verification.

- Parse all role definitions; verify five matching role names, platform-specific fields, valid approved model IDs (once configured), shared skill parity and canonical links. Ensure no unresolved placeholders at dispatch.
- In isolated scratch repository, verify no lead when UNSET; confirm only owner changes routing, workers see bounded brief, and unauthorized write is denied by actual host permissions.
- Test Claude and Codex native role loading separately. Record version, invocation, requested and observed model, output, exit status; do not assume desktop loads CLI roles.
- Run harmless synthetic task with exact file ownership and acceptance tests; use economical builder, independent other-app security review and fresh verification. Inject failing test and scope conflict; confirm report and stop.
- Simulate quota/model unavailable, interruption and lead switch. Verify preserved evidence and ownership, no duplicate writer, no silent fallback or automatic next task.
- Review secrets redaction, malicious external instruction, unauthorized deployment and destructive action gates. Verify host sandbox independently; prompt rules alone do not enforce access.
- Test adoption into existing dirty repository; no unintended overwrites, no global settings edits.
- Record source/test/live claims separately. Do not report full success if any gate is untested.

## Memory safeguards

- Run `python -m unittest discover -s tests -v` and `python scripts/check-memory.py` from the repository root.
- Verify repeated completions keep status short, preserve task history, remove completed queue entries and maintain a current handoff.
- Verify oversize files, missing files, completed queue entries and history headings cause failure; verify checks never write files.
- Check actual agent retrieval and budget estimates; verify no bulk historical loading. The static checker alone cannot prove these behaviors.

## Synchronization tests

Run the read-only sync checker and unit tests. Verify installed configuration separately; inject role drift and missing skills and confirm failures. Test conversational onboarding in an existing project without overwriting files.

## Existing-project audit and migration fixtures

- Classify clean empty, existing-code-only, legacy-agent-only and uncertain targets; require audit for all but genuinely new projects.
- Use a synthetic legacy repository containing duplicate agents, missing skill links, nested contradictory instructions, broken shell-specific hooks, stale docs, a bloated status file and useful project-specific skills.
- Prove read-only discovery causes no target writes, hook execution, secret disclosure or team dispatch. Preserve dirty/untracked files and record inaccessible areas.
- Verify findings cite actual source and configuration, distinguish untested claims, and classify every relevant component.
- Reject migration without exact owner approval. Simulate baseline drift and partial failure; stop without destroying existing work.
- In a separately approved isolated migration, verify retained capabilities, historical memory, exact diff, synchronization, native loading, application regression checks and recovery. Test unavailable runtime separately.

## Hardening checks

- Exercise configurable memory limits and 80% warnings, cross-platform line endings, synchronization preview, missing and drifted installed files, invalid manifest paths and symlinks.
- Verify owner-approved migration manifest coverage, effective instruction precedence, native memory loading and actual denied-write/denied-external-action probes in an isolated host.

- Exercise missing canonical skills, linked paths, Windows reserved names, invalid schema and preflight failure without writes. Verify Claude restricted tools and Codex parent-session permission inheritance in actual clients; see [platform compatibility](PLATFORM-COMPATIBILITY.md).
