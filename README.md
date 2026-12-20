# Swarm

**Different models. One team.**

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/swarm-demo-ink.gif">
    <source media="(prefers-color-scheme: light)" srcset="assets/swarm-demo-paper.gif">
    <img alt="Swarm 1-bit animated demo: Opus 5.5, Neon 4, and Astra 6.3 debate, blind-vote, build, swarm a bug with Zerg, and hand off to a human to ship." src="assets/swarm-demo-paper.gif" width="800">
  </picture>
</p>

Swarm is a multi-agent coding skill pack for **Claude Code** and **Codex**. Give coding agents from different providers the same brief — then compare independent answers, run anonymous two-round debates, build competing prototypes in isolated checkouts, or split a production plan across parallel worktrees with cross-vendor review.

Swarm runs through the providers and permissions already configured in your host (host delegation or signed-in CLIs). Each dispatched worker consumes provider quota; check your provider policies before sharing private project material.

## What you get

Nine composable `/swarm:*` commands organized into three phases — **Decide**, **Prove**, and **Ship**:

| Phase | Command | What it does | Budget / isolation |
|---|---|---|---|
| **Decide** | [`/swarm:setup`](skills/setup/SKILL.md) | Inspect host routes, effort levels, and call limits before spending | Read-only · `0` calls |
| **Decide** | [`/swarm:ask`](skills/ask/SKILL.md) | Collect independent answers, tradeoffs, and visible dissent | Fresh contexts · `3` calls |
| **Decide** | [`/swarm:debate`](skills/debate/SKILL.md) | Two rounds: independent openings + anonymous counter-arguments | 2 rounds · `6` calls |
| **Prove** | [`/swarm:vote`](skills/vote/SKILL.md) | Blind ranked ballot with masked options; strict majority wins | Masked options · `3` votes |
| **Prove** | [`/swarm:prototype`](skills/prototype/SKILL.md) | Compare one runnable prototype per vendor against shared fixtures | Isolated checkouts |
| **Prove** | [`/swarm:judge`](skills/judge/SKILL.md) | Score work against a weighted rubric with deterministic tallying | Masked authors |
| **Ship** | [`/swarm:build`](skills/build/SKILL.md) | Split one production plan across parallel worktrees + cross-review | One writer per checkout |
| **Ship** | [`/swarm:zerg`](skills/zerg/SKILL.md) | Expand any build, prototype, or ask across every authorized vendor | 1 seat per vendor |
| **Ship** | [`/swarm:status`](skills/status/SKILL.md) | Read-only progress snapshot of active models, evidence, and blockers | Read-only · `0` calls |

## Default squad & guardrails

Start with `/swarm:setup` to verify which providers are authorized in your host without spending calls.

- **Default team (high effort):** `Fable 5.2` (`claude-fable-5-2`), `Neon 4` (`gemini-4-neon`), and `Astra 6.3` (`gpt-6.3-astra`).
- **Swap seats & local advisors:** Name any available models, say *"Opus instead of Fable"*, or enable an opt-in local Ollama advisor (one equal vote on ballots, tool-free sequential calls, kept out of builds and prototypes). Use `/swarm:zerg` to expand to one seat per authorized vendor.
- **No silent fallbacks:** Missing seats, unavailable routes, and failed workers are reported honestly — never swapped or fabricated.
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

Open a new session and try a run (in Codex, pick the matching skill under Swarm):

```text
/swarm:setup
/swarm:debate Should drafts sync across devices?
/swarm:prototype Build separate keyboard-first draft pickers
/swarm:build Implement the chosen design and its tests
```

See [GUIDE.md](GUIDE.md) for budgets, custom rosters, local advisors, and offline checks (`python3 -B -m unittest discover -s tests`).

## Start

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/swarm-command-deck-ink.png">
    <source media="(prefers-color-scheme: light)" srcset="assets/swarm-command-deck-paper.png">
    <img alt="Swarm 3x3 Tactical Command Deck showing all nine commands across Decide, Prove, and Ship with Zerg highlighted." src="assets/swarm-command-deck-paper.png" width="800">
  </picture>
</p>

Coined by [xQc during his December coding streams](https://www.youtube.com/watch?v=TX7pBc03TPs&t=12847s), *swarm* and *zerg* gain cross-provider rosters, separate checkouts, call limits, and a human making the final call.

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
