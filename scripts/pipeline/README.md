# scripts/pipeline/

Numbered pipeline stage orchestrators (stages 00–12).

## Quick reference

| Stage | Script | One-liner |
|-------|--------|-----------|
| 00 | `stage_00_setup.py` | Environment + deps |
| 01 | `stage_01_test.py` | Run tests |
| 02 | `stage_02_analysis.py` | Project analysis |
| 03 | `stage_03_render.py` | Render every enabled manuscript format |
| 04 | `stage_04_validate.py` | Validate enabled formats and release evidence |
| 05 | `stage_05_copy.py` | Create a complete local mirror, filter disabled formats, and validate/byte-match its stable publication inventory/statistics |
| 06 | `stage_06_llm_review.py` | LLM review |
| 07 | `stage_07_executive_report.py` | Executive report |
| 08 | `stage_08_connector_search.py` | Connector search (opt-in) |
| 09 | `stage_09_provenance_record.py` | Provenance record (opt-in) |
| 10 | `stage_10_research_workflow.py` | Research workflow (opt-in) |
| 11 | `stage_11_ebook.py` | Ebook generation (opt-in) |
| 12 | `stage_12_metadata.py` | Metadata package (opt-in) |
| 13 | `stage_13_docxplus.py` | docxplus export: a `.docx` carrying the project (opt-in) |

## Usage

```bash
# Run a single stage
uv run python scripts/pipeline/stage_00_setup.py --project my_project

# Opt-in stages — print help
uv run python scripts/pipeline/stage_08_connector_search.py --help
uv run python scripts/pipeline/stage_09_provenance_record.py --help
uv run python scripts/pipeline/stage_10_research_workflow.py --help
```

## Stage 09 provenance

Run from the repository root and quote the patterns so the stage expands
them relative to the selected project.

```bash
uv run python scripts/pipeline/stage_09_provenance_record.py \
  --project active/energy_ledger --stage render \
  --inputs 'manuscript/**/*.md' --outputs 'output/*.pdf'
```

Each input points to the run with `depends_on`. The run points to each
output with `produced_by`. Omit either option to record only the other
role, or both to record the run alone. Unmatched patterns contribute no
artifacts. The default store is `.provenance/graph.json` inside the project.

Both patterns must be relative POSIX paths. A recursive `**` search skips
linked directories. Explicitly selected links, paths outside the project
and edges that would create a cycle are rejected before writing. The graph
and its hard links are excluded from both roles. Use different paths for
inputs and outputs and a distinct `--label` for a new run of the same stage.

## Notes

- Each script is a **thin orchestrator** — all logic lives in `infrastructure/`.
- Bootstrap uses `parents[2]` to reach the repo root from `scripts/pipeline/`.
- Opt-in stages (08, 09, 10) exit 2 (graceful skip) when infrastructure is absent.
- The full pipeline is orchestrated by [`scripts/runner/execute_pipeline.py`](../runner/execute_pipeline.py).
- Stage ordering is canonical in [`infrastructure/core/pipeline/pipeline.yaml`](../../infrastructure/core/pipeline/pipeline.yaml).
