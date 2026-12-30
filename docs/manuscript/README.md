# A technical companion to the Agentic Energy and Information Ledger

The numbered sections form the standalone technical companion. The original research manuscript remains in the energy-ledger project and keeps its release citation.

## Render and validate

Start with a clean physical source checkout named `agentic-energy-ledger` and a separate,
prepared checkout of [Template at ce983dbf5f0b](https://github.com/docxology/template/tree/ce983dbf5f0bb7cca7cd0f012ccb6be9e36a2775).
Prepare its locked Python environment and PDF tools using the
[Template setup guide](https://github.com/docxology/template/blob/ce983dbf5f0bb7cca7cd0f012ccb6be9e36a2775/docs/guides/startup-and-setup.md).

Set `SOURCE` to the absolute path of that source checkout, then run from the
prepared Template checkout. Use a fresh registration path.

```sh
mkdir -p projects/working
ln -s "$SOURCE" "projects/working/agentic-energy-ledger"
uv run --no-sync python scripts/pipeline/stage_03_render.py --project "working/agentic-energy-ledger"
uv run --no-sync python scripts/pipeline/stage_04_validate.py --project "working/agentic-energy-ledger"
```

Open the combined PDF in `output/pdf/` and the HTML edition at `output/web/index.html` under the source checkout. Read
`output/reports/validation_report.md` and `output/reports/rendered_provenance.json`
alongside it.
