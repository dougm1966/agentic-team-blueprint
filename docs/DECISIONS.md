# Decisions

Framework baseline: one active manager and four specialist roles; project-independent policy; bounded parallel work; independent review and verification; durable records; explicit approval gates.

- Proposed: platform-native adapters with exact model metadata selected during adoption.
- License: MIT (owner decision, 2026-12-12).
- Automated installer, and additional platform adapters remain unresolved.
- No third-party skill code incorporated.

## Learning loop and operations (2026-12-12)

- Owner approved: learning loop for skills and roles, single-app fallback in both directions (default ON), skill loading for restricted roles, shared-skill pointers for Claude, and a shell for the Claude verifier.
- Workers read only their brief, its named files and the routing lines.

## Memory governance

- Owner approved mandatory document lifecycle and additional memory safeguards: bounded startup, targeted retrieval, size checks, archive and deduplication.
- Initial line/byte caps and discretionary retrieval budgets are defined in MEMORY-POLICY.md; exact token measurement and native hooks remain unverified.

## Platform portability

- Owner approved canonical roles and skills, generated adapters, synchronization and format checks, mandatory gate and extensibility.
- Drop-in conversational onboarding is preferred; no mandatory wizard, terminal or API keys. Native runtime compatibility remains pending.

## Existing-project onboarding

- Owner approved mandatory read-only audit and evidence-based migration for existing or uncertain projects as a core feature.
- Preserve useful agents, skills, application behavior and history; compare against actual source before recommending changes. Exact migration scope requires separate owner approval.
