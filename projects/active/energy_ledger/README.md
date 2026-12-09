# energy_ledger

Per-step accounting of **agentic tokens (by model)**, **energy in joules (with uncertainty bands)** and **bits of uncertainty reduced** about a stated question, plus a protocol to **measure local-LLM energy** (Ollama) so joules-per-token can rest on measurement. Its first measurement is its own creation ([manuscript](manuscript/)).

| What | Where |
|---|---|
| Library + CLI (`python -m energy_ledger`) | `src/energy_ledger/` |
| Tests (real loopback Ollama-protocol server, no mocks) | `tests/` |
| Self-accounting analysis (thin) | `scripts/creation_analysis.py` |
| Local calibration on your hardware (thin) | `scripts/calibrate_local_llm.py` |
| Committed prompt-free usage data of the creation | `data/creation_*.json` |
| Manuscript (rendered with the template pipeline) | `manuscript/` |

```bash
uv run pytest projects/active/energy_ledger/tests --cov=projects/active/energy_ledger/src
uv run python scripts/pipeline/stage_02_analysis.py --project active/energy_ledger
uv run python scripts/pipeline/stage_03_render.py --project active/energy_ledger   # needs pandoc, xelatex, pandoc-crossref
uv run python scripts/pipeline/stage_04_validate.py --project active/energy_ledger
```

## Exact vs. assumed

| Quantity | Status |
|---|---|
| Token counts per model, timestamps | **Exact** (provider `usage`, de-duplicated by message id) |
| Hosted-model joules/token, PUE | **Assumed** bands (providers publish none); always reported as low/central/high |
| Local-model joules/token | **Measured** when `calibrate_local_llm.py` is run with a meter; **not yet run** |
| Advisor-model tokens | Not in transcript usage; **not counted** (lower bound) |
| Bits | Entropy reduction (gameable) and, once resolved, proper log score |

Never quote a joule figure without its band and this caveat.
