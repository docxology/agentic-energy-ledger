# Release 0.1.0

| field | value |
|---|---|
| version | 0.1.0 |
| release date | 2026-12-09 |
| DOI | [10.5281/zenodo.25024886](https://doi.org/10.5281/zenodo.25024886) |
| Zenodo record | https://zenodo.org/records/25024886 (published) |
| GitHub release | https://github.com/docxology/agentic-energy-ledger/releases/tag/v0.1.0 |
| tag | `v0.1.0` |
| license | Apache-2.0 |

## What is in the release

- The `energy_ledger` library and CLI: per-step token, energy, clock-time and information accounting with a
  hash-chained ledger, banded energy model, Monte-Carlo uncertainty propagation, value-of-information ranking, and a
  local-LLM calibration protocol.
- The first measurement: the ledger accounts for the agentic work that created this repository. The creation data
  is frozen and prompt-free; the manuscript's numbers are generated from it by the committed analysis.
- The rendered manuscript (`energy_ledger_combined.pdf`) and a source archive of the tagged repository.

## Headline numbers

| quantity | value |
|---|---:|
| model requests / attributed steps | 213 / 16 |
| total tokens | 49,626,564 |
| central energy (assumed bands) | 1.17 MJ (band 0.13–11.37 MJ) |
| wall-clock / agent-active | 136.2 min / 43.7 min (32%) |
| bits gained about total energy | 1.14 bits |
| energy per bit | 1.04 MJ/bit |
| observed / Landauer floor at 300 K | 3.61e26 |
| nominal bits across four questions | 7.1 (4.0 measured, 3.1 conditional) |

## Caveats

Hosted-model energy rests on assumed low/central/high bands, not vendor measurements. The local-LLM calibration
protocol is implemented and tested against a loopback server but was not run on physical hardware for this release.
The bits are entropy reduction about a stated question and are conditional on the declared assumptions; they are
not a general measure of research value. See the manuscript's limitations section.

## Citation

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

## Creating a new version

1. Update `version` in `projects/active/energy_ledger/manuscript/config.yaml`, the two `CITATION.cff` files,
   `.zenodo.json`, `codemeta.json` and the project `pyproject.toml`.
2. Re-run stages 02–04 so the PDF, figures, reports and rendered-provenance receipt match the metadata.
3. Commit, tag `vX.Y.Z`, and push the tag.
4. On Zenodo, use the record's **New version** action; reserve the new DOI, update the DOI fields, re-render, and
   upload the new PDF and source archive before publishing.
