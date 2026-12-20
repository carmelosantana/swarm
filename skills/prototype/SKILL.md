---
name: prototype
description: Builds one prototype per vendor for comparison. Use when asked to prototype a design, compare runnable alternatives or swarm an experiment.
---

# Prototype alternatives

Read [dispatch](../setup/references/dispatch.md) first. In flat installs use
`../swarm-setup/references/dispatch.md`.

Exclude advisors. Default to one prototype per vendor on the selected team.
Use the configured seat once even across multiple accounts. Honor explicit
roster overrides. Report unavailable vendors without substituting models.

1. Give every builder the same brief, synthetic fixtures, budget, acceptance
   checks and comparison criteria. Let each choose its strongest approach.
   Keep variants private in separate directories or isolated checkouts.
   Avoid production files, credentials and live services.
2. Each builder delivers one polished, runnable variant. Test-drive logic
   unless waived. Exercise the happy path and a boundary case. Return the
   artifact path, run command, observed results and limitations.
3. Compare vendors side by side. Identify each model and apply the shared
   criteria. Show strengths, tradeoffs and evidence gaps. Recommend a winner
   when the evidence supports it. With fewer than two vendors, report the
   coverage gap. Keep every artifact and stop before production integration.
