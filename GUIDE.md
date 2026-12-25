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

### Antigravity

```sh
agy plugin install carmelosantana/swarm
```

Open a new session. Use the skill picker in your host. Examples below use
Claude Code syntax. In Codex, select the corresponding skill under Swarm.

## Choose a mode & team

Start with `/swarm:setup` to inspect available routes, subscription tiers and
pace without spending calls. Change strength (`eco`, `auto`, `pro`, `max`) and
team size (`solo`, `small`, `balanced`, `large`, `full` or a count)
independently — see [README.md](README.md#modes-team-size--pacing) and
[`dispatch.md`](skills/setup/references/dispatch.md) for the full provider
matrix (Codex, Claude, Antigravity, Muse, Grok Build) and pace-aware rules.

```text
/swarm:setup Set team size to balanced and mode to auto
/swarm:ask pro Design our authentication architecture
/swarm:ask Use only Neon and Astra. Limit to two calls. Should drafts expire?
/swarm:build pro 5 Implement the new provider system
/swarm:zerg eco Review these naming conventions
```

### Connect Grok Build

Sign in to Grok Build in T3 on each host. Outside T3 use `grok login` and
check `grok models`. Choose Composer 2.5 for Eco and small or unknown Auto
plans. Larger Auto plans and Pro/Max use Grok 4.7 within plan limits.
Leave Fast off. A missing model leaves a gap in the roster. Swarm excludes
Ollama even when expanding to all accounts.

## Choose a task

| Skill | Example |
|---|---|
| [setup](skills/setup/SKILL.md) | Inspect routes, mode, team size and subscription pace. |
| [ask](skills/ask/SKILL.md) | Suggest a name for a local draft manager. |
| [debate](skills/debate/SKILL.md) | Challenge the case for automatic sync. |
| [vote](skills/vote/SKILL.md) | Vote on these three names in a blind ballot. |
| [prototype](skills/prototype/SKILL.md) | Build one draft picker per vendor and automatically judge the others on shared data. Each vendor gets a fresh judging call. The console tallies peer scores and preserves ties. |
| [judge](skills/judge/SKILL.md) | Compare the pickers on keyboard access and recovery. |
| [build](skills/build/SKILL.md) | Implement the chosen picker and its tests in one change. |
| [zerg](skills/zerg/SKILL.md) | Zerg this build across all available vendors. |
| [status](skills/status/SKILL.md) | Summarize the current assignments, pace and blockers. |

A balanced three-model debate uses six assignments across two rounds. A build
gives one writer to each independent task and uses one shared cross-vendor
reviewer within concurrency. Zerg expands the roster across every eligible
vendor at the active strength mode, subject to your limits. Check your provider
policies before sharing private project material.

## Test the plugin files

Run `python3 -B -m unittest discover -s tests` in the repository. These
checks inspect the package and instructions without calling any models.
