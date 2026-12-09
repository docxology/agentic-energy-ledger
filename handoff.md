# Handoff: final cleanup, re-render, Zenodo deposit, go public

Audience: an agent (or person) with a shell, `gh` authenticated as an admin of `docxology/agentic-energy-ledger`, and a Zenodo token. Read this whole file before acting. Two steps are irreversible and are marked **GATE**: stop and get an explicit human "yes" in that session before each.

## 1. State at handoff

- Repo `docxology/agentic-energy-ledger`, currently private. Stand-alone: vendored unmodified template `infrastructure/` and `scripts/` plus one project, `projects/active/energy_ledger/`.
- Author: Daniel Friedman, ORCID 0000-0001-6232-9096, Active Inference Institute. Version 0.1.0, Apache-2.0.
- Project does: per-step tokens by model, energy (low/central/high joules), clock time, bits of uncertainty reduced, local-LLM calibration protocol; first measurement is its own creation.
- Gates last known green: ruff, mypy, 43 tests at 97% coverage (floor 90%), template stages 02, 03, 04, CI `project` job.
- `projects/active/energy_ledger/output/.pipeline/` and LaTeX intermediates are untracked and git-ignored (local runtime state). They regenerate when you run the stages.
- The creation token data (`data/creation_usage.json`, `data/creation_steps.json`) is **frozen**. It came from the original Claude Code session transcripts, which you will not have. Do **not** run `scripts/refresh_creation_data.py` without `--transcripts` pointing at that session; leave the data as is.
- Not yet done: DOI (empty), Zenodo record, GitHub release, public visibility.
- Known caveat that must stay in the manuscript: hosted-model energy rests on assumed coefficients, and the local-LLM calibration has not been run on physical hardware.

## 2. Secrets and safety

- Zenodo token in env `ZENODO_TOKEN` (scopes `deposit:write`, `deposit:actions`); sandbox token in `ZENODO_SANDBOX_TOKEN`. Never write tokens to files, logs, commits or shell history echo. Use `curl -H "Authorization: Bearer $ZENODO_TOKEN"`, not `?access_token=` in URLs.
- Do not publish anything outside this repo and its Zenodo record.

## 3. Setup and baseline

```bash
git clone https://github.com/docxology/agentic-energy-ledger && cd agentic-energy-ledger
uv sync --locked
uv run ruff check projects/active/energy_ledger && uv run mypy projects/active/energy_ledger/src
(cd projects/active/energy_ledger && uv run pytest tests -q -p no:cacheprovider --cov=src)
for s in 02_analysis 03_render 04_validate; do uv run python scripts/pipeline/stage_$s.py --project active/energy_ledger || exit 1; done
```

System needs `pandoc`, `xelatex`, DejaVu fonts (`bash scripts/shell/setup-system-deps.sh`). `pandoc-crossref` is optional and absent in the build; the manuscript is written without it. All four stages must pass before continuing.

## 4. Pre-public audit (do before any visibility change)

1. Secrets: run `gitleaks detect` (or `trufflehog git file://.`) over full history. Any hit blocks going public.
2. Confirm no prompts or raw transcripts are committed: `git ls-files | grep -Ei "jsonl|transcript"` must show only `output/data/creation_ledger.jsonl`, the hash-chained ledger; `creation_usage.json` is prompt-free by design (check it has only model, timestamp, id, counts).
3. `git ls-files | grep -c "\.pipeline"` must print 0.
4. Grep for stale wording: `rg -i "private|legacy|TODO|FIXME" README.md STANDALONE.md AGENTS.md projects/active/energy_ledger --glob '!output/**'`. Fix leftovers about the repo being private.
5. Confirm `LICENSE` (Apache-2.0) at root and in the project, and that vendored template files keep their headers and notices.
6. `git count-objects -vH`: large history is expected from earlier tracked outputs. If it exceeds about 200 MB, tell the human before continuing.

## 5. Zenodo sandbox rehearsal (always first)

Run sections 6 and 7 once against `https://sandbox.zenodo.org/api` with `ZENODO_SANDBOX_TOKEN`, using a throwaway deposit, and discard it. Only repeat against `https://zenodo.org/api` once it works end to end.

## 6. Reserve the DOI, bake it into the render

```bash
API=https://zenodo.org/api   # sandbox: https://sandbox.zenodo.org/api
AUTH="Authorization: Bearer $ZENODO_TOKEN"
DEP=$(curl -sS -X POST "$API/deposit/depositions" -H "$AUTH" -H "Content-Type: application/json" -d '{}')
DEP_ID=$(echo "$DEP" | jq -r .id); BUCKET=$(echo "$DEP" | jq -r .links.bucket)
# metadata from .zenodo.json, asking Zenodo to reserve the DOI
jq '{metadata: (. + {prereserve_doi: true})}' .zenodo.json > /tmp/meta.json
curl -sS -X PUT "$API/deposit/depositions/$DEP_ID" -H "$AUTH" -H "Content-Type: application/json" -d @/tmp/meta.json \
  | jq -r .metadata.prereserve_doi.doi        # e.g. 10.5281/zenodo.NNNNNNN
```

