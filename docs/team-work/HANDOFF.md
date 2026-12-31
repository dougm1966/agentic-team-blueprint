# Current handoff

Received 2026-12-30, Claude lead: the owner's instruction to bring the Auditor and independent checking onto `main` without a mandatory launcher.

Received 2026-12-31, Codex builder: the ATB-011 brief and the test writer's acceptance tests for older installations.

Version 0.2.0 was published on 2026-12-31. [ATB-008](ATB-008/REVIEW.md), [ATB-009](ATB-009/REVIEW.md) and [ATB-011](ATB-011/REVIEW.md) passed independent review. Next: [ATB-010](ATB-010/BRIEF.md), the optional test gate, goes on `main`. No further project is updated until the owner approves a revision for it.

The lead saves the builder result and resolves two older expectations with the test writer. The guide test in `tests/test_jobs.py` expects manual hash entry. The five-role upgrade test in `tests/test_setup.py` expects an outside guard without job records or notes. Both tests remain unchanged by the builder. Next comes fresh Claude review, including the older Codex-only update from the skill. After review passes, the lead repeats the real update. Claude Code role loading and actual Codex helper write limits remain unverified.
