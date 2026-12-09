# Reproducibility {#sec:reproducibility}

All numbers in the Results section are produced by `scripts/creation_analysis.py` from committed, prompt-free usage data (`data/creation_usage.json`, `data/creation_steps.json`, `data/creation_local.json`) and injected through `scripts/z_generate_manuscript_variables.py`; none is typed by hand. Monte-Carlo draws are seeded (seed 20261209, {{MC_SAMPLES}} samples). The ledger file `output/data/creation_ledger.jsonl` is hash-chained and verified before every report.

```bash
uv run pytest projects/active/energy_ledger/tests --cov=projects/active/energy_ledger/src
uv run python projects/active/energy_ledger/scripts/creation_analysis.py
uv run python scripts/pipeline/stage_03_render.py --project active/energy_ledger
```

To refresh the creation data from a Claude Code session, run `python -m energy_ledger export-usage --transcripts <session dir> --out data/creation_usage.json` and update the step windows; `scripts/refresh_creation_data.py --transcripts <dir> --new-step NAME --kind KIND` does both and keeps clock times current. Raw transcripts contain prompts and must not be committed.

## Availability {#sec:availability}

Version 0.1.0 is archived at [doi:10.5281/zenodo.25024886](https://doi.org/10.5281/zenodo.25024886). The source repository is <https://github.com/docxology/agentic-energy-ledger>; the method, tests, frozen data and manuscript sources are under `projects/active/energy_ledger/`. The library installs without the vendored rendering template.
