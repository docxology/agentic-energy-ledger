# Verification — agentic-energy-ledger

The repository embeds a vendored snapshot of `docxology/template` at the root
for rendering and validation while the released project is the nested
`energy_ledger` package version `0.1.0` (see `compliance_profile.yaml` and
`projects/active/energy_ledger/pyproject.toml`). Run these checks from a clean
checkout:

```bash
uv sync --locked
uv run pytest projects/active/energy_ledger/tests \
  --cov=projects/active/energy_ledger/src --cov-fail-under=90
python -m pytest tests/test_repository_standard.py -q
uv run python scripts/pipeline/stage_02_analysis.py --project active/energy_ledger
```

| Surface | Verified by |
| --- | --- |
| Project tests and coverage floor | `uv run pytest projects/active/energy_ledger/tests --cov=projects/active/energy_ledger/src --cov-fail-under=90` |
| Root standard contract and version mapping | `python -m pytest tests/test_repository_standard.py -q` |
| Analysis regeneration | `uv run python scripts/pipeline/stage_02_analysis.py --project active/energy_ledger`; deterministic text artifacts are compared by CI |
| Manuscript sources | eight files listed in `docs/manuscript/config.yaml` exist, are non-empty, and contain no placeholders |
| Versioning | `0.1.0` agrees across root `pyproject.toml`, nested `projects/active/energy_ledger/pyproject.toml`, `CITATION.cff`, `CHANGELOG.md`, and `docs/manuscript/config.yaml`; the vestigial template infrastructure tests under `infrastructure/` are helpers, not an omitted application suite |

Rendered outputs stay under ignored paths or the tracked release artifacts and
must not be hand-edited.
