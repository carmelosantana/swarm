---
name: setup
description: Checks the team and its limits. Use when setting up Swarm, selecting models or checking which providers can participate.
---

# Set up Swarm

Read [dispatch](references/dispatch.md).

Inspect the host's authorized provider catalog without starting any agents.
Match each requested model to an enabled provider and supported effort.
Flag ambiguous accounts and any limits the host cannot verify.

Show local advisor availability separately from the default team. For example,
`/swarm:setup Enable Ollama qwen3.5:9b as a local advisor` adds a voter
for this conversation. Disable it on request. Use the provider default
if effort is unsupported.

Return a reusable prompt with the roster, roles, effort, concurrency and call cap.
List missing targets separately. Apply choices to this conversation.
Only save preferences if asked, using the host's private user settings.
Never put account identifiers or credentials in project files.
