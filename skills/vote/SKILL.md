---
name: vote
description: Runs a blind ballot on existing choices. Use when asked for a vote or consensus on names, proposals or prototypes.
---

# Vote on alternatives

Read [dispatch](../setup/references/dispatch.md) first. In flat installs use
`../swarm-setup/references/dispatch.md`.

1. Include the enabled local advisor unless the user limits the roster.
   Fix the electorate and criteria before voting. Deduplicate the options,
   keep a private attribution key and give the options neutral IDs.
2. In fresh contexts, give each voter the same options without authors or
   prior rankings. Request a ranked top three, reasons and any disqualifier.
   Accept one valid ballot per target. Record abstentions, invalid rankings
   and missing votes. Check claimed disqualifiers against the supplied facts.
3. Report first choices against the original electorate. A strict majority
   with no unresolved disqualifier wins. Otherwise report no consensus.
   Show the ballots, restore attribution and separate your recommendation
   from the count. Leave implementation to a separate request.
