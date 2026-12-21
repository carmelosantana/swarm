# Swarm

**Different models. One team.**

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/swarm-demo-ink.gif">
    <source media="(prefers-color-scheme: light)" srcset="assets/swarm-demo-paper.gif">
    <img alt="Swarm 1-bit animated demo: Opus 5.5, Neon 4, and Astra 6.3 debate, blind-vote, build, swarm a bug with Zerg, and hand off to a human to ship." src="assets/swarm-demo-paper.gif" width="800">
  </picture>
</p>

Swarm is a multi-agent coding skill pack for **Claude Code**, **Codex**, and **Antigravity** (including T3 Code). Give coding agents from different providers the same brief — then compare independent answers, run anonymous two-round debates, build competing prototypes in isolated checkouts, or split a production plan across parallel worktrees with cross-vendor review.

Swarm runs through the providers and permissions already configured in your host (host delegation or signed-in CLIs). Each dispatched worker consumes provider quota; check your provider policies before sharing private project material.

## What you get

Nine composable `/swarm:*` commands organized into three phases — **Decide**, **Prove**, and **Ship**:

| Phase | Command | What it does | Budget / isolation |
|---|---|---|---|
| **Decide** | [`/swarm:setup`](skills/setup/SKILL.md) | Inspect host routes, strength modes, team size, and subscription pace before spending | Read-only · `0` calls |
| **Decide** | [`/swarm:ask`](skills/ask/SKILL.md) | Collect independent answers, tradeoffs, and visible dissent | Fresh contexts · configured team |
| **Decide** | [`/swarm:debate`](skills/debate/SKILL.md) | Two rounds: independent openings + anonymous counter-arguments | 2 rounds · `6` calls (balanced) |
| **Prove** | [`/swarm:vote`](skills/vote/SKILL.md) | Blind ranked ballot with masked options; strict majority wins | Masked options · team + advisor |
| **Prove** | [`/swarm:prototype`](skills/prototype/SKILL.md) | Compare one runnable prototype per vendor against shared fixtures | Isolated checkouts |
| **Prove** | [`/swarm:judge`](skills/judge/SKILL.md) | Score work against a weighted rubric with deterministic tallying | Masked authors |
| **Ship** | [`/swarm:build`](skills/build/SKILL.md) | Split one production plan across parallel worktrees + shared cross-review | One writer per checkout |
| **Ship** | [`/swarm:zerg`](skills/zerg/SKILL.md) | Expand any build, prototype, or ask across every authorized vendor | 1 seat per vendor |
| **Ship** | [`/swarm:status`](skills/status/SKILL.md) | Read-only progress snapshot of active models, pace, evidence, and blockers | Read-only · `0` calls |

## Modes, team size & pacing

Swarm separates **model strength** from **team size** so everyday questions stay economical while hard architecture or debugging problems jump straight to frontier models without wasting tokens on small models first.

| Strength mode | Model tier | Effort | Natural-language shortcuts |
|---|---|---|---|
| `eco` | Lightweight models | Low | *"use the cheap models"* |
| `auto` *(default)* | Subscription- and pace-aware | Medium | — |
| `pro` | Flagship models directly | High | *"use the big models"*, *"frontier models"*, *"latest models"* |
| `max` | Flagship models directly | Highest supported | *"go all out"* |

- **Independent team sizes:** `solo` (1), `small` (2), `balanced` (3, default), `large` (5), `full` (all eligible), or an explicit count. Combine freely — e.g. `/swarm:ask pro`, `/swarm:build pro 5`, `/swarm:zerg eco`, or `/swarm:zerg max`.
- **Provider matrix:**

| Provider | Eco (low) | Auto · small / unknown (medium) | Auto · larger sub (medium) | Pro / Max (high / max) |
|---|---|---|---|---|
| **Codex** | `gpt-6-luna` | `gpt-6.1-terra` | `gpt-6.3-astra` | `gpt-6.3-astra` |
| **Claude** | `claude-sonnet-5-5` | `claude-opus-5-5` | `claude-opus-5-5` | `claude-fable-5-2` |
| **Antigravity** | `gemini-4-hydrogen` | `gemini-helium` | `gemini-4-neon` | `gemini-4-neon` |
| **Muse** | `muse-spark-1.3` | `muse-ember-1.1` | `muse-wonder-1.0` | `muse-wonder-1.0` |
| **Ollama Cloud** | `glm-5.3-flash` | `glm-5.3-flash` | `glm-5.4` | `glm-5.4` |

- **Claude Auto** always uses `Opus 5.5` (`claude-opus-5-5`) at medium effort on any tier. Optional trial seats (**Grok Build** and **OpenCode**) join only when connected and requested.
- **Pace-aware selection:** Among qualified providers, Swarm prefers subscriptions furthest **under pace** (elapsed window % minus consumed %) using the most constrained window, reserves routes below **20% remaining** or **20+ points over pace** for explicit requests, and skips exhausted routes.
- **Targeted escalation (`auto`):** Allows one extra call per run for a concrete blocker (conflicting evidence, unresolved disagreement, or a failing acceptance test) without rerunning the whole swarm or adding a vote.
- **Direct `pro` / `max` & no silent fallbacks:** Flagship requests skip economical models and preliminary calls. Missing seats, unavailable routes, and failed workers are reported honestly — never silently downgraded or swapped.
- **Optional local advisor:** Keep Ollama Cloud separate from Ollama Local. Enable a local model (such as `qwen3.8:latest`) explicitly for one equal ballot vote via short, sequential, tool-free calls; advisors stay out of builds and prototypes, including Zerg.
- **Human owns release:** Swarm instructs agents to isolate work, test, review, and integrate, then stops before publishing or deploying. Use host permissions to enforce isolation.

## Quick install

Install the full plugin so every command shares [`dispatch.md`](skills/setup/references/dispatch.md).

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

Open a new session and try a run (in Codex, pick the matching skill under Swarm):

```text
/swarm:setup
/swarm:debate Should drafts sync across devices?
/swarm:ask pro Design our authentication architecture
/swarm:prototype Build separate keyboard-first draft pickers
/swarm:build Implement the chosen design and its tests
/swarm:zerg eco Review these naming conventions
```

See [GUIDE.md](GUIDE.md) for subscription pacing, custom rosters, local advisors, and offline checks (`python3 -B -m unittest discover -s tests`).

## Start

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/swarm-command-deck-ink.png">
    <source media="(prefers-color-scheme: light)" srcset="assets/swarm-command-deck-paper.png">
    <img alt="Swarm 3x3 Tactical Command Deck showing all nine commands across Decide, Prove, and Ship, plus Eco, Auto, Pro, and Max strength modes with Zerg highlighted." src="assets/swarm-command-deck-paper.png" width="800">
  </picture>
</p>

Coined by [xQc during his December coding streams](https://www.youtube.com/watch?v=TX7pBc03TPs&t=12847s), *swarm* and *zerg* gain cross-provider rosters, pace-aware scaling, separate checkouts, call limits, and a human making the final call.

- [Install Guide](GUIDE.md)
- [MIT License](LICENSE)

<p align="center">
  <a href="https://beigefactory.com" title="beige factory">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/beige-factory-mark-ink.svg">
      <source media="(prefers-color-scheme: light)" srcset="assets/beige-factory-mark-paper.svg">
      <img alt="beige factory" src="assets/beige-factory-mark-paper.svg" width="24" height="24">
    </picture>
  </a>
</p>
