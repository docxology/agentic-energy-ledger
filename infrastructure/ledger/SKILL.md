---
name: agentic-energy-ledger
description: >
  Account for tokens, models, energy (joules, with uncertainty bands) and bits of uncertainty reduced for a research
  process. Use for: starting a question with a prior, marking agent steps, running metered commands, ingesting
  Claude Code transcripts, recording beliefs, resolving the question, and reporting J/bit vs the Landauer limit.
  CLI: python -m infrastructure.ledger {question,begin,end,run,belief,resolve,verify,export-usage,report}.
  Library: infrastructure.ledger (Ledger, EnergyModel, parse_transcript, build_report, Belief).
---

# Agentic energy & information ledger

1. `question` — state the question, hypotheses, prior (uniform by default = max entropy).
2. Work in named steps: `begin NAME` / `end` for agent work, `run --name NAME -- cmd` for commands.
3. After each step that changes your mind: `belief --step NAME --after '{...}'`.
4. When ground truth is known: `resolve --truth H` (enables the proper log score).
5. `report --transcripts <claude project dir>` (or `--usage-json`) → per-step tokens, joules band, bits, J/bit.

Always quote the energy band and that coefficients are assumptions. See `README.md` for the exact-vs-assumed table.
