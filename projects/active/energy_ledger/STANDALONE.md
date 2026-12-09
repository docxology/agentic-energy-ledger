# Standalone status

This project lives in the private repository `docxology/agentic-energy-ledger` as `projects/active/energy_ledger/`.
The rest of the repository is a **vendored, unmodified snapshot of `docxology/template` @ `64ad612c`** (`infrastructure/`,
`scripts/`, config) used to render and validate the manuscript exactly as the template does. Nothing from this project
has been added to the template; see `export.toml` (`cross_root_dependencies = ["infrastructure"]`).

Moving the methods into the template later is a separate decision: it would mean a new `infrastructure/` package, tests,
docs, and regenerated rendered-provenance receipts for the template's own projects.
