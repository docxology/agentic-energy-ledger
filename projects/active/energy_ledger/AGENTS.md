# `energy_ledger` — agent notes

Standalone project of the public `docxology/agentic-energy-ledger` repository (v0.1.0, DOI `10.5281/zenodo.25024886`). Layer 1 (`infrastructure/`, `scripts/`) uses the **unmodified** template runtime for rendering and validation. See `STANDALONE.md` for the standalone documentation links. Methods here are intentionally **not** in the template.

* Business logic in `src/energy_ledger/`; `scripts/` are thin orchestrators.
* No mocks. Tests use synthetic transcripts in `tmp_path` and a real loopback server (`tests/loopback.py`) started by the fixture in `tests/conftest.py`.
* Never present energy without its band; never present bits from `entropy_reduction` as knowledge when a resolution exists.
* Do not commit raw transcripts (they contain prompts). Commit `export-usage` JSON only.
* Do not hand-edit a ledger; append a corrective event.
* Manuscript numbers come from `output/data/manuscript_variables.json` (`{{TOKEN}}`); do not type results by hand.
