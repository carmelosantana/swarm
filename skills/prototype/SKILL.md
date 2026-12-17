---
name: prototype
description: Builds independent disposable experiments. Use when asked to swarm a prototype, compare interactions or test a design before implementation.
---

# Prototype alternatives

Read [dispatch](../setup/references/dispatch.md) first. In flat installs use
`../swarm-setup/references/dispatch.md`.

Exclude advisors before assigning variants. Report any missing builders.

Fix one uncertainty, a small example, a shared budget and observable success
criteria. Give each model the same synthetic fixtures and checks, with a
separate output directory or isolated checkout. Keep other variants private.
Avoid production files, credentials and live services.

Each worker builds one runnable variant. Test-drive logic unless waived.
Exercise the happy path and a boundary case. Return the path, run command,
observed results and limitations.

Compare against the original criteria and recommend an approach. Preserve
every artifact. Stop before production integration.
