---
name: build
description: Coordinates implementation of one production plan. Use when asked to build a final feature with multiple agents or implement an agreed plan together.
---

# Build together

Read [dispatch](../setup/references/dispatch.md) first. In flat installs use
`../swarm-setup/references/dispatch.md`.

Exclude advisors from writing, acceptance checks and review, including
when balancing spare capacity. Report any uncovered work.

Turn one production plan into one integrated change. If the user supplied
only a goal, derive a small plan first. Resolve any ambiguity that changes
the intended behavior before assigning writers.

| Stage | Coordinator |
|---|---|
| Baseline | Pin the base revision, preserve local edits, and record existing test failures. Identify dependencies, acceptance checks and the files each task owns. |
| Assign | Give each ready task one writer in an isolated checkout. Serialize overlapping changes. If isolation is unavailable, allow only one writer at a time. |
| Balance | Prefer idle qualified workers. Use one writer per independent task and one shared cross-vendor reviewer within the selected concurrency. Leave excess workers idle. |
| Verify | Unless waived, require a failing test before each change, then a passing run. Collect changed paths, commands, outcomes and unresolved risks. In `auto`, one targeted escalation may resolve a failing acceptance test. Review the resulting patch against the plan. |
| Integrate | Apply verified changes in dependency order. Hold dependents on failure. Run the combined checks and report each criterion with evidence. |

When the project already has a delegated development workflow, pass it the
plan and assignments once. Keep one coordinator. A blocked task stays open
until its owner succeeds or the user authorizes reassignment. Stop before
release or deployment.
