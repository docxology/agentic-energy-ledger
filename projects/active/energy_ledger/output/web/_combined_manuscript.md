```{=html}
<!--template-web-source-20f58a6565409a966a2963bc68e6f7c0312a129bbf759385babeb0e692e57186-0-start-->
```

![Cover. Title, author and DOI block, headline numbers from the run (requests, tokens, central energy, wall-clock, bits gained, joules per bit), and three summaries: clock time by kind of work, token share versus energy share by category, and the belief over the total-energy decade.](../figures/cover.png){#fig:cover width=100%}

# Abstract {#sec:abstract}

Agentic research consumes tokens, tokens consume electricity, and the point of research is to remove uncertainty about a question. We describe a ledger that joins these three quantities per step: provider-reported tokens by model (input, cache-write, cache-read, output), energy in joules with explicit low/central/high uncertainty bands, and bits of uncertainty reduced about a stated question, scored both by entropy reduction and, when ground truth exists, by a proper log score [@good1952rational; @gneiting2007strictly]. The ledger reports joules per bit and its ratio to the Landauer limit $k_B T \ln 2$ [@landauer1961irreversibility].

The first measurement is the ledger's own creation. 213 model requests on `claude-sonnet-5-5` used 436 uncached input, 485,125 cache-write, 48,920,486 cache-read and 220,517 output tokens. Under assumed per-token energy bands this is 1,174,554 J (326 Wh) central, with a band of 131,924 to 11,374,169 J. Asked "what was the total energy of creating this repository?" over four decade-wide bins (prior 2.00 bits), the propagated belief has entropy 0.86 bits, a gain of 1.14 bits, or about 1,035,057 J per bit — roughly 3.61e+26 times the Landauer floor at 300 K, a scale reference rather than a claim of thermodynamic efficiency.

Clock time is recorded alongside order and progress: the session took 136.2 minutes of wall-clock, 43.7 of them agent-active (32%), for 213 requests, about 370 kJ and 42.9 minutes per thousand words of manuscript prose. Scoring four questions the work answered gives a nominal 7.1 bits (4.0 from measured quantities, 3.1 conditional on assumptions), an upper bound because the questions are correlated and their priors were set after the fact.

Because providers publish no per-token energy, the ledger also measures local open-weights inference through the Ollama API with idle-baseline subtraction and a regression for prefill and decode joules per token. That calibration protocol is implemented and tested against a real loopback server but **has not yet been run on physical hardware**; every energy figure here is therefore conditional on assumed coefficients.

**Keywords:** energy accounting; large language models; agentic workflows; information gain; Landauer limit

```{=html}
<!--template-web-source-20f58a6565409a966a2963bc68e6f7c0312a129bbf759385babeb0e692e57186-0-end-->
```



---



```{=html}
<!--template-web-source-20f58a6565409a966a2963bc68e6f7c0312a129bbf759385babeb0e692e57186-1-start-->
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
<!--template-web-source-20f58a6565409a966a2963bc68e6f7c0312a129bbf759385babeb0e692e57186-1-end-->
```



---



```{=html}
<!--template-web-source-20f58a6565409a966a2963bc68e6f7c0312a129bbf759385babeb0e692e57186-2-start-->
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

## Clock time {#sec:clock}

A request's latency is not in the usage record, but each request is issued when the previous turn's tools finish. The gap between consecutive request timestamps inside a step is therefore the active turn (model plus tools) when it is at most an idle threshold, and waiting otherwise (a person, CI, a pause). Time in a step before its first or after its last request is *unobserved*. The default threshold is 120 seconds; every result is also reported at 60 and 300 seconds. Each step carries a kind (planning, software, ops, manuscript) so cost can be summed by kind. Dividing central energy by active time gives a model-implied mean power, which is a consistency check on the assumed coefficients and not a measurement.

## Questions and their bits {#sec:portfolio}

A single question undervalues the work, so four are scored. *Measured* questions (cache-read share of tokens, session wall-clock) are resolved by exact measurement of the thing asked: the posterior is a point mass and the bits equal the proper log score $\log_2(1/p_{\text{truth}})$ under a uniform prior. *Assumption-conditional* questions (total energy decade, active fraction) propagate evidence through declared assumptions, and their bits are entropy reduction conditional on those assumptions. Priors were declared after the session, so the bits measure value against a uniform prior over arbitrary bins, not pre-registered surprise, and each question's bits are capped at $\log_2$ of its bin count. Bits are summed only as a nominal total: outcomes are correlated (energy depends on tokens), so the sum is an upper bound.

## Value of information {#sec:voi}

Total joules are PUE times the sum over tier and category of tokens times a coefficient. Revealing one coefficient exactly, drawn from its band, leaves the others uncertain. The expected drop in decade-posterior entropy, averaged over the revealed value, is the expected value of perfect information in bits. It ranks which coefficient a local calibration should pin down first.

## Everyday units {#sec:units}

Total joules are also divided by round reference values (gasoline gallon equivalent, phone, laptop and electric-car batteries, a boiled litre of water, a day of household electricity and of brain activity) so the scale is intuitive. The constants are declared in one source file and quoted with their basis in the results table; they compare energy content only.

## Joules per bit and the physical floor {#sec:landauer}

Total joules (model plus local) divided by bits gained gives joules per bit. Erasing one bit at temperature $T$ costs at least $k_B T \ln 2$ [@landauer1961irreversibility; @berut2012experimental], 2.871e-21 J at 300 K. We report the ratio of observed joules per bit to that floor to make the gap visible; it is a scale reference, not a claim that inference operates near it.

## Integrity {#sec:integrity}

Ledger events are JSON lines, each carrying the SHA-256 of its predecessor and its own body. Verification and reporting refuse an edited, reordered or inserted event. This is tamper-evidence, not proof that what was logged is true.

```{=html}
<!--template-web-source-20f58a6565409a966a2963bc68e6f7c0312a129bbf759385babeb0e692e57186-2-end-->
```



---



```{=html}
<!--template-web-source-20f58a6565409a966a2963bc68e6f7c0312a129bbf759385babeb0e692e57186-3-start-->
```

# Results: the ledger accounts for its own creation {#sec:results}

**Question.** What was the total energy, in joules, of the agentic work that created this repository? **Hypotheses** are four decade bins of total joules (below 10 kJ, 10 to 100 kJ, 100 kJ to 1 MJ, above 1 MJ). **Prior** is uniform (2.00 bits).

## Tokens {#sec:res_tokens}

The creation session spanned 136 minutes and made 213 deduplicated requests across 16 attributed steps on `claude-sonnet-5-5`. Advisor models configured for the session: `claude-opus-5-5`; their tokens are not reported in the transcript usage and are **not counted**, so all totals are lower bounds.

| category | tokens | share of tokens | share of central energy |
|---|---:|---:|---:|
| uncached input | 436 | 0.0% | 0.0% |
| cache write | 485,125 | 1.0% | 5.0% |
| cache read | 48,920,486 | 98.6% | 50.0% |
| output (of which thinking: 58,249) | 220,517 | 0.4% | 45.1% |
| **all categories** | **49,626,564** | | |

: Provider-reported tokens for the creation session, and each category's share of tokens and of central energy.

![Token share versus central-energy share by category. Cache reads dominate the token count; how much they matter for energy is set by the assumed coefficients.](../figures/token_energy_share.png){#fig:token_energy_share width=95%}

Per step, the same counts are:

| step | req. | input | cache wr. | cache rd. | output | central J | band J |
|----------------------------------|------:|--------:|-----------:|-------------:|---------:|----------:|--------------------|
| 01-explore-template | 3 | 6 | 67,072 | 291,820 | 3,632 | 20,268 | 2,257 to 198,870 |
| 02-create-private-repo | 2 | 4 | 6,456 | 249,125 | 3,603 | 12,412 | 1,534 to 101,104 |
| 03-implement-ledger-core | 5 | 9 | 18,205 | 685,876 | 19,442 | 57,077 | 7,371 to 421,832 |
| 04-tests-lint-typecheck | 4 | 8 | 9,268 | 612,710 | 2,802 | 15,190 | 1,701 to 147,850 |
| 05-cli-usage-export | 4 | 7 | 8,225 | 645,891 | 10,191 | 33,197 | 4,164 to 262,097 |
| 06-docs-and-publish | 14 | 29 | 18,855 | 2,444,982 | 7,522 | 49,659 | 5,379 to 507,903 |
| 07-pr-ci-monitor-and-fix | 17 | 38 | 10,970 | 3,241,881 | 3,299 | 48,141 | 4,776 to 552,279 |
| 08-scope-standalone-rebuild | 11 | 22 | 20,061 | 2,259,054 | 9,264 | 51,752 | 5,763 to 507,943 |
| 09-restructure-and-library-extensions | 18 | 35 | 43,513 | 4,338,046 | 39,158 | 151,262 | 18,173 to 1,303,399 |
| 10-tests-and-coverage | 16 | 31 | 21,929 | 4,382,290 | 8,076 | 74,605 | 7,727 to 811,424 |
| 11-manuscript-and-metadata | 8 | 16 | 8,406 | 2,288,586 | 5,855 | 42,526 | 4,542 to 443,746 |
| 12-render-validate-debug | 6 | 11 | 9,677 | 1,770,348 | 4,982 | 34,364 | 3,698 to 354,814 |
| 13-trim-ci-docs-and-final-refresh | 8 | 15 | 12,948 | 2,454,976 | 8,314 | 50,969 | 5,587 to 512,401 |
| 14-visuals-authorship-cleanup | 25 | 52 | 44,308 | 8,313,963 | 27,435 | 170,935 | 18,687 to 1,725,159 |
| 15-clock-time-and-information-methods | 13 | 28 | 104,542 | 3,075,050 | 25,173 | 109,864 | 12,840 to 995,707 |
| 16-manuscript-final-render | 59 | 125 | 80,690 | 11,865,888 | 41,769 | 252,334 | 27,725 to 2,527,641 |

: Tokens and energy by step. Step windows are assigned after the fact and are judgment calls.

## Energy {#sec:res_energy}

Under the assumed bands the interval total is 131,924 to 11,374,169 J, central 1,174,554 J (36.6 to 3,159 Wh, central 326 Wh). Monte-Carlo draws (20,000) give a 95% interval of 294,684 to 6,738,860 J with median 1,776,990 J. Local compute added 700 J (method: cpu-time-estimate), which is negligible beside the model-side estimate.

![Energy by step. Left: central estimate stacked by token category. Right: the assumed band on a log axis, central as a dot.](../figures/step_energy.png){#fig:step_energy width=100%}



## Everyday comparisons {#sec:res_compare}

Joules are hard to feel, so the central estimate is also expressed in familiar units. It equals 9.7 thousandths of a US gallon of gasoline, about 21.8 smartphone batteries, 5.4 laptop batteries or 125 AA cells, 3.5 litres of water brought to the boil, 0.5 percent of an electric-car pack, or 16 minutes of a US household's electricity. The band spans about two orders of magnitude, so these are scale references and not precise equivalents.

| unit | J per unit | basis | low | central | high |
|------------------------------------|-----------:|------------------------------------------|---------:|---------:|---------:|
| food Calorie (kcal) | 4,184 | thermochemical kilocalorie | 31.5 | 281 | 2,718 |
| AA alkaline cell | 9,400 | about 2.6 Wh of stored energy | 14.0 | 125 | 1,210 |
| smartphone battery | 5.4e+04 | about 15 Wh | 2.4 | 21.8 | 211 |
| laptop battery | 2.16e+05 | about 60 Wh | 0.611 | 5.4 | 52.7 |
| litre of water boiled | 3.35e+05 | 4186 J/(kg K) x 80 K, 20 to 100 C | 0.394 | 3.5 | 34.0 |
| human brain, one day | 1.73e+06 | about 20 W for 24 h | 0.076 | 0.679 | 6.6 |
| US household electricity, one day | 1.04e+08 | about 29 kWh per day | 0.001 | 0.011 | 0.109 |
| US gallon of gasoline | 1.213e+08 | 33.7 kWh gasoline-gallon equivalent (EPA) | 0.001 | 0.010 | 0.094 |
| electric-car battery pack | 2.16e+08 | about 60 kWh | 6.1e-04 | 0.005 | 0.053 |

: The creation expressed in everyday units. Unit values are round public reference figures, declared in the source; the band is the assumed low-to-high energy range.

![The creation in everyday units on a log axis, with the assumed band.](../figures/comparison.png){#fig:comparison width=90%}

Gasoline is a useful anchor because it carries chemical, not delivered, energy: burning a gallon in a car delivers a fraction of its content as motion, whereas the ledger's joules are electricity at the datacenter boundary. The comparison is of energy content only.

## Clock time and resources {#sec:res_clock}

The session took **136.2 minutes** of wall-clock. At the default threshold 43.7 minutes (32%) were agent-active; the active fraction is 26% at the 60 s threshold and 42% at 300 s. Central energy over active time implies a mean power of 448 W, a model-implied figure.

![Creation on the clock. Top: steps on UTC clock time coloured by kind, one tick per model request, with wall-clock, active share and request count. Bottom: cumulative central energy with the assumed band.](../figures/timeline.png){#fig:timeline width=100%}

| step | kind | wall min | active min | active | req. |
|----------------------------------|------------|---------:|-----------:|--------:|------:|
| 01-explore-template | planning | 1.0 | 0.5 | 49% | 3 |
| 02-create-private-repo | ops | 0.4 | 0.1 | 15% | 2 |
| 03-implement-ledger-core | software | 1.9 | 1.4 | 74% | 5 |
| 04-tests-lint-typecheck | software | 0.8 | 0.5 | 58% | 4 |
| 05-cli-usage-export | software | 0.7 | 0.5 | 81% | 4 |
| 06-docs-and-publish | ops | 3.2 | 1.9 | 59% | 14 |
| 07-pr-ci-monitor-and-fix | ops | 3.8 | 1.9 | 51% | 17 |
| 08-scope-standalone-rebuild | planning | 3.0 | 1.7 | 58% | 11 |
| 09-restructure-and-library-extensions | software | 4.0 | 3.8 | 93% | 18 |
| 10-tests-and-coverage | software | 3.0 | 2.4 | 82% | 16 |
| 11-manuscript-and-metadata | manuscript | 1.8 | 0.8 | 44% | 8 |
| 12-render-validate-debug | manuscript | 2.4 | 1.8 | 76% | 6 |
| 13-trim-ci-docs-and-final-refresh | ops | 2.2 | 1.9 | 86% | 8 |
| 14-visuals-authorship-cleanup | manuscript | 8.8 | 8.3 | 94% | 25 |
| 15-clock-time-and-information-methods | software | 5.8 | 4.2 | 73% | 13 |
| 16-manuscript-final-render | manuscript | 93.3 | 11.9 | 13% | 59 |

: Clock time per step. Active time uses the default idle threshold; the remainder of each step is unobserved or waiting.

| kind | wall min | active min | central kJ | share of kJ |
|--------------|---------:|-----------:|------------:|------------:|
| planning | 4.0 | 2.2 | 72 | 6% |
| software | 16.3 | 12.9 | 441 | 38% |
| ops | 9.6 | 5.8 | 161 | 14% |
| manuscript | 106.3 | 22.8 | 500 | 43% |

: Resources by kind of work.

![Resources by kind of work: wall-clock and active minutes, central energy, and model-implied mean power.](../figures/resources.png){#fig:resources width=100%}

**Cost of a manuscript.** Steps tagged manuscript took 106.3 minutes and 500 kJ (43% of the total). That is a lower bound for producing the manuscript, since it depends on the software, analysis and operations around it; the whole-project figures are the upper bound. The numbered sections hold 3,177 words of prose, so the whole project cost 370 kJ and 42.9 minutes per thousand words, or 15,621 tokens per word.

## Information {#sec:res_info}

Binning the Monte-Carlo draws gives the posterior in the posterior figure: 0.000 below 10 kJ, 0.000 for 10 to 100 kJ, 0.287 for 100 kJ to 1 MJ and 0.713 above 1 MJ. Entropy falls from 2.00 to 0.86 bits, a gain of **1.14 bits**. This gives **1,035,057 J per bit** (band 116,804 to 10,017,954), about 3.61e+26 times the Landauer floor.

| quantity | value |
|---|---:|
| bits gained about the energy decade | 1.14 bits |
| energy per bit (central) | 1,035,057 J/bit |
| energy per bit (band) | 116,804 to 10,017,954 J/bit |
| Landauer floor at 300 K | 2.871e-21 J/bit |
| observed / Landauer floor | 3.61e+26 |
| bits per megajoule (nominal portfolio) | 6.1 |

: Energy per bit of uncertainty reduced. The first five rows use the energy-decade question; the last uses the nominal four-question portfolio and is an upper bound.

![Left: Monte-Carlo distribution of total energy with decade edges, median and 95% interval. Right: prior and posterior belief over the energy decade.](../figures/posterior.png){#fig:posterior width=100%}

A secondary question asks whether output tokens account for more than half of the joules. Given the bands the probability is 0.36: cache reads are so numerous that the answer depends on the ratio of cache-read to output coefficients, which the assumed bands do not pin down. Only measurement narrows it, as described in the local-LLM calibration section.

## What the work is worth in bits {#sec:res_worth}

| id | question | basis | bins | bits |
|-----|--------------------------------------|------------------------|------:|-------:|
| Q1 | Total energy decade (J) | assumption-conditional | 4 | 1.14 |
| Q2 | Cache-read share of tokens | measured | 4 | 2.00 |
| Q3 | Session wall-clock | measured | 4 | 2.00 |
| Q4 | Agent-active fraction of wall-clock | assumption-conditional | 4 | 2.00 |

: Questions scored in bits. Measured questions use the log score; conditional ones use entropy reduction.

![Bits per question against each question's ceiling. Measured and assumption-conditional bits are separate classes.](../figures/portfolio.png){#fig:portfolio width=90%}

The nominal total is 7.1 bits, 4.0 measured and 3.1 conditional, an upper bound. Against it the session cost 164,608 J per nominal bit, or 6.1 bits per megajoule, 0.05 bits per minute and 2.2 bits per thousand words. These rates compare designs of the same ledger, not research projects: the measured questions are near the ceiling by construction, so the informative number is the one about the physical quantity, 1.14 bits about energy.

**Which measurement is worth most.** Learning `sonnet/cache_read` exactly adds an expected 0.26 bits about the energy decade, `sonnet/output` adds 0.14, and all other coefficients together 0.01. A local calibration should therefore target those two coefficients first.

![Expected bits added by learning each coefficient exactly.](../figures/voi.png){#fig:voi width=75%}

## Reading the result {#sec:reading}

The posterior mass is a statement about our *assumptions*. Narrowing the coefficient bands, not collecting more tokens, is what would add bits. The ledger therefore reports a large joules-per-bit figure without apology: energy was spent and the declared model leaves part of the decade question open.

```{=html}
<!--template-web-source-20f58a6565409a966a2963bc68e6f7c0312a129bbf759385babeb0e692e57186-3-end-->
```



---



```{=html}
<!--template-web-source-20f58a6565409a966a2963bc68e6f7c0312a129bbf759385babeb0e692e57186-4-start-->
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
<!--template-web-source-20f58a6565409a966a2963bc68e6f7c0312a129bbf759385babeb0e692e57186-4-end-->
```



---



```{=html}
<!--template-web-source-20f58a6565409a966a2963bc68e6f7c0312a129bbf759385babeb0e692e57186-5-start-->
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
- **Idle threshold.** Active versus waiting time depends on a declared threshold; results are shown at three. Unobserved time inside a step is neither active nor waiting.
- **Post-hoc priors and correlated questions.** Priors for the portfolio were declared after the session and the four outcomes are correlated, so the nominal bit sum is an upper bound and not an amount of knowledge.
- **Manuscript cost bounds.** Steps tagged manuscript give a lower bound on manuscript cost; the whole project is the upper bound. Tags are judgment calls.
- **Clock times.** Timestamps come from request records; tool run time between requests is inferred from gaps, not measured.

```{=html}
<!--template-web-source-20f58a6565409a966a2963bc68e6f7c0312a129bbf759385babeb0e692e57186-5-end-->
```



---



```{=html}
<!--template-web-source-20f58a6565409a966a2963bc68e6f7c0312a129bbf759385babeb0e692e57186-6-start-->
```

# Reproducibility {#sec:reproducibility}

All numbers in the Results section are produced by `scripts/creation_analysis.py` from committed, prompt-free usage data (`data/creation_usage.json`, `data/creation_steps.json`, `data/creation_local.json`) and injected through `scripts/z_generate_manuscript_variables.py`; none is typed by hand. Monte-Carlo draws are seeded (seed 20261209, 20,000 samples). The ledger file `output/data/creation_ledger.jsonl` is hash-chained and verified before every report.

```bash
uv run pytest projects/active/energy_ledger/tests --cov=projects/active/energy_ledger/src
uv run python projects/active/energy_ledger/scripts/creation_analysis.py
uv run python scripts/pipeline/stage_03_render.py --project active/energy_ledger
```

To refresh the creation data from a Claude Code session, run `python -m energy_ledger export-usage --transcripts <session dir> --out data/creation_usage.json` and update the step windows; `scripts/refresh_creation_data.py --transcripts <dir> --new-step NAME --kind KIND` does both and keeps clock times current. Raw transcripts contain prompts and must not be committed.

## Availability {#sec:availability}

Version 0.1.0 is archived at [doi:10.5281/zenodo.25024886](https://doi.org/10.5281/zenodo.25024886). The source repository is <https://github.com/docxology/agentic-energy-ledger>; the method, tests, frozen data and manuscript sources are under `projects/active/energy_ledger/`. The library installs without the vendored rendering template.

```{=html}
<!--template-web-source-20f58a6565409a966a2963bc68e6f7c0312a129bbf759385babeb0e692e57186-6-end-->
```



---



```{=html}
<!--template-web-source-20f58a6565409a966a2963bc68e6f7c0312a129bbf759385babeb0e692e57186-7-start-->
```

# References {#sec:references}

::: {#refs}
:::

```{=html}
<!--template-web-source-20f58a6565409a966a2963bc68e6f7c0312a129bbf759385babeb0e692e57186-7-end-->
```
