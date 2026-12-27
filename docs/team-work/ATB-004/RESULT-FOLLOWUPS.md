# ATB-004 follow-up Builder result

Received 2026-12-27, Codex Builder: the Claude lead's [F-1 through F-3 assignment](REVIEW-FOLLOWUPS.md). The worktree was clean on `job-start-and-finish-checks` at `1e6e6136e55c289b9c96a0271892b77a1ba04be3`. The earlier L-1 through L-7 changes are in `f8a1b2459f53667f1c49673dbcb4b2bdbecc9c74`.

## Regression evidence

Windows, Python 3.12.8, Git 2.50.1.windows.1. Run from the Blueprint root with `python -B -m unittest discover -s tests -k FILTER -v` using the filters below. These tests used real Git, temporary projects and simulated model responses.

| Filter | Before the code change | After the code change |
|---|---|---|
| `test_f1` at `tests/test_jobs.py:1095` | The verifier stopped on `.pytest_cache/.gitignore`, `pkg/.mypy_cache/.gitignore` and `.ruff_cache/.gitignore`, each containing `*`. | `scripts/job.py:44,975–980` filters just those direct cache names from the extra listing. The verifier returned `outside: []`, recorded a passing review and the build finished. |
| `test_l2_new` at `tests/test_jobs.py:1107` | The outside list had two unwanted entries, `.venv/.gitignore` and `pkg/node_modules/lib/.gitignore`. | `scripts/job.py:1062–1065` skips both dependency trees. Hidden, ignored, vendor, unknown cache and nested ignore files still stop the job. Additional checks for tracked and visible cache files also passed. |
| `test_f2` at `tests/test_launcher.py:74` | Windows tried to load the invalid fixture `git.exe` and returned WinError 216. The clean fixture's absolute path assertion also failed on bare Git. | `scripts/sync-team.py:112–118,130–136` resolves Git once, checking the absolute and real paths as in `check-memory.py`. A Blueprint executable first on PATH was refused before launch and no target was created. `tests/test_launcher.py:53` checks both command paths. `test_l4_install` also passed. |

## Additional checks

- With the dummy `git.exe` in the release root and the normal external Git directory on PATH, the installer reached the dirty checkout refusal. The two Git resolver function bodies matched in a Python syntax tree comparison.
- A temporary Windows junction at `.git/hooks` stopped the job with `Linked path: .git/hooks` before any fake model execution.
- A disposable Git repository read the existing HEAD objects with a separate index. The installer refused an ordinary edit to its own source. After marking that same file `assume-unchanged` in the disposable index, Git reported clean and the installer copied the edited bytes while printing the original revision. The temporary repository and installation were removed.
- `docs/GUIDE.md:304–305,354` documents both limits, the Git location and the cache exceptions. `docs/PROJECT-STATUS.md:3–5` and `docs/team-work/HANDOFF.md:3–11` distinguish the committed earlier work from this pending pass.

## Verification and transfer

- `python -B -m unittest discover -s tests -v` exited 0 in 830.392 seconds. **250 total, 249 passed, 1 skipped, 0 failed**. PATH contained Python, Git and Windows system directories. Native Claude discovery skipped because the real CLI was off PATH. The test harness used temporary installation homes with `ATB_TEST_USER_TEMP` set to the system temporary directory.
- `python -I -S -B scripts/sync-team.py --check` passed for all 24 templates. `python -I -S -B scripts/check-memory.py` passed. The local wording and link check passed for 70 links across the four changed documents.
- `git -c core.fsmonitor=false -c core.whitespace=cr-at-eol diff --check` passed. The default whitespace check flagged carriage returns in added lines of CRLF files. The existing line endings were preserved.

The cache writes were simulated. No native model or sandbox test, real profile installation, security review, network access, commit, push or merge. Python 3.11, macOS and Linux were not tested.

## Doc/skill fixes found

Claude lead to reconcile the stale review instruction at `docs/EXECUTION-CHECKLIST.md:3`, retain the active entry through separate Claude checks and acknowledge the [handoff](../HANDOFF.md). The [knowledge index](../../KNOWLEDGE-INDEX.md) already points to the relevant documents. No skill changes.
