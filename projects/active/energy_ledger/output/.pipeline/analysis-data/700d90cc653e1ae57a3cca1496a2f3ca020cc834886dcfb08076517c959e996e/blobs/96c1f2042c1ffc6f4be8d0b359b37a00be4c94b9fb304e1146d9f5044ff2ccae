# Manuscript syntax (energy_ledger)

* Results are `{{TOKEN}}` placeholders resolved from `output/data/manuscript_variables.json`; never type result numbers.
* Citations: Pandoc `[@key]` from `references.bib`.
* Headings carry `{#sec:name}` ids. Cross-references to sections/figures/equations use **plain words**, not `[@sec:..]`,
  because those only resolve when `pandoc-crossref` is on `PATH` (a template dependency that may be absent); equations are unlabeled.
* Figures: Pandoc image syntax pointing into `output/figures/` with a `{#fig:<name> width=NN%}` attribute; each must also be registered by
  `scripts/creation_analysis.py` via the template `FigureManager`.
* Any number in prose that is not a token must be backed by a claim in `data/claim_ledger.yaml`.
