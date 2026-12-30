# Drop-in onboarding

Copy this Blueprint into a separate, trusted folder outside your project, or provide its repository location to your AI development assistant. Do not overwrite existing files. Open the target project in your preferred desktop application and say:

> Initialize the Agentic Team Blueprint for this project. Investigate read-only first and follow the onboarding guide. Ask for approval before changing files.

## Assistant setup procedure

1. Identify the target project root, Git state, existing instructions, tools, native authentication and documentation. Do not mistake the Blueprint folder for the project root.
2. Classify the target as new or existing. A folder that already holds code, agent files, skills or instruction files is existing; an empty or freshly created one is new. For existing or uncertain projects, complete the mandatory [existing-project audit](EXISTING-PROJECT-AUDIT.md) and present its migration report before proposing team changes. Do not activate the new team during discovery.
3. Ask only for unresolved essentials: project goal, active lead, budget, permissions, data policy and verification expectations. Always ask for the models. Ask the owner: "Which app (Codex or Claude) and exact model should each of these roles use: manager, architect, builder, security builder, security reviewer, verifier, auditor?" The verifier needs a different provider's app from the builder, and the auditor a different provider's app from the manager. With one app only, set `ACTIVE ROUTE: single-app` and give the verifier a stronger model than the builder. Offer Codex's own configured default as the suggested answer: the `model` line above the first `[table]` in `~/.codex/config.toml` (or `CODEX_HOME`). Read only that line. Ask for Claude's model plainly, because its settings file can hold secrets. Security rows must name Claude. Record each answer in the model table in `docs/team-work/README.md` and in the model line of each role file, then have the owner approve the new hashes in `team-manifest.json`. Without an answer, leave `UNSET`, which stops launcher jobs only (with the launcher off the owner names the app and model in each brief), and report `model not chosen yet: ask the owner` as an open item.
4. Propose exact file additions and merges; reconcile conflicts with the owner. Never overwrite existing instructions, install dependencies or change global settings without approval.
5. After approval, follow [adoption](ADOPTION.md) for both adapters, shared skills, job checks and memory controls. Initialize fresh snapshots and preserve existing project history.
6. Reuse existing desktop or CLI authentication. No mandatory API key, provider, subscription or terminal wizard. If direct API integration is chosen, explain secure environment or credential-manager setup; never request keys in chat or commit them.
7. Verify installed role loading and supported models; never guess an UNSET setting. The launcher is optional and off by default; do not install it unless the owner asks. Check synchronization, memory, installed-file integrity and actual host permission boundaries as specified in [Installed checks](INSTALLED-CHECK.md). Adopt the approved manifest with the project. If Python is unavailable, document manual comparisons and mark automated gates pending; do not install Python without permission.
8. Report configured, verified and unavailable capabilities. Propose a harmless pilot for separate approval; do not automatically start it.

## Other platforms

Any assistant capable of reading project files can use the generic instructions conversationally. Native roles, delegation and tool permissions require platform-specific validation. Add adapters as needed; no native support is claimed before testing.

A terminal wizard remains optional future work.
