# ATB-009 independent review

2026-12-30. One fresh Claude session that did not build the work reviewed it twice and changed nothing. The builder was a Codex session.

## First look: CHANGES NEEDED

Full suite in one process: 279 tests, OK, 1 skipped. Checks A1 to A9 passed. One blocking finding: the installed check skipped an app's role files unless the model table spelt the app exactly "Claude" or "Codex", so a row saying "Claude Code", or a missing table, hid roles with no model chosen. Seven wording notes.

## Second look, after the fix: PASS once one paragraph was reworded

- The check now skips an unused app's files only when the table has rows and every app entry is Claude or Codex. Hand trials: a Codex-only project passes with no open line; "Claude Code", a deleted table, an unset row, a fresh project and a two-app project with a placeholder all report open. Ten other spellings were tried; none hid a gap. Two new tests cover the finding; older tests are untouched.
- The six wording notes sent to the builder are resolved. No approval rule weakened: nothing changes before a yes, each merge gets its own yes, and a Codex-only project is still asked to approve Codex as the security app.
- Following the skill on a practice project, the first reply had four questions, the policy as one list a single yes accepts, and no tables or hashes. The policy status changes only after the owner confirms.
- Focused tests (installed, setup, private terms, memory, sync), template sync and memory check pass. The skill is 113 lines.
- Wording corrected by the lead after this look, as the reviewer worded it: the open-message paragraph in `docs/INSTALLED-CHECK.md`, one README sentence and one skill sentence.

## Notes, not fixed

- When an app cell is unset on a one-app project, the open message names six roles and not one. Nothing is hidden.
- The builder's sample reply asks its last question before the file list; the skill says to end with the list and the question.

## Not checked

A live Codex session and real model names; skill steps 5 to 7 on the practice project; the update path; the full suite after the fix round (the builder reports it passing; only `model_question` changed in code).
