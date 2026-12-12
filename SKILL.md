---
name: cc-usage
description: Show current 5-hour Claude Code token burn, cost estimate, and top burning projects. Use when asked about usage, rate limits, quota, or how much you've spent.
---

# cc-usage

Prints token spend for the rolling 5-hour window straight from your local
transcripts, with a cost estimate and a per-project breakdown.

    python3 ~/.claude/skills/cc-usage/scripts/usage.py

Reads `~/.claude/projects/**/*.jsonl`, sums `message.usage`, prices by model
family (opus/sonnet/haiku rates, cache writes 1.25x, cache reads 0.1x) and shows
how close you are to the 5h token budget. Everything is local — no network.

Notes:
- Short windows look empty after a break; that is just the window rolling off.
- `--help` for what it counts.
- Costs are estimates against API list prices, not billing truth — a Max plan
  does not bill per token.
