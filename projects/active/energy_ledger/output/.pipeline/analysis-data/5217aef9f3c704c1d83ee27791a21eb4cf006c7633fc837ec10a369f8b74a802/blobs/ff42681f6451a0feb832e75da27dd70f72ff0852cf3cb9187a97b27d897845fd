```{=html}
<!--template-web-source-455241ffe34fdd516f86b8b88a31cee474fe93c9a41b5262c2fc6c779f7745da-0-start-->
```

# Abstract {#sec:abstract}

Agentic research consumes tokens, tokens consume electricity, and the point of research is to remove uncertainty about a question. We describe a ledger that joins these three quantities per step: provider-reported tokens by model (input, cache-write, cache-read, output), energy in joules with explicit low/central/high uncertainty bands, and bits of uncertainty reduced about a stated question, scored both by entropy reduction and, when ground truth exists, by a proper log score [@good1952rational; @gneiting2007strictly]. The ledger reports joules per bit and its ratio to the Landauer limit $k_B T \ln 2$ [@landauer1961irreversibility].

The first measurement is the ledger's own creation. 116 model requests on `claude-sonnet-5-5` used 231 uncached input, 255,585 cache-write, 25,665,585 cache-read and 126,140 output tokens. Under assumed per-token energy bands this is 641,421 J (178 Wh) central, with a band of 72,672 to 6,125,662 J. Asked "what was the total energy of creating this repository?" over four decade-wide bins (prior 2.00 bits), the propagated belief has entropy 1.01 bits, a gain of 0.99 bits, or about 649,624 J per bit.

Because providers publish no per-token energy, the ledger also measures local open-weights inference through the Ollama API with idle-baseline subtraction and a regression for prefill and decode joules per token. That calibration protocol is implemented and tested against a real loopback server but **has not yet been run on physical hardware**; every energy figure here is therefore conditional on assumed coefficients.

**Keywords:** energy accounting; large language models; agentic workflows; information gain; Landauer limit

```{=html}
<!--template-web-source-455241ffe34fdd516f86b8b88a31cee474fe93c9a41b5262c2fc6c779f7745da-0-end-->
```



---



```{=html}
<!--template-web-source-455241ffe34fdd516f86b8b88a31cee474fe93c9a41b5262c2fc6c779f7745da-1-start-->
```

# Introduction {#sec:introduction}

Two bodies of work rarely meet. Energy studies of machine learning estimate the cost of training and serving models [@strubell2019energy; @patterson2021carbon; @luccioni2023estimating]. Research methodology asks how much a piece of work taught us. An agentic research project spends both: tokens and watts on one side, answers on the other. We ask a single accounting question of any such project: *how many joules did it take to remove how many bits of uncertainty about what?*

## Contributions {#sec:contributions}

1. **A per-step ledger** of exact provider-reported tokens by model, attributed to named time windows, stored as an append-only hash-chained file.
2. **An energy model with honest uncertainty**: joules per token as low/central/high bands with correlated Monte-Carlo propagation, plus a datacenter overhead (PUE) band. All defaults are labelled assumptions.
3. **An information measure** tied to a stated question: entropy reduction as a running estimate and a proper log score on resolution.
4. **A local-LLM calibration path** that turns a local model's wall-measured energy into measured prefill and decode joules per token with bootstrap intervals.
5. **A first measurement**: the ledger accounts for its own creation (the Results section).

## What this paper does not claim {#sec:noclaims}

It does not claim to know the energy per token of any hosted model. It does not claim that the bits gained about the creation-energy question mean the underlying energy is now known; they measure how far the *declared assumptions* concentrate belief. It does not claim the local calibration has been executed on hardware (the local-LLM calibration section).

The software lives in this repository's `src/energy_ledger/`. It is built and rendered with the conventions of the research-project template [@friedman2026template]; no part of the method was added to that template.

```{=html}
<!--template-web-source-455241ffe34fdd516f86b8b88a31cee474fe93c9a41b5262c2fc6c779f7745da-1-end-->
```



---



```{=html}
<!--template-web-source-455241ffe34fdd516f86b8b88a31cee474fe93c9a41b5262c2fc6c779f7745da-2-start-->
```

