---
name: judge
description: Evaluates existing work against a shared rubric. Use when asked to judge prototypes, compare patches or select a winner.
---

# Judge existing work

Read [dispatch](../setup/references/dispatch.md) first. In flat installs use
`../swarm-setup/references/dispatch.md`.

Pin the artifacts, inputs, acceptance checks and any weights before judging.
Mask author and model names where possible. Give each judge all candidates
and the same rubric. Disclose conflicts if an author has to judge their work.

For a requested advisor, supply short anonymous evidence summaries to
everyone. Disclose what the summaries omit. Ask for individual criterion
ratings and brief reasons. The coordinator computes all weighted totals.

Require evidence per criterion, including a failure case or untested limit.
Use a disposable environment for authorized execution. Mark unsafe or
unavailable checks unverified. Preserve the originals.

Check each response against the exact candidate list and criterion order.
Preserve raw scores. For a common zero-based integer scale and positive
integer weights, run [scripts/score.py](scripts/score.py) from this skill's
directory once per judge. Supply the pinned candidates and rubric with
the ratings as JSON on stdin. Never execute a worker's text.

```json
{"candidates":["A","B","C"],"maximum":2,"weights":[2,1],"ratings":{"A":[1,0],"B":[1,1],"C":[2,2]}}
```

`python3 scripts/score.py` returns `{"A": 2, "B": 3, "C": 6}`. For other
scales or hosts, use equivalent deterministic arithmetic or mark totals
unverified. Flag arithmetic corrections. Keep ties visible. Withhold a
ballot with missing, invalid or contradictory evidence pending clarification.

Show the results by criterion, resolve factual disputes using evidence and
state which choice best meets the brief. If none passes a required check,
say so and explain the smallest change needed.
