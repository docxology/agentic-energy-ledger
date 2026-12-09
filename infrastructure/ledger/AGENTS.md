# `infrastructure/ledger/` — agent notes

**Purpose:** per-step token/model accounting, joule budget with uncertainty, and bits of uncertainty reduced.
See [`README.md`](README.md) for commands and the exact-vs-assumed table.

## Rules for agents

* Never present energy numbers without their low–high band and the "coefficients are assumptions" caveat.
* Never claim "bits gained" from `entropy_reduction` alone when a resolution exists; quote `log_score_gain`.
* Do not commit raw transcripts (they contain prompts). Commit `export-usage` JSON only.
* Do not edit a ledger by hand: the hash chain will (correctly) reject it. Append a corrective event instead.
* No mocks. Tests use synthetic transcripts written to `tmp_path` and subprocess CLI runs.
* Business logic stays here; `scripts/ledger/` only orchestrates.

## Files

| File | Role |
|---|---|
| `models.py` | `TokenUsage`, `UsageRecord`, `Step`, `StepTotals` |
| `energy.py` | `Band`, `EnergyModel`, joules/token defaults (assumptions), PUE, `landauer_joules_per_bit` |
| `power.py` | `LocalMeter` (RAPL or CPU-time estimate) |
| `information.py` | `Belief`, `entropy_reduction`, `log_score_gain` |
| `store.py` | `Ledger` hash-chained JSONL |
| `transcript.py` | Claude Code transcript → de-duplicated `UsageRecord`s; prompt-free usage JSON |
| `steps.py` | `run_step` metered command |
| `accounting.py` | `build_report`, markdown/JSON rendering |
| `uncertainty.py` | Monte-Carlo `probability()` over coefficient bands |
| `cli.py` | `python -m infrastructure.ledger` |
