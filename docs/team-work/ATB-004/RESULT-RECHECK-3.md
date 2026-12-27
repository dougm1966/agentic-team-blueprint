# ATB-004 | Outside launcher and unfinished returns

Received 2026-12-27, Codex Builder: the Claude lead's H1, H2, M1 and L1 assignment, the [third recheck](REVIEW-RECHECK-3.md), [previous Builder result](RESULT-RECHECK-2.md) and local `h.py`, `a.py`, `pyc.py`, `c.py` and `v.py`.

The worktree started clean on `job-start-and-finish-checks` at `b8734e1eda7a7d503db6e7298c5b63fb795a2318`. The status and handoff still named an earlier revision. Git showed the second fix and the third recheck already committed. The owner assigned Claude to lead and Codex to build. This report covers Builder self-tests only. Separate Claude review and verification are pending. No network, real model calls, security review, real user installation, commit or push.

## Design

**One per-user installation.** The installer in `scripts/sync-team.py:110` checks the release templates, copies 44 files from the trusted Blueprint and verifies the written bytes. It writes `hashes.json` last. Verified local copies of the setup data let init and update work without importing or executing anything from a project, even when the project is this Blueprint. The real default is `$HOME/.agentic-team/launcher/v1/job.py`. An absolute `AGENTIC_TEAM_HOME` replaces `$HOME/.agentic-team`. Notes default to `records` under that home. `AGENTIC_TEAM_LEDGER` overrides just the notes location.