Create a branch `release/0.1.0` and write the DOI (bare form `10.5281/zenodo.NNNNNNN`) into:

- `projects/active/energy_ledger/manuscript/config.yaml` → `publication.doi`
- `CITATION.cff` and `projects/active/energy_ledger/CITATION.cff` → `doi:`
- `.zenodo.json` (both copies) → `"doi"`
- `projects/active/energy_ledger/codemeta.json` → `"identifier"`
- `README.md` DOI badge (`https://doi.org/<doi>`)

Also change `publication.release_status` to `released` only after publication succeeds (section 8), not now.

Re-render so the PDF carries the DOI, and refresh the evidence the template binds to sources:

```bash
for s in 02_analysis 03_render 04_validate; do uv run python scripts/pipeline/stage_$s.py --project active/energy_ledger || exit 1; done
cp projects/active/energy_ledger/output/pdf/energy_ledger_combined.pdf artifacts/
```

Per `AGENTS.md`, the rendered-provenance receipt binds config and sources, so commit the regenerated `output/reports/*`, figures, `output/pdf/energy_ledger_combined.pdf` and `artifacts/` in the **same commit** as the metadata edit. Open a PR to `main`, wait for CI (`project`, GitGuardian) to pass, merge.

## 7. Tag and prepare the Zenodo files

```bash
git checkout main && git pull
git tag -a v0.1.0 -m "energy_ledger 0.1.0" && git push origin v0.1.0
git archive --format=zip --prefix=agentic-energy-ledger-0.1.0/ -o /tmp/agentic-energy-ledger-0.1.0.zip v0.1.0
curl -sS -X PUT "$BUCKET/energy_ledger_combined.pdf" -H "$AUTH" --upload-file artifacts/energy_ledger_combined.pdf
curl -sS -X PUT "$BUCKET/agentic-energy-ledger-0.1.0.zip" -H "$AUTH" --upload-file /tmp/agentic-energy-ledger-0.1.0.zip
curl -sS "$API/deposit/depositions/$DEP_ID" -H "$AUTH" | jq '{state, files: [.files[].filename], doi: .metadata.prereserve_doi.doi}'
```

Check the reserved DOI equals the one in the committed files, both files are listed, and the metadata shows creators with the ORCID and affiliation.

## 8. GATE A: make the repository public

Ask the human to confirm after section 4 passed and the tag is pushed. Then:

```bash
gh api -X PATCH repos/docxology/agentic-energy-ledger -f visibility=public
gh api repos/docxology/agentic-energy-ledger --jq .visibility    # expect "public"
```

Visibility can be reversed but public content may be cached or indexed. Create the GitHub release `v0.1.0` (notes: purpose, the caveat about assumed coefficients, DOI) and attach the PDF.

## 9. GATE B: publish the Zenodo record

Publishing mints the DOI permanently; a published record cannot be deleted, only superseded by a new version. Confirm with the human, then:

```bash
curl -sS -X POST "$API/deposit/depositions/$DEP_ID/actions/publish" -H "$AUTH" | jq '{state, doi: .metadata.doi, record: .links.record_html}'
```

Verify `state` is `done` and `doi` equals the reserved one. Then on a new commit/PR to `main`: set `release_status: released`, add the record link to `README.md`, `CITATION.cff` and `STATUS`-style notes, and re-run the three stages (same-commit rule from section 6) so the final PDF and receipts match. Because the DOI string is unchanged, the published PDF stays valid; if the PDF differs materially, publish a new version through Zenodo's `newversion` action instead of editing the record.

## 10. Final checks

- `https://doi.org/<doi>` resolves to the record; the record lists the PDF and source zip and shows ORCID and affiliation.
- GitHub shows the "Cite this repository" panel from `CITATION.cff`.
- CI on `main` is green; `git ls-files | grep -c "\.pipeline"` is 0.
- Report back: DOI, record URL, release URL, tag, and any step skipped with the reason.

## 11. If something fails

- Stage 04 fails after the DOI edit: run stages 02 and 03 first, then 04; the provenance receipt must be regenerated after any config or source change.
- Zenodo returns 400 on metadata: remove unknown keys; keep `upload_type`, `title`, `description`, `creators`, `license`, `keywords`, `access_right`, `version`, `publication_date`, `related_identifiers`.
- DOI already reserved but you must restart: reuse the same deposition (`DEP_ID`); do not create a second one.
