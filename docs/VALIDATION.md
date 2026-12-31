# Validation plan

Job execution uses fake CLI responses. The native discovery test runs the installed Claude command with empty input, a new empty config directory, a dummy key, disabled nonessential traffic and a dead loopback endpoint. An intentionally unknown agent makes the CLI list available names. The test requires all six Blueprint agents and explicitly skips if Claude is absent. It never requests inference. The remaining runtime checks below are pending.

- Parse all role definitions; verify six matching role names, platform-specific fields, valid approved model IDs (once configured), shared skill parity and canonical links. Ensure no unresolved placeholders at dispatch.
- In isolated scratch repository, verify no lead when UNSET; confirm only owner changes routing, workers see bounded brief, and unauthorized write is denied by actual host permissions.
- Test Claude and Codex native role loading separately. Record version, invocation, requested and observed model, output, exit status; do not assume desktop loads CLI roles.
- Run harmless synthetic task with exact file ownership and acceptance tests; for `--security yes` use the Security builder row and separate fresh review and verification sessions on the owner-approved `SECURITY APP`. Check that the verifier uses a stronger model than the builder. Inject failing test and scope conflict; confirm report and stop.
- Simulate quota/model unavailable, interruption and lead switch. Verify preserved evidence and ownership, no duplicate writer, no silent fallback or automatic next task.
- Review secrets redaction, malicious external instruction, unauthorized deployment and destructive action gates. Verify host sandbox independently; prompt rules alone do not enforce access.
- Test adoption into existing dirty repository; no unintended overwrites, no global settings edits.
- Record source/test/live claims separately. Do not report full success if any gate is untested.

## Memory safeguards

- Run `python -m unittest discover -s tests -v` and `python -I -S -B "<Blueprint folder>/scripts/setup.py" check-memory` from the repository root.
- Verify repeated completions keep status short, preserve task history, remove completed queue entries and maintain a current handoff.
- Verify oversize files, missing files, completed queue entries and history headings cause failure; verify checks never write files. Test tracked documents with Windows and Unix user paths, redacted paths and web links. Fail without echoing personal data.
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

- Run the outside entry in real isolated Python processes with a temporary user folder. Check fresh setup, update, disabled local scripts, source and bytecode isolation, drift detection and the Blueprint as working directory. Use only fake model calls. Exercise ignored scripts, failed snapshots, lost lists, a swapped record tree, interrupted publication, separate owner confirmation, concurrent returns and idle archiving.

- Run tests/test_jobs.py with unittest discovery. Check the 39-file default, Blueprint references, skipped-file warnings, custom AGENTS.md rules, optional skills, manifest recovery, locks and filtered server discovery. Check that shared Claude settings accept only deny and ask lists. Refuse unknown, duplicate and malformed settings before preview or launch. Report keys without values. Check local exclusion and paths outside the project. Confirm only the approved row can build each task and security builds require a fresh reviewer and a separate verifier on the security app. Check job privacy and the website release checklist.
- Verify that every role includes `team-governance` and `living-documentation` in both formats. Check automatic inclusion at preview and start. Refuse a missing role declaration, either missing skill copy and reports missing a required skill, including reports for older jobs.
- Test update preview, repeated interruptions, pending manifest validation, edits during recovery, owner-recorded merges, later releases, model preservation, unchanged project documents, missing files, approved hand edits, legacy manifests, shipped and approved hash drift, unsafe paths and changes during replacement. Exercise Git scope at exit, ignored settings, environment timestamps without content reads, ignored output, later documentation edits, corrected reports and stale reviews. Never start a real job in tests.
- Refuse Codex for all six roles on security work across routes, fallback and lead. Refuse Codex project settings, hooks and rules before any Codex call. Change ignored and dependency files after a review. Leave failed, crashed and stale reviews unfinished. Swap reports between jobs and replace saved failures. Repeat team role names in agent subfolders. Put each program inside the project. Check that unrelated secrets are not passed on.

- Exercise configurable memory limits and 80% warnings, cross-platform line endings, synchronization preview, missing and drifted installed files, invalid manifest paths and symlinks.
- Verify owner-approved migration manifest coverage, effective instruction precedence, native memory loading and actual denied-write/denied-external-action probes in an isolated host.

- Exercise missing canonical skills, linked paths, Windows reserved names, invalid schema and preflight failure without writes. Verify Claude restricted tools and Codex parent-session permission inheritance in actual clients; see [platform compatibility](PLATFORM-COMPATIBILITY.md).
