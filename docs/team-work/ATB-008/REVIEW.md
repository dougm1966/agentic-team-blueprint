# ATB-008 independent review

2026-12-30. A fresh Claude session that did not build the work read the brief, the result and the full diff, and changed nothing. The builder was a Codex session.

Verdict: PASS. No blocking findings.

## Checks it ran itself

- Full suite, one process per test file: 276 tests, OK, 1 skipped. Run side by side, three files showed four `Access is denied` failures on a file rename in launcher record publishing, code this change does not touch; each of those files passed when run alone.
- Template sync: PASS, 30 templates. Memory check: PASS.
- `init --preview` on an empty Git project: 39 "Would create" lines, "Preview only. Nothing was written.", project and user-account folder unchanged; the real `init` then created exactly those files. On a project with its own `AGENTS.md` and `.gitignore`: both listed as existing and skipped, with the merge-by-hand line.
- Acceptance checks A1 to A12: all PASS. REVIEW-8 items 1 to 9: all applied, and the changed lines agree with `AGENTS.md`, the role files and the brief template.
- The preview reuses init's own loop; plain `init` behaves as before; no new refusal. Only allowed files changed. Tests were not weakened.
- It followed the setup skill on an empty project and on one with its own `AGENTS.md`: both ended with both checks PASS and the owner's lines kept.

## Notes, not blocking

- The preview takes memory limits from the project's own file or the built-in defaults; that equals `init` only while the shipped limits file stays empty.
- The preview prints the "merge AGENTS.md by hand" line even when the file already matches the Blueprint's.
- Skill step 4 asks for the missing `AGENTS.md` lines before setup, but the exact list comes from the installed check after it.
- Skill step 5.3 says to record the policy approval without saying where.

## Not checked

Role loading, model support and permissions in either app; the Codex app; any launcher install; the full existing-project audit; the update path end to end; the state of the remote.
