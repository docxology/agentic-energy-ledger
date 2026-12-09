# Self-accounting: the ledger accounts for its own construction

`usage.json` — prompt-free, deduplicated provider usage of the build session (23 requests; snapshot taken before the
final publish steps, so a handful of later requests are not included: this is a lower bound).
`steps.json` — step windows and the question. `build.py` — rebuilds `ledger.jsonl`, `REPORT.md`, `report.json`.

**Finding.** Cache-read tokens (3.33M) outnumber output tokens (41.8k) ~80:1 but are priced far lower per token, so under
the assumed coefficient bands the question "is energy output-dominated?" stays essentially undecided
(posterior ≈ 0.5, **≈0.003 bits** gained). The ledger therefore reports an enormous J/bit for this question. That is the
correct, uncomfortable output: the energy was spent, and almost no uncertainty about *this* question was removed. Narrowing
the coefficient bands (measured or published per-token energy) is what would resolve it.

Reproduce: `uv run python research/self_accounting/build.py`
