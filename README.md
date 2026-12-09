# agentic-energy-ledger (private)

For a research project: **which agentic tokens (per model, per step)**, **how many joules (with uncertainty)**, and **how many bits of uncertainty reduced** about a stated question. Includes a protocol to **measure local-LLM energy** (Ollama) so joules-per-token can rest on measurement. Its first measurement and estimation is its own creation.

Standalone: the method lives only in [`projects/active/energy_ledger/`](projects/active/energy_ledger/README.md). The rest of the repo is an **unmodified vendored snapshot of [`docxology/template`](https://github.com/docxology/template) @ `64ad612c`** (`infrastructure/`, `scripts/`), used to render and validate the manuscript the way the template does. Nothing here was added to the template.

```bash
uv sync --locked
uv run pytest projects/active/energy_ledger/tests --cov=projects/active/energy_ledger/src
uv run python scripts/pipeline/stage_02_analysis.py --project active/energy_ledger
uv run python scripts/pipeline/stage_03_render.py --project active/energy_ledger   # pandoc, xelatex, pandoc-crossref
uv run python scripts/pipeline/stage_04_validate.py --project active/energy_ledger
```
