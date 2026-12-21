---
name: setup
description: Checks the team and its limits. Use when setting up Swarm, selecting models or checking which providers can participate.
---

# Set up Swarm

Read [dispatch](references/dispatch.md).

Inspect the host's authorized provider catalog without starting any agents.
Match each requested model to an enabled provider and supported effort.
Flag ambiguous accounts and any limits the host cannot verify.

Check available subscription tiers and quota pace without dispatching work
(for example, Codex app-server rate limits, Claude `auth status`, or
Antigravity `agy usage --json` when installed). Ask once for unknown tiers in
setup and treat unconfirmed tiers as small.

Show the current strength mode (`eco`, `auto`, `pro`, `max`) and team size
(`solo`, `small`, `balanced`, `large`, `full` or an explicit count) and let the
user change either independently. Show pace status, reserved routes (below 20%
remaining or 20+ points over pace), and local advisor availability separately
from the cloud roster. For example, `/swarm:setup Enable Ollama qwen3.8:latest
as a local advisor` adds a voter for this conversation. Disable it on request.
Use the provider default if effort is unsupported.

Return a reusable summary with the mode, team size, roster, roles, effort,
pace, concurrency and call cap. List missing or reserved targets separately.
Apply choices to this conversation. Only save preferences if asked, using the
host's private user settings. Never put account identifiers or credentials in
project files.