# Methodology {#sec:methodology}

## Tokens {#sec:tokens}

For each model request the ledger records the provider's own usage fields: uncached input $n_{\mathrm{in}}$, cache-write $n_{\mathrm{cw}}$, cache-read $n_{\mathrm{cr}}$ and output $n_{\mathrm{out}}$ tokens (thinking tokens are a subset of output). Transcripts stream a request as several lines sharing one message identifier; the parser keeps one record per identifier with the field-wise maximum, because summing lines would over-count. Requests are attributed to a step when their timestamp falls in the step's half-open window $[t_{\mathrm{start}}, t_{\mathrm{end}})$; others are reported as unattributed rather than guessed. Committed usage data contains identifiers, models, times and counts only, never prompt text.

## Energy {#sec:energy}

Energy of a request on model $m$ is

$$
E = \mathrm{PUE}\sum_{c\in\{\mathrm{in},\mathrm{cw},\mathrm{cr},\mathrm{out}\}} n_c\, \epsilon_{m,c}
$$

where $\epsilon_{m,c}$ is joules per token for category $c$. Each $\epsilon_{m,c}$ and PUE is a band $[\ell, \bar{x}, h]$. Bands combine in two ways. *Interval* totals use all lows, all centrals and all highs. *Monte-Carlo* totals draw each coefficient log-uniformly in its band, sharing one draw per (model tier, category) across all requests so that coefficient error is correlated rather than averaged away, and report percentiles of total joules. Defaults put decode above prefill by roughly an order of magnitude and cache reads another order lower; they are assumptions, not vendor measurements, and are tagged `assumption` in the code. Local compute is added from the best available meter: an external wall meter, GPU board power, RAPL, or, weakest, CPU-seconds times an assumed wattage; the method is recorded per step.

## Information {#sec:information}

A question has mutually exclusive hypotheses and a prior $p_0$. A belief $p$ has entropy $H(p) = -\sum_h p_h \log_2 p_h$ [@shannon1948mathematical]. Entropy reduction is $H(p_0) - H(p)$. It is cheap but gameable: moving belief to near-certainty lowers entropy whether or not the belief is right. When the question resolves to truth $h^\ast$ we use the log score gain

$$
\Delta_{\log} = \log_2 \frac{p(h^\ast)}{p_0(h^\ast)}
$$

a strictly proper rule [@good1952rational; @gneiting2007strictly]: confident wrong beliefs lose bits. For the creation-energy question no ground truth for hosted-model energy exists, so only entropy reduction is available and is conditional on the declared bands.

## Joules per bit and the physical floor {#sec:landauer}

Total joules (model plus local) divided by bits gained gives joules per bit. Erasing one bit at temperature $T$ costs at least $k_B T \ln 2$ [@landauer1961irreversibility; @berut2012experimental], 2.871e-21 J at 300 K. We report the ratio of observed joules per bit to that floor to make the gap visible; it is a scale reference, not a claim that inference operates near it.

## Integrity {#sec:integrity}

Ledger events are JSON lines, each carrying the SHA-256 of its predecessor and its own body. Verification and reporting refuse an edited, reordered or inserted event. This is tamper-evidence, not proof that what was logged is true.

```{=html}
<!--template-web-source-455241ffe34fdd516f86b8b88a31cee474fe93c9a41b5262c2fc6c779f7745da-2-end-->
```



---



```{=html}
<!--template-web-source-455241ffe34fdd516f86b8b88a31cee474fe93c9a41b5262c2fc6c779f7745da-3-start-->
```

# Results: the ledger accounts for its own creation {#sec:results}

**Question.** What was the total energy, in joules, of the agentic work that created this repository? **Hypotheses** are four decade bins of total joules (below 10 kJ, 10 to 100 kJ, 100 kJ to 1 MJ, above 1 MJ). **Prior** is uniform (2.00 bits).

## Tokens {#sec:res_tokens}

The creation session made 116 deduplicated requests across 13 attributed steps on `claude-sonnet-5-5`. Advisor models configured for the session: `claude-opus-5-5`; their tokens are not reported in the transcript usage and are **not counted**, so all totals are lower bounds.

