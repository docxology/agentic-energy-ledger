# Changelog

## [Unreleased]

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
