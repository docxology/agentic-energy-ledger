# `infrastructure/ledger/` — agentic energy & information ledger

Counts provider-reported **tokens per model per step**, converts them to **joules with explicit
uncertainty bands** (plus measured local compute), and measures **bits of uncertainty reduced**
about a stated question. Reports **joules per bit** and the ratio to the **Landauer limit**.

```bash
L=output/ledger/ledger.jsonl
uv run python -m infrastructure.ledger --ledger $L question --text "Does X hold?" --hypotheses yes,no
uv run python -m infrastructure.ledger --ledger $L begin explore      # agent step (time window)
uv run python -m infrastructure.ledger --ledger $L end
uv run python -m infrastructure.ledger --ledger $L run --name tests -- uv run pytest -q   # metered command
uv run python -m infrastructure.ledger --ledger $L belief --step explore --after '{"yes":0.8,"no":0.2}'
uv run python -m infrastructure.ledger --ledger $L resolve --truth yes     # optional: enables proper log score
uv run python -m infrastructure.ledger --ledger $L report --transcripts ~/.claude/projects/<proj>
uv run python -m infrastructure.ledger --ledger $L export-usage --transcripts <dir> --out usage.json  # prompt-free, committable
```

## What is exact vs. assumed

| Quantity | Status |
|---|---|
| Token counts (input / cache-write / cache-read / output / thinking), model id, timestamps | **Exact**: provider `usage` fields from Claude Code transcripts, de-duplicated by message id |
| Step attribution | Exact given step windows `[start, end)`; requests outside any step are `(unattributed)` |
| Local compute energy | Measured via Intel RAPL when readable, else **estimated** CPU-seconds × watts (method is recorded per step) |
| Joules per token | **Assumption.** Providers publish no per-token energy; defaults are wide low/central/high bands (`energy.py`) and every report carries the band. Override with `--energy-model file.json` |
| Datacenter PUE | Assumption band (1.1–1.5) |
| Advisor-model tokens | **Not counted** when the transcript does not report them; the report says so (lower bound) |
| Landauer limit | Exact physics: `k_B·T·ln 2` ≈ 2.87e-21 J/bit at 300 K |

## Information measures

* `entropy_reduction = H(prior) − H(posterior)`: a running estimate. **Gameable** by overconfidence.
* `log_score_gain = log2(posterior[truth] / prior[truth])`: a proper score, available once the question
  is `resolve`d. Confidently wrong beliefs lose bits. Prefer it for any claim of "bits gained".
* `uncertainty.probability()` propagates coefficient uncertainty (log-uniform, correlated per tier/category,
  seeded) into the probability of a decision about the accounting itself.

## Integrity

The ledger is append-only JSONL, hash-chained (`prev`, `hash`); `verify` / `report` refuse an edited,
reordered, or truncated-in-the-middle ledger. It proves tamper-evidence, not truth of what was logged.

Modules: `models`, `energy`, `power`, `information`, `store`, `transcript`, `steps`, `accounting`,
`uncertainty`, `cli`. Tests: `tests/infra_tests/ledger/`. Thin orchestrator: `scripts/ledger/metered_pipeline.py`.