| category | tokens |
|---|---:|
| uncached input | 231 |
| cache write | 255,585 |
| cache read | 25,665,585 |
| output (of which thinking: 35,524) | 126,140 |
| **all categories** | **26,047,541** |

: Provider-reported tokens for the creation session

## Energy {#sec:res_energy}

Under the assumed bands the interval total is 72,672 to 6,125,662 J, central 641,421 J (20.2 to 1,702 Wh, central 178 Wh). Monte-Carlo draws (20,000) give a 95% interval of 167,318 to 3,581,589 J with median 965,433 J. Local compute added 700 J (method: cpu-time-estimate).

![Energy per step: grey line is the assumed band, dot the central estimate.](../figures/step_energy.png){#fig:step_energy width=85%}

## Information {#sec:res_info}

Binning the Monte-Carlo draws gives the posterior in the posterior figure: 0.000 below 10 kJ, 0.001 for 10 to 100 kJ, 0.514 for 100 kJ to 1 MJ and 0.485 above 1 MJ. Entropy falls from 2.00 to 1.01 bits, a gain of **0.99 bits**. This gives **649,624 J per bit** (band 74,230 to 6,197,943), about 2.26e+26 times the Landauer floor.

![Prior and posterior belief over the energy decade of the creation.](../figures/posterior.png){#fig:posterior width=70%}

A secondary question asks whether output tokens account for more than half of the joules. Given the bands the probability is 0.39: cache reads are so numerous that the answer depends on the ratio of cache-read to output coefficients, which the assumed bands do not pin down. Only measurement narrows it (the local-LLM calibration section).

## Reading the result {#sec:reading}

The posterior mass is a statement about our *assumptions*. Narrowing the coefficient bands, not collecting more tokens, is what would add bits. The ledger therefore reports a large joules-per-bit figure without apology: energy was spent and the declared model leaves most of the decade question open.

```{=html}
<!--template-web-source-455241ffe34fdd516f86b8b88a31cee474fe93c9a41b5262c2fc6c779f7745da-3-end-->
```



---



```{=html}
<!--template-web-source-455241ffe34fdd516f86b8b88a31cee474fe93c9a41b5262c2fc6c779f7745da-4-start-->
```

# Local-LLM calibration protocol {#sec:local}

Hosted-model energy is unpublished, but a local open-weights model can be metered. The `energy_ledger` package implements the following protocol against the Ollama HTTP API [@ollama_api].

1. **Exact tokens.** `/api/generate` with `stream: false` returns `prompt_eval_count` and `eval_count`; tokens are read back, never estimated from word counts.
2. **Meter.** Choose the best available rung: an external wall meter or smart plug via a command that prints watts (system boundary, preferred); NVIDIA board power via `nvidia-smi` (GPU only); RAPL (CPU package only). Power is integrated by trapezoid-rule sampling in a thread, closing the final partial interval.
3. **Idle baseline.** Measure mean idle watts for a fixed interval and subtract it over each run's wall time, so only the *marginal* energy of inference is attributed.
4. **Warm start.** Run one unmetered generation so model load is outside the measured region.
5. **Design.** A full factorial over prompt length and output length with repeats decorrelates prefill from decode.
6. **Fit.** Ordinary least squares $J_{\mathrm{net}} = a\, n_{\mathrm{prompt}} + b\, n_{\mathrm{out}} + c$ with 95% bootstrap intervals gives prefill $a$, decode $b$ and per-request overhead $c$. Rank-deficient designs are rejected.
7. **Use.** `calibrated_model` gives that local model *measured* coefficients while other tiers keep their assumed bands. Cache-read is not observable through Ollama and is set as an explicit assumed ratio of prefill. `anchor_hosted` is an opt-in, explicitly assumed transfer to a hosted tier through a declared scale band; it is never applied by default.

## What was verified, and what was not {#sec:verified}

The tests run a real loopback server speaking the Ollama protocol whose work takes wall time proportional to token counts, with a real power source that reports load watts while busy. The fit recovers the known per-token joules within tolerance, decode exceeds prefill, and invalid designs are refused. This verifies the **estimator**. It does **not** verify any physical model: no Ollama server, GPU or power meter was available where this repository was built, and RAPL was absent. No measured joules-per-token figure from real hardware appears in this paper. Running `scripts/calibrate_local_llm.py` on the user's machine produces one.

## Transfer limits {#sec:transfer}

Even a good local measurement bounds hosted energy only through assumptions about parameter count, batching, quantisation and hardware. We therefore treat local calibration as (i) exact for the local model on that machine, (ii) informative about the *shape* (decode over prefill, cache-read over prefill), and (iii) an anchor for hosted models only with a declared scale band.

```{=html}
<!--template-web-source-455241ffe34fdd516f86b8b88a31cee474fe93c9a41b5262c2fc6c779f7745da-4-end-->
```



---



```{=html}
<!--template-web-source-455241ffe34fdd516f86b8b88a31cee474fe93c9a41b5262c2fc6c779f7745da-5-start-->
```

# Limitations and threats to validity {#sec:limits}

- **Assumed coefficients.** Every hosted-model energy figure rests on declared bands, not vendor data. The posterior over energy decades is conditional on them.
- **Lower bound on tokens.** Advisor-model tokens and any provider-side hidden computation are not in the transcript usage. Steps outside the transcript (human time, other tools) are not counted.
- **System boundary.** Datacenter energy is modelled at the IT boundary times a PUE band; embodied energy of hardware, networking, cooling of user devices and the user's own client are excluded.
- **Step attribution.** Step windows for the creation were assigned after the fact from timestamps and the work phase, not recorded live; boundaries are judgment calls.
- **No ground truth.** Without a resolution, only entropy reduction is available, and it is gameable. We state the bits as conditional, not as knowledge about the physical world.
- **Prior arbitrariness.** The decade bins and uniform prior are a modelling choice; another binning gives a different bit count.
- **Local calibration unexecuted.** See the verification subsection of the calibration section.
- **Single run.** One creation session is one sample; nothing here generalises across projects.

```{=html}
<!--template-web-source-455241ffe34fdd516f86b8b88a31cee474fe93c9a41b5262c2fc6c779f7745da-5-end-->
```



---



```{=html}
<!--template-web-source-455241ffe34fdd516f86b8b88a31cee474fe93c9a41b5262c2fc6c779f7745da-6-start-->
```

# Reproducibility {#sec:reproducibility}

All numbers in the Results section are produced by `scripts/creation_analysis.py` from committed, prompt-free usage data (`data/creation_usage.json`, `data/creation_steps.json`, `data/creation_local.json`) and injected through `scripts/z_generate_manuscript_variables.py`; none is typed by hand. Monte-Carlo draws are seeded (seed 20261209, 20,000 samples). The ledger file `output/data/creation_ledger.jsonl` is hash-chained and verified before every report.

```bash
uv run pytest projects/active/energy_ledger/tests --cov=projects/active/energy_ledger/src
uv run python projects/active/energy_ledger/scripts/creation_analysis.py
uv run python scripts/pipeline/stage_03_render.py --project active/energy_ledger
```

To refresh the creation data from a Claude Code session, run `python -m energy_ledger export-usage --transcripts <session dir> --out data/creation_usage.json` and update the step windows. Raw transcripts contain prompts and must not be committed.

```{=html}
<!--template-web-source-455241ffe34fdd516f86b8b88a31cee474fe93c9a41b5262c2fc6c779f7745da-6-end-->
```



---



```{=html}
<!--template-web-source-455241ffe34fdd516f86b8b88a31cee474fe93c9a41b5262c2fc6c779f7745da-7-start-->
```

# References {#sec:references}

Bibliography lives in `manuscript/references.bib` and is read by Pandoc during PDF render. The build pipeline invokes Pandoc with `--natbib`, so every `[@key]` citation in the manuscript is rewritten to the appropriate `\cite{}`/`\citep{}`/`\citet{}` LaTeX command and resolved against the bib file.

To validate that `references.bib` is syntactically clean and contains the required fields per entry type:

```bash
uv run python -m infrastructure.reference.citation.cli validate \
    projects/templates/template_code_project/manuscript/references.bib --strict
```

```{=html}
<!--template-web-source-455241ffe34fdd516f86b8b88a31cee474fe93c9a41b5262c2fc6c779f7745da-7-end-->
```
