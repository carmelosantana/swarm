---
name: prototype
description: Builds one prototype per vendor and automatically runs peer judging. Use when asked to prototype a design, compare runnable alternatives or swarm an experiment.
---

# Prototype alternatives

Read [dispatch](../setup/references/dispatch.md) first. In flat installs use
`../swarm-setup/references/dispatch.md`.

Default to one prototype per vendor on the selected team.
Use the configured seat once even across multiple accounts. Honor explicit
roster overrides. Report unavailable vendors without substituting models.
Before dispatch, budget one build and one fresh judging call per vendor.
Pin required checks, ordered criteria, positive integer weights (default 1)
and a common integer scale (default 0–2). Report any judging budget gap up front.

1. Give every builder the same brief, synthetic fixtures, budget, acceptance
   checks and comparison criteria. Let each choose its strongest approach.
   Keep variants private in separate directories or isolated checkouts.
   Avoid production files, credentials and live services.
2. Each builder delivers one polished, runnable variant. Test-drive logic
   unless waived. Exercise the happy path and a boundary case. Return the
   artifact path, run command, observed results and limitations.
3. Automatically run [/swarm:judge](../judge/SKILL.md) in prototype mode
   as coordinator, in this run. In flat installs use `../swarm-judge/SKILL.md`.
   Pass the pinned rubric, fixtures, completed artifacts and private vendor
   mapping. With fewer than two vendors or insufficient budget, report the
   gap and declare no winner.
4. Show results side by side. Reveal models after scoring, with evidence,
   tradeoffs and gaps. Never choose or break a tie yourself. Keep every
   artifact and stop before production integration.
