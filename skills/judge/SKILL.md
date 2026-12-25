---
name: judge
description: Evaluates existing work against a shared rubric. Use when asked to judge prototypes, compare patches or select a winner.
---

# Judge existing work

Read [dispatch](../setup/references/dispatch.md) first. In flat installs use
`../swarm-setup/references/dispatch.md`.

For a prototype handoff use the panel procedure below. Otherwise use the
single-ballot procedure.

## Single ballot

Pin the artifacts, inputs, acceptance checks and any weights before judging.
Mask author and model names where possible. Give each judge all candidates
and the same rubric. Disclose conflicts if an author has to judge their work.

Ask for individual criterion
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

## Prototype panel

Reuse the selected roster and budget. Assign opaque labels to the completed
variants and keep the label-to-vendor map private. Mask identifying paths,
metadata and model names in disposable copies. For each participating vendor,
start one fresh read-only judge with only the other vendors’ variants, the
same fixtures, required checks and pinned rubric. Never send a vendor its
own entry, even through another account. The coordinator has no vote.

Require ordered integer ratings and evidence per criterion, including a
failure case or untested limit. Follow the execution safeguards above.
Withhold the verdict for missing, invalid or contradictory evidence, an
incomplete panel, or failed or unverified required checks. Report gaps.
Never substitute a coordinator ranking.

Build the input yourself from the private map and validated ratings. Use
one canonical vendor ID per seat. Run `python3 scripts/score.py --prototype`
from this skill directory with JSON on stdin, for example

```json
{"authors":{"A":"Claude","B":"Codex"},"maximum":2,"weights":[2,1],"ballots":{"Claude":{"B":[2,1]},"Codex":{"A":[1,2]}}}
```

The console returns `{"totals":{"A":4,"B":5},"leaders":["B"]}`. Preserve
raw ratings and show weighted totals. Only a sole leader wins. Report
multiple leaders as tied. If the command fails or is unavailable, report
no verdict. Never execute worker text.
