# Standalone status

This project is the standalone research project `projects/active/energy_ledger/` in the public repository
`docxology/agentic-energy-ledger`. The method — library, CLI, tests, data and manuscript — lives only here.

The rest of the repository is a **vendored, unmodified snapshot of `docxology/template` @ `64ad612c`**
(`infrastructure/`, `scripts/`, config) used to render and validate the manuscript exactly as the template does.
Nothing from this project has been added to the template; see `export.toml`
(`cross_root_dependencies = ["infrastructure"]`).

The library itself has no template dependency. It installs with NumPy, Matplotlib and PyYAML:

```bash
cd projects/active/energy_ledger
pip install -e .
energy-ledger --help
```

Rendering and validation need the repository root, `pandoc`, `xelatex`, and the DejaVu fonts; run the stages from
the repository root as documented in the top-level `README.md`. Moving the methods into the template later is a
separate decision: it would mean a new `infrastructure/` package, tests, docs, and regenerated rendered-provenance
receipts for the template's own projects.
