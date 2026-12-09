# agentic-energy-ledger

Private research repository seeded from [`docxology/template`](https://github.com/docxology/template)
(snapshot of `64ad612c`). Goal: for every research project, record **exactly which agentic tokens (per model, per step)
were spent**, convert that to a **physical energy budget (joules, with uncertainty)**, and measure **how many bits of
uncertainty the work removed about one stated question**.

* Library + CLI: [`infrastructure/ledger/`](infrastructure/ledger/README.md)
* Metered pipeline orchestrator: [`scripts/ledger/metered_pipeline.py`](scripts/ledger/metered_pipeline.py)
* Worked example (this repo's own build, accounted by itself): [`research/self_accounting/`](research/self_accounting/REPORT.md)
* Tests: `uv run pytest tests/infra_tests/ledger -q`

Everything else in the repo is the upstream template and works unchanged (`AGENTS.md`, `README.md`).
