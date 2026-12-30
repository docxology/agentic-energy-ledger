# An Agentic Energy and Information Ledger

See the [documentation index](docs/README.md) for the interface reference and technical companion.

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25024886.svg)](https://doi.org/10.5281/zenodo.25024886)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)

Per-step accounting of **agentic tokens by model**, **energy in joules with low/central/high uncertainty bands**, **wall-clock time**, and **bits of uncertainty reduced** about a stated question. The first measurement is the ledger's own creation: the session that built this repository.

Development version **2026.12.29** covers the package and both manuscript drafts.
The [version guide](docs/guides/versioning-and-releases.md) explains which files describe each edition.

Archived release **v0.1.0** has DOI [10.5281/zenodo.25024886](https://doi.org/10.5281/zenodo.25024886), archived at the [Zenodo record](https://zenodo.org/records/25024886). The [archived manuscript](artifacts/energy_ledger_combined.pdf) accompanies the release. See [the release record](RELEASE.md).

## Headline result

The creation data is frozen (`projects/active/energy_ledger/data/creation_*.json`). These are the values produced by the committed analysis (seed 20261209).

| quantity | value |
|---|---:|
| model requests / attributed steps | 213 / 16 |
| model | `claude-sonnet-5-5` |
| tokens (input / cache write / cache read / output) | 436 / 485,125 / 48,920,486 / 220,517 |
| total tokens | 49,626,564 |
| central energy (assumed bands) | 1,174,554 J = 1.17 MJ = 0.326 kWh |
| low–high energy band | 131,924 – 11,374,169 J |
| local compute added | 700 J (CPU-time estimate, an assumption) |
| wall-clock / agent-active | 136.2 min / 43.7 min (32%) |
| mean model-implied power | 448 W |
| bits gained about total energy | 1.14 bits (entropy 2.00 → 0.86) |
| energy per bit | 1,035,057 J/bit ≈ 1.04 MJ/bit |
| observed / Landauer floor at 300 K | 3.61e26 |
| nominal bits across four questions | 7.1 (4.0 measured, 3.1 conditional) |
| manuscript cost (this release) | 370 kJ and 42.9 min per 1,000 words |

**Read the caveat before quoting a joule.** Providers publish no per-token energy, so every hosted-model figure rests on declared low/central/high bands, not vendor measurements. The local-LLM calibration protocol is implemented and tested against a loopback server but has not been run on physical hardware. The bits are entropy reduction about a stated question, not a general measure of research value. See the manuscript's limitations section.

## What is exact and what is assumed

| quantity | status |
|---|---|
| Token counts per model, timestamps | **Exact** provider `usage`, de-duplicated by message id |
| Hosted-model joules/token, PUE | **Assumed** bands; providers publish none |
| Local-model joules/token | **Measured** when `calibrate_local_llm.py` is run with a meter; **not yet run** |
| Advisor-model tokens | Not in transcript usage; **not counted** (lower bound) |
| Bits | Entropy reduction (gameable) and, when resolved, a proper log score |
| Clock time | Inferred from request gaps; sensitive to the declared idle threshold |

## Quick start

```bash
git clone https://github.com/docxology/agentic-energy-ledger
cd agentic-energy-ledger
uv sync --locked
uv run pytest projects/active/energy_ledger/tests \
  --cov=projects/active/energy_ledger/src --cov-fail-under=90
for s in 02_analysis 03_render 04_validate; do
  uv run python scripts/pipeline/stage_$s.py --project active/energy_ledger || exit 1
done
```

Rendering needs `pandoc`, `xelatex`, and the DejaVu fonts. On macOS the vendored setup script installs and verifies them:

```bash
bash scripts/shell/setup-system-deps.sh
```

The PDF is written to `projects/active/energy_ledger/output/pdf/energy_ledger_combined.pdf`.

## Repository layout

| path | what it is |
|---|---|
| [`projects/active/energy_ledger/`](projects/active/energy_ledger/) | The method: library, CLI, tests, frozen data, manuscript |
| [`infrastructure/`](infrastructure/) and [`scripts/`](scripts/) | Unmodified rendering and validation code from [`docxology/template`](https://github.com/docxology/template) @ `64ad612c`, with documentation links adjusted for this repository |
| [`artifacts/`](artifacts/) | Release copy of the rendered PDF |
| [`CITATION.cff`](CITATION.cff), [`.zenodo.json`](.zenodo.json), [`codemeta.json`](codemeta.json) | Development metadata with a reference to the archived edition |
| [`RELEASE.md`](RELEASE.md), [`CHANGELOG.md`](CHANGELOG.md) | Release record and history |

The method is standalone: the library has no dependency on the template, and `pip install -e projects/active/energy_ledger` installs it with NumPy, Matplotlib and PyYAML. See [`STANDALONE.md`](projects/active/energy_ledger/STANDALONE.md).

## Use the library and CLI

```bash
cd projects/active/energy_ledger
uv sync --extra dev
uv run python -m energy_ledger --help
uv run energy-ledger --help
```

Record a question, meter a command as a step, and report:

```bash
uv run energy-ledger --ledger output/ledger/ledger.jsonl question \
  --text "What was the total energy?" \
  --hypotheses "<10 kJ,10-100 kJ,100 kJ-1 MJ,>1 MJ"
uv run energy-ledger --ledger output/ledger/ledger.jsonl run \
  --name build -- python -c "print('ok')"
uv run energy-ledger --ledger output/ledger/ledger.jsonl verify
uv run energy-ledger --ledger output/ledger/ledger.jsonl report --usage-json data/creation_usage.json
```

The core types are `Ledger` (append-only, SHA-256 hash-chained JSONL), `EnergyModel` (banded joules per token), `Belief` (entropy and log-score gains), and `build_report` (per-step join).

## Data and provenance

| file | contents |
|---|---|
| `data/creation_usage.json` | Prompt-free, de-duplicated request records: message id, model, timestamp, token counts, session/effort flags |
| `data/creation_steps.json` | Named half-open time windows and kinds (planning, software, ops, manuscript) |
| `data/creation_local.json` | Per-step local joules and the meter rung used |
| `output/data/creation_ledger.jsonl` | Hash-chained question, step and belief events; `verify` refuses edits, reordering or insertions |
| `data/claim_ledger.yaml` | Numbers used by the manuscript and the source that owns each one |

The creation data is **frozen**. It came from the original Claude Code session transcripts, which are not committed because they contain prompts. Do not run `scripts/refresh_creation_data.py` without `--transcripts` pointing at that session. New projects should export their own prompt-free usage with `python -m energy_ledger export-usage`.

## Local-LLM calibration

The calibration path measures a local Ollama model with an external wall meter or GPU board power, subtracts an idle baseline, fits prefill and decode joules per token by OLS with bootstrap intervals, and refuses rank-deficient designs:

```bash
uv run python projects/active/energy_ledger/scripts/calibrate_local_llm.py \
  --model gemma3:4b \
  --power-cmd "your-smart-plug-command-that-prints-watts"
```

It writes `data/local_calibration/<model>.json`. This was not run on physical hardware for v0.1.0; the tests verify the estimator against a real loopback server with a synthetic power source.

## Citation

For the archived v0.1.0 edition, use the [release citation](projects/active/energy_ledger/CITATION.cff) or this BibTeX entry.

```bibtex
@software{friedman2026ledger,
  author  = {Friedman, Daniel},
  title   = {An Agentic Energy and Information Ledger},
  year    = {2026},
  version = {0.1.0},
  doi     = {10.5281/zenodo.25024886},
  url     = {https://github.com/docxology/agentic-energy-ledger}
}
```

## License

Apache-2.0. The vendored template files retain their own headers and notices.
