---
name: engineering-quality
description: Reusable engineering-quality guidance for an authorized task.
---

- Read current source, minimize changes, preserve existing behavior, use cohesive code and meaningful tests.
- Surface assumptions and avoid speculative features.
- Review dependencies and security.
- Update docs with code changes.
- Before adding code, search for an existing implementation and reuse it.

## Tests

- Write each test from a requirement or acceptance criterion. Test what a user or caller can observe, not internal details, so a refactor that keeps the behavior keeps the tests passing.
- Choose the kind of test by risk: unit tests for logic, integration tests where parts meet, end-to-end tests for critical workflows. There is no required mix and no coverage target.
- Mock only outside services. For database behavior use a real, isolated test database. Heavy mocking is a sign that decisions and input/output need separating: keep decisions in plain functions and input/output at the edges.
- Do not test the same logic again at every layer.
- A failing test means investigate the code first. Never weaken, skip or delete a test, or change an acceptance criterion, to get a pass. Report it to the lead instead.
- For a bug fix, write the test first and save proof that it failed before the fix. If the test cannot be made to fail before the fix, stop and report; do not fix what cannot be shown to be broken.

Canonical authority: AGENTS.md and docs/team-work/README.md in the adopted project.
