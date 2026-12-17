# AGENTS.md — Agentic Energy and Information Ledger

This public repository contains the standalone Energy Ledger project and a
vendored Research Project Template runtime. Start with the
[repository README](README.md) and the [documentation index](docs/README.md).
Use the nearest applicable `AGENTS.md` for the files you edit.

## Where to work

- [Project instructions](projects/active/energy_ledger/AGENTS.md) govern the
  ledger library, CLI, tests, data, and research manuscript.
- [Source instructions](projects/active/energy_ledger/src/AGENTS.md) explain the
  package boundaries. Put ledger logic in the project source and keep scripts
  as thin orchestrators.
- [Standalone status](projects/active/energy_ledger/STANDALONE.md) records the
  dependency boundary. The vendored `infrastructure/` and root `scripts/`
  provide rendering and validation. Keep ledger-specific methods in the project.
- [Documentation rules](docs/AGENTS.md) cover the public guides and
  [technical companion](docs/manuscript/README.md). The original research
  manuscript belongs to the [ledger project](projects/active/energy_ledger/manuscript/01_introduction.md).

The former vendored root manual is available in full at the
[exact Template revision](https://github.com/docxology/template/blob/64ad612cc4856bfbcf773d054fc116f1897b4b94/AGENTS.md),
alongside the [Template run guide](https://github.com/docxology/template/blob/64ad612cc4856bfbcf773d054fc116f1897b4b94/docs/RUN_GUIDE.md).
Those references describe the upstream monorepo and its release tooling. Use
this checkout's CI workflow and release record for Ledger-specific requirements.

## Evidence and data

- Keep raw transcripts, private prompts, credentials, and unapproved local
  workspace paths out of the public repository. Use the project's usage-only
  export for reproducible public analysis.
- Append corrective events to the ledger. Preserve source records and derive
  manuscript numbers from generated variables.
- State the energy bounds alongside hosted-model estimates. Distinguish
  assumed coefficients, loopback-tested calibration, and measured hardware
  results. Tie information gain to the stated question and its available
  resolution evidence.
- Keep tests grounded in real behavior. Use the project's synthetic transcripts
  and loopback fixtures for local verification.

## Local qualification

Prepare dependencies with `uv sync --locked`. The
[Ledger CI workflow](.github/workflows/ci.yml) defines lint, types, project
tests, and reproducible analysis. Run the project test suite from the root.

```sh
uv run pytest projects/active/energy_ledger/tests \
  --cov=projects/active/energy_ledger/src --cov-fail-under=90
```

Use the [repository quick start](README.md#quick-start) for the original
analysis, render, and validation sequence. Use the companion's own render
instructions for that separate document. Keep future release qualification
distinct from a local run. See the [release record](RELEASE.md) for the
existing archived release.
