# Get started

Swarm is a set of instructions for your coding agent. It uses the providers
and permissions already available in your host. Each worker can consume
provider quota. Cross-provider work requires an authorized route to each
model, such as T3 Code delegation or an installed, signed-in CLI.

## Install

Choose your host. Install the whole plugin so the skills can share the
[dispatch instructions](skills/setup/references/dispatch.md).

### Claude Code

```sh
claude plugin marketplace add carmelosantana/swarm
claude plugin install swarm@swarm-skills
```

### Codex

```sh
codex plugin marketplace add carmelosantana/swarm
codex plugin add swarm@swarm-skills
```

Open a new session. Use the skill picker in your host. Examples below use
Claude Code syntax. In Codex, select the corresponding skill under Swarm.

## Choose a team

Start with `/swarm:setup` to see available routes without sending any tasks.
The default team is Fable 5.2, Neon 4 and Astra 6.3 at high effort. Name your
own models or say “Opus instead of Fable”. Missing seats are reported.
For a smaller run, try `/swarm:ask Use only Neon and Astra. Limit to two calls. Should drafts expire?`

### Optional local advisor

Enable a local model by name for this conversation. It gets one equal vote
in future ballots. Ask for it explicitly on a question, judgment or debate.

```text
/swarm:setup Enable Ollama qwen3.5:9b as a local advisor
/swarm:vote Rank Drafts, Shelf and Pocket for clarity
/swarm:judge Include the advisor. Rate these three names on clarity and tone, 0–2 each. Count clarity twice.
/swarm:debate Include the advisor. Should drafts expire after a week?
/swarm:setup Disable the local advisor
```

Swarm requests short, tool-free replies and schedules one local call at
a time. The coordinator checks ratings and computes totals. A four-model
debate costs eight calls. Advisors stay out of builds and prototypes,
including Zerg. These are instructions to the host. Use host permissions
to enforce isolation.

## Choose a task

| Skill | Example |
|---|---|
| [ask](skills/ask/SKILL.md) | Suggest a name for a local draft manager. |
| [debate](skills/debate/SKILL.md) | Challenge the case for automatic sync. |
| [vote](skills/vote/SKILL.md) | Vote on these three names in a blind ballot. |
| [prototype](skills/prototype/SKILL.md) | Build one draft picker per vendor and compare them on the same sample data. |
| [judge](skills/judge/SKILL.md) | Compare the pickers on keyboard access and recovery. |
| [build](skills/build/SKILL.md) | Implement the chosen picker and its tests in one change. |
| [zerg](skills/zerg/SKILL.md) | Zerg this build across all available vendors. |
| [status](skills/status/SKILL.md) | Summarize the current assignments and blockers. |

A three-model debate uses six assignments across two rounds. A build with
two ready tasks can give two models a task each and the third an independent
review. Zerg expands the roster, subject to your limits. Check your provider
policies before sharing private project material.

## Test the plugin files

Run `python3 -B -m unittest discover -s tests` in the repository. These
checks inspect the package and instructions without calling any models.
