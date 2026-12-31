# Project status

Version 0.2.0 was published on 2026-12-31 at the owner's instruction, after [ATB-011](team-work/ATB-011/BRIEF.md) passed [independent review](team-work/ATB-011/REVIEW.md): an older installation now updates with no hand-typed hashes. [ATB-008](team-work/ATB-008/BRIEF.md) added the setup preview and passed [independent review](team-work/ATB-008/REVIEW.md).

[ATB-009](team-work/ATB-009/BRIEF.md) is built and passed [independent review](team-work/ATB-009/REVIEW.md): the setup skill's first reply is four yes-or-no questions with the policy as one list, and the installed check no longer reports an unused app's role files on a one-app project. It is part of 0.2.0.

The lead tried setup on a practice project in Codex. A fresh session started `team-verifier` by name on the model in its role file and listed the six project skills. Actual write limits and Claude Code loading remain unverified.

The first real update needed manual work on an older Codex-only installation. [ATB-011](team-work/ATB-011/BRIEF.md) passed the older installation fixtures, including all 17 missing files and preservation of owner edits. The builder's full run had 287 passes, two failures and one skip. Two older tests still expect manual hash entry and an outside guard on an idle project. The lead needs to reconcile these expectations, obtain fresh Claude review and repeat the real update after it passes.
