# Generated platform templates

These files are not active native agent directories. Their sources are canonical/roles.json and canonical/skills/. See docs/SYNCHRONIZATION.md.

On Windows use PowerShell only. Install the per-user launcher from a clean, reviewed Blueprint and verify the printed commit. From the project root use that launcher to install and check both role sets and skill trees. Follow [adoption](../docs/ADOPTION.md) for approved merges, models and the hash manifest. For [upgrades](../docs/ADOPTION.md#update-an-installed-project), preserve job records and outside notes together.

During approved adoption, resolve MODEL_ID_REQUIRED using supported model IDs. Validate installed runtime compatibility. Copy Claude agents to .claude/agents, Codex agents to .codex/agents, Claude skills to .claude/skills and Codex skills to .agents/skills. Always copy .agents/skills, also for a Claude-only project: it holds the one full copy of each skill, and most Claude skills are pointers to it. A personal skill with the same name overrides a project skill in Claude Code. Preserve existing project files and approved platform-specific settings. Do not overwrite them automatically.
