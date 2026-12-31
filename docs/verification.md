# Verification — agentic-energy-ledger

The vendored Template runtime renders the research manuscript. Both packages
and manuscripts track the development version. The project citation and
archive metadata retain the published edition. See the
[version guide](guides/versioning-and-releases.md).

Run these checks from the repository root in a clean development checkout.
After `uv sync --locked`, use `uv run pytest` for both the repository checks
and the Energy Ledger tests. The project tests use a local loopback server.
Use `uv run pytest --collect-only -q` to inspect the selection without
running the tests.

The explicit project command below matches CI and enforces its coverage
floor. A plain pytest run covers both suites without enforcing that floor.

```bash
uv sync --locked
uv run pytest projects/active/energy_ledger/tests \
  --cov=projects/active/energy_ledger/src --cov-fail-under=90
uv run python -m pytest tests/test_repository_standard.py -q
uv run python scripts/pipeline/stage_02_analysis.py --project active/energy_ledger
```

| Surface | Verified by |
| --- | --- |
| Default test discovery | `uv run pytest` includes `tests/` and `projects/active/energy_ledger/tests/`. |
| Project tests and coverage floor | `uv run pytest projects/active/energy_ledger/tests --cov=projects/active/energy_ledger/src --cov-fail-under=90` |
| Shell helper roots | `uv run python -m pytest tests/test_bash_utils.py -q` sources the helper in Bash with a conflicting `CDPATH`. It checks that `SCRIPT_DIR` stays intact and child processes receive the checkout root in `PROJECT_ROOT`. |
| Filepath audit | `uv run python -m pytest tests/test_audit_filepaths.py -q` checks the repository-wide scan, JSON report and rejection of unsupported project filters before writing output. |
| Root standard contract and version mapping | `uv run python -m pytest tests/test_repository_standard.py -q` |
| Analysis regeneration | `uv run python scripts/pipeline/stage_02_analysis.py --project active/energy_ledger`; deterministic text artifacts are compared by CI |
| Manuscript sources | eight files listed in `docs/manuscript/config.yaml` exist, are non-empty, and contain no placeholders |
| Versioning | The root tests check both lockfiles, manuscript and development metadata, plus the citation, release notes and archived DOI for v0.1.0. |

Run `uv run python -m pytest tests/test_stage09_inputs.py -q` to verify
[Stage 09](../scripts/pipeline/README.md#stage-09-provenance). The tests use
real temporary stores and check edge direction, repeated runs, recursive
matches, link handling, custom graph paths and unchanged stores on invalid input.

Follow the [companion instructions](manuscript/README.md) to validate both PDF and HTML.
Rendered outputs stay under ignored paths or the tracked release artifacts and
must not be hand-edited.
