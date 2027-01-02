# energy_ledger

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25024886.svg)](https://doi.org/10.5281/zenodo.25024886)

Per-step accounting of **agentic tokens (by model)**, **energy in joules with low/central/high uncertainty bands**, **wall-clock time**, and **bits of uncertainty reduced** about a stated question. Its first measurement is its own creation ([manuscript](manuscript/), [archived v0.1.0 PDF](../../../artifacts/energy_ledger_combined.pdf)).

The library is standalone: it needs NumPy, Matplotlib and PyYAML, not the vendored template. The template is used only by the repository-level render/validate pipeline.

| What | Where |
|---|---|
| Library + CLI (`python -m energy_ledger`, `energy-ledger`) | `src/energy_ledger/` |
| Tests (real loopback Ollama-protocol server, no mocks) | `tests/` |
| Self-accounting analysis (thin) | `scripts/creation_analysis.py` |
| Local calibration on your hardware (thin) | `scripts/calibrate_local_llm.py` |
| Committed prompt-free usage data of the creation | `data/creation_*.json` |
| Manuscript (rendered with the template pipeline) | `manuscript/` |

## Install and run

From this directory:

```bash
uv sync --extra dev
uv run python -m energy_ledger --help
uv run energy-ledger --help
```

Or install it into any Python 3.14+ environment:

```bash
pip install -e .
energy-ledger --help
```

Record a question, meter a command, and report:

```bash
energy-ledger --ledger output/ledger/ledger.jsonl question \
  --text "What was the total energy?" \
  --hypotheses "<10 kJ,10-100 kJ,100 kJ-1 MJ,>1 MJ"
energy-ledger --ledger output/ledger/ledger.jsonl run \
  --name build -- python -c "print('ok')"
energy-ledger --ledger output/ledger/ledger.jsonl verify
energy-ledger --ledger output/ledger/ledger.jsonl report --usage-json data/creation_usage.json
```

Reports merge overlapping transcript and usage-export records by provider
message ID. They keep the earliest timestamp and the largest reported
count for each token category. Records with an empty ID remain separate.

## Data dictionary

| file | fields |
|---|---|
| `data/creation_usage.json` | `message_id`, `model`, `timestamp`, `usage.{input,cache_write,cache_read,output,thinking}`, `session_id`, `sidechain`, `advisor_model`, `effort` |
| `data/creation_steps.json` | `t0`; `steps[].{name,start,end,kind}` |
| `data/creation_local.json` | step name → `{joules, method, wall_seconds, cpu_seconds, commands}` |
| `output/data/creation_ledger.jsonl` | events `{seq, ts, kind, data, prev, hash}`; kinds are `question`, `step`, `belief`, `resolution` |
| `output/data/creation_report.json` | per-step tokens, joules, bits, totals, joules per bit |
| `output/data/manuscript_variables.json` | every `{{TOKEN}}` value injected into the manuscript |

No prompt text is committed. `creation_usage.json` is prompt-free by construction; raw transcripts stay outside the repository.

## Exact vs. assumed

| Quantity | Status |
|---|---|
| Token counts per model, timestamps | **Exact** (provider `usage`, de-duplicated by message id) |
| Hosted-model joules/token, PUE | **Assumed** bands (providers publish none); always reported as low/central/high |
| Local-model joules/token | **Measured** when `calibrate_local_llm.py` is run with a meter; **not yet run** |
| Advisor-model tokens | Not in transcript usage; **not counted** (lower bound) |
| Bits | Entropy reduction (gameable) and, once resolved, proper log score |

Never quote a joule figure without its band and this caveat.

## Reproduce

From the repository root:

```bash
uv run pytest projects/active/energy_ledger/tests --cov=projects/active/energy_ledger/src
uv run python scripts/pipeline/stage_02_analysis.py --project active/energy_ledger
uv run python scripts/pipeline/stage_03_render.py --project active/energy_ledger
uv run python scripts/pipeline/stage_04_validate.py --project active/energy_ledger
```

Stage 02 regenerates the ledger, reports, figures and manuscript variables from the frozen data. Stage 03 renders the PDF and HTML. Stage 04 verifies the outputs and the rendered-provenance receipt. CI runs Stage 02 and fails if regenerating the deterministic text outputs (reports, ledger, variables, resolved manuscript, figure registry) changes them, so committed results cannot silently go stale; PNG figures are excluded because matplotlib rasterizes differently across platforms.

## Local calibration

```bash
uv run python scripts/calibrate_local_llm.py \
  --model gemma3:4b \
  --power-cmd "your-smart-plug-command-that-prints-watts"
```

The protocol uses exact Ollama token counts, idle-baseline subtraction, a full factorial over prompt/output lengths, and an OLS fit with bootstrap intervals. It writes `data/local_calibration/<model>.json`.

## Citation

Development builds use 2026.12.29. The [archived citation](CITATION.cff) describes v0.1.0 with DOI [10.5281/zenodo.25024886](https://doi.org/10.5281/zenodo.25024886). View the [Zenodo record](https://zenodo.org/records/25024886).

## License

Apache-2.0; see [`LICENSE`](LICENSE).