The entry in `scripts/launcher.py:4–61` requires `-I -S -B`, checks paths and hashes including its own, and compiles the verified source bytes for the four modules. There is no helper-directory search or cache loading. The Codex default reader lives in `scripts/check-installed.py:60`. `scripts/check-installed.py:42` builds the quoted command used by recovery advice. The [trust model](../../GUIDE.md#trust-model) explains why the host must protect the installation, interpreter, tools and outside records.

**Compatibility.** A new project gets 35 files. Its only launcher script is the refusal notice in `scripts/project-stub.py`. It never forwards arguments or loads helpers. This tells people with old commands where to go. An update also replaces approved, unchanged old checker entry points with that notice using the existing recoverable update path (`scripts/job.py:1687–1711`). This avoids silently deleting files. Customized and unlisted copies remain for owner review.

**Durable return state.** `expected.json` keeps one open entry per dispatched job under the existing outside record lock. A clean return removes only its own entry after the scope comparison, record comparison and exit publication. A scope violation with completed checks remains in the exit as a hard stop. A partial return keeps the old list active, including after lock release. The `expected.required` marker prevents a missing or unreadable list from becoming an invitation to learn the current project state.

## Finding evidence

The eight new regression cases were run first on the original implementation. All eight failed assertions in 16.950 seconds. The original G2, G2b and G3 tests used the old local entry. Their final versions run the installed command in a fresh Python process. The model calls are fake throughout. All job source references in the table are in `scripts/job.py` unless stated otherwise.

| Finding | Source | Test and observed result |
|---|---|---|
| H1, G1 | 645–670, 878–936, 1344–1388 | `tests/test_job_records.py:619`. The old finish printed “Job complete” with the failed review hidden. The failed application snapshot now leaves the missing blocker in `exit.json` and the run open. Restoring the manifest cannot produce a completion. |
| H1, G1b and G1c | 753–797, 878–936, 1358–1388 | `tests/test_job_records.py:626,632`. Hiding the classification or the stopped job previously let preview continue. The new preview, run and finish stop before preflight or dispatch. The saved exit names the hidden records. |
| H1, G1d | 743–818, 878–936, 1363–1388 | `tests/test_job_records.py:640`. A real Windows junction replaces the team folder. The exit cannot be written. Restoring the folder and hiding the failed review still leaves T2/b open and no completion. |
| L1, K | 753–818, 1092, 1344–1349, 1381–1388 | `tests/test_job_records.py:658,671,689,699`. Interrupting exit publication after hiding a review blocks an unrelated dispatch and the original finish. An unwritable exit survives a sibling return. A failed record comparison stays open even with an exit. Missing evidence and a changed decision both prevent confirmation. |
| H2, G2 and G2b | `scripts/launcher.py:4–61`, 987–992, 1024–1058 | `tests/test_launcher.py:72,76,127,208`. The original job returned clean with ignored bytecode. Both the helper cache and standalone module now appear in the scope violation. A new job stops. Neither sentinel runs on the next command. Ignored dependency files, directories and link targets are also checked. |
| M1, G3 | `scripts/launcher.py:14–61`, 4–6, 1687–1711 | `tests/test_launcher.py:79`. The original second command printed the edited project sentinel. While that file is changed, the outside help and finish commands now use the verified code. The edit is then restored. |

## Checks

Windows, Python 3.12.8 standard library and local Git. Ran from `<repo>`. The test PATH contained only Python, Git and Windows system directories. Ordinary fixtures used worktree temporary directories. `ATB_TEST_USER_TEMP` pointed to the system temporary directory for one disposable launcher home per test. Tests override the launcher home, ledger and Codex settings. No real user launcher files were used.

- `python -B -m unittest discover -s tests -k test_g1 -k test_g2 -k test_g3 -k test_k_killed -v` reproduced all eight cases. The fixed rerun also passed the separate-job, killed-review recovery and idle archive controls.
- `python -B -m unittest discover -s tests -p test_launcher.py -v` passed all nine final cases. Lines 96–206 cover changed and missing files, linked copies, reinstall, isolated imports, refusal of a project destination, fresh setup, preview and upgrade of all three legacy entry points. A separate process confirmed all four modules came from the installed folder and neither project nor helper directories were on `sys.path`.
- `tests/test_job_records.py:317,332,355,713` cover genuine owner confirmation of exact bytes, failed review recovery, overlapping jobs with reserved paths and clean idle archiving. `tests/test_refusal_advice.py:320,376,644` exercise the source refusal guard, open-run instructions and loss of the outside list.
- The first full run exposed a missing-package fixture inside the target. The new location check correctly reached a different error. Moving the fake package outside the project restored the intended check. A separate installer experiment also treated any ancestor Git marker as a project. That blocked the default profile location. Installation now checks the Blueprint, installed team manifests and resolved paths. Startup also checks the current project and interpreter paths. A run already in progress when the recovery help changed still held the old expected wording. Its only failure was the help-table comparison. Both help tables passed after reloading the test.
- Final `python -B -m unittest discover -s tests` exited 0 in 630.106 seconds. Of 244 tests, **243 passed and one skipped**, up from 226 passes and one skip. All 17 added cases passed. Native Claude discovery skipped because the real CLI was deliberately off PATH. The refusal guard exercised all 177 sites in the job and installed-check sources.
- `python -I -S -B scripts/sync-team.py --write` regenerated the approved manager and governance copies. `python -I -S -B scripts/sync-team.py --check` passed for 24 templates. The requested Blueprint source check `scripts/check-memory.py` with the same Python isolation flags and `git -c core.whitespace=cr-at-eol diff --check` passed.
- A local check of the 33 changed and new paths verified 120 document links and fragments, scanned current instructions for retired commands and parsed the changed Python sources with the 3.11 grammar. Python 3.11 itself was not run. Final Git status showed the same HEAD, an empty index diff and no stray test folders.

## Installed projects and owner steps

Follow [the exact upgrade steps](../../ADOPTION.md#update-an-installed-project). Stop all projects using this installation, preserve evidence and back up both sides. Install from an approved idle release. From the project root, preview and apply with the outside command. Review hand merges, retire local executable copies and replace old shortcuts. Use the outside installed and memory checks. Leave the Blueprint's own source files intact.

For an [open run](../../GUIDE.md#recover-an-open-run), stop leftover processes, preserve unexpected records and restore all expected bytes and notes. Retry for the decision template. The owner writes the actual decision, retries and runs the separately printed confirmation with the exact digest while idle. A missing exit becomes a failure. A hand-written exit alone cannot close the mark. Resolve each mark before archiving. If evidence cannot be restored, keep the project stopped.

## Remaining limits and handoff

The outside entry and hash list are the starting point of trust. Code with the user's own rights can replace them, change locks or notes, or run owner commands. The launcher cannot discover every unrelated writable directory, authenticate a human, stop surviving children, recover deleted evidence, attribute overlapping edits or detect every change undone between observations. Keep the installation and ledger outside all projects. An interim Git status warned about an optional user ignore file and temporary fixture directories in use. No native model, real deployment, live adoption, macOS or Linux acceptance was attempted.

## Doc/skill fixes found

Updated the canonical manager and governance instructions, generated both apps' copies, and aligned the setup, usage, memory, report and closing instructions. The knowledge index already links the guide, adoption steps and task history. No routing settings or model choices changed. The [handoff](../HANDOFF.md) and [checklist](../../EXECUTION-CHECKLIST.md) retain the Claude lead's receipt, separate review and verification steps before the owner considers a merge.
