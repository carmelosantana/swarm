---
name: status
description: Summarizes an existing Swarm run. Use when asked which agents are working, what finished or where a run is blocked.
---

# Report progress

Read [dispatch](../setup/references/dispatch.md) first. In flat installs use
`../swarm-setup/references/dispatch.md`.

Use a read-only snapshot of the coordinator's recorded assignments and
delivered results. Follow the host's update rules. Never poll a worker
that reports completion automatically.

List the active mode, team size, call budget, and each assignment's model,
effort, role, task, state, evidence or artifact, and blocker. Distinguish
queued work, idle capacity, reserved routes and unknown states. Report measured
usage and subscription pace only when available. If there is no recorded run,
say so. Do not start, retry or cancel work.
