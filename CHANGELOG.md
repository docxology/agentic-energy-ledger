# Changelog

## [Unreleased]

### Fixed

- Treat Kmyth as an optional system installation instead of declaring a
  missing git submodule. Remove the empty `.gitmodules` declaration and update
  the steganography guide, adapter messages, and configuration comments.
- Include the Energy Ledger project tests in default pytest discovery from
  the repository root. The explicit CI coverage command is unchanged.
- Reject `--project` in the repository-wide filepath audit. Previously, a
  project selector silently produced a report for the entire repository.
- Resolve the shell helper's project root from its own location. Keep the
  caller's `SCRIPT_DIR` and valid absolute root aliases, and replace stale roots.

## [2026.12.29] (planned)

### Changed

- Use calendar versions for development builds and manuscripts. Preserve
  the citation, DOI and original cover of v0.1.0.
- Render the technical companion in PDF and HTML.

### Fixed

- Record Stage 09 input dependencies as well as outputs. Validate both
  patterns before writing and exclude the provenance graph from its own lineage.
- Match belief changes to repeated step windows and use the preceding belief
  when an update omits its starting distribution.
- Match configured model tiers case-insensitively and reject duplicate names
  after lowercasing.
- Align CodeMeta and release documentation with v0.1.0, repair standalone
  documentation links and describe the nine creation figures.

## 0.1.0 — 2026-12-09

Initial public release (DOI [10.5281/zenodo.25024886](https://doi.org/10.5281/zenodo.25024886), [Zenodo record](https://zenodo.org/records/25024886)).

- Per-step ledger of provider-reported tokens by model, energy in joules with low/central/high bands, wall-clock
  time, and bits of uncertainty reduced about a stated question.
- Append-only, SHA-256 hash-chained JSONL ledger with verification.
- Banded energy model, correlated Monte-Carlo propagation, decade posterior, and value-of-information ranking.
- Portfolio scoring with measured and assumption-conditional questions, plus a proper log score when a question
  resolves.
- Local-LLM calibration protocol against the Ollama API with idle-baseline subtraction and bootstrap intervals.
- First measurement: the ledger accounts for its own creation (213 requests, 49.6M tokens, 1.17 MJ central,
  1.14 bits, 1.04 MJ/bit).
- Rendered manuscript (PDF/HTML) and machine-readable metadata (`CITATION.cff`, `.zenodo.json`, `codemeta.json`).
