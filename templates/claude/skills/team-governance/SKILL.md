---
name: team-governance
description: Reusable team-governance guidance for an authorized task.
---

- Lead: follow the canonical team guide. Worker: follow your brief and read only the files it names.
- One lead, bounded ownership, fresh independent review and durable handoff.
- Use the Builder row for ordinary builds. With --security yes, use the Security builder row and team-builder role, then a fresh, separate reviewer and verifier. All three use the security app named in the team guide, as do all security reviews. Label same-tool reviews "not cross-model" in the brief and report.
- If a provider flags a request, stop, tell the owner, and never reword or resend it.
- No inferred authorization or automatic next task.
- Check usage on the approved tool before building. Keep management and review separate from building.
- Check usage yourself. At 75% of a tool's usage window, start no new helpers on it.
- The launcher is optional. With `LAUNCHER: ON` in the team guide, use the outside launcher from the project root (`python -I -S -B "$HOME/.agentic-team/launcher/v1/job.py"`) for delegated jobs; on Windows use PowerShell only. With it OFF, hand out written briefs directly and start each helper fresh. Either way check the prompt, report and review before closing work, and use a verifier on a different model from the builder.
- Keep jobs from writing to `.git`. Check `git status --ignored` for unexpected files before accepting work. Back up job records with their outside notes. Only the owner confirms stops after restoring the named originals.

Canonical authority: AGENTS.md and docs/team-work/README.md in the adopted project.
