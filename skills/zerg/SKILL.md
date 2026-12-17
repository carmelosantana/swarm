---
name: zerg
description: Expands a task across available providers. Use when asked to zerg a build, use every vendor or spread a plan across the full team.
---

# Zerg a task

Read [dispatch](../setup/references/dispatch.md) first. In flat installs use
`../swarm-setup/references/dispatch.md`.

Resolve the host catalog and user limits first. Choose one authorized model
per vendor across all available general-purpose providers. Prefer configured
seats, then the provider's designated default with supported effort. Skip
ambiguous routes and report them. Expand accounts only for an explicit
all-accounts request. Never count multiple accounts as different vendors.

Apply the destination skill's role rules before allocating seats. Exclude advisors
from builds and prototypes even with all accounts. For questions, include
an advisor only on explicit request. Report exclusions separately from failures.

| Request | Work |
|---|---|
| “Zerg this build” | Run [build](../build/SKILL.md) once with the expanded roster. Give independent tasks to different writers. Reserve other vendors for checks and review. |
| “Zerg this prototype” | Run [prototype](../prototype/SKILL.md) with one isolated variant per selected target. |
| “Zerg this question” | Run [ask](../ask/SKILL.md) with the expanded roster. Keep it read-only. |

In flat installs use `../swarm-<name>/SKILL.md`. Pass the resolved roster
directly into the selected procedure. Do not delegate coordination. Queue
ready work within the concurrency limit. Report active assignments, unused
capacity and missing coverage. Never multiply a plan to fill idle seats.
