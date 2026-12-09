# Results: the ledger accounts for its own creation {#sec:results}

**Question.** What was the total energy, in joules, of the agentic work that created this repository? **Hypotheses** are four decade bins of total joules (below 10 kJ, 10 to 100 kJ, 100 kJ to 1 MJ, above 1 MJ). **Prior** is uniform ({{PRIOR_BITS}} bits).

## Tokens {#sec:res_tokens}

The creation session spanned {{DURATION_MIN}} minutes and made {{N_REQUESTS}} deduplicated requests across {{N_STEPS}} attributed steps on {{MODELS}}. Advisor models configured for the session: {{ADVISORS}}; their tokens are not reported in the transcript usage and are **not counted**, so all totals are lower bounds.

| category | tokens | share of tokens | share of central energy |
|---|---:|---:|---:|
| uncached input | {{TOK_INPUT}} | {{SHARE_TOK_INPUT}} | {{SHARE_J_INPUT}} |
| cache write | {{TOK_CACHE_WRITE}} | {{SHARE_TOK_CACHE_WRITE}} | {{SHARE_J_CACHE_WRITE}} |
| cache read | {{TOK_CACHE_READ}} | {{SHARE_TOK_CACHE_READ}} | {{SHARE_J_CACHE_READ}} |
| output (of which thinking: {{TOK_THINKING}}) | {{TOK_OUTPUT}} | {{SHARE_TOK_OUTPUT}} | {{SHARE_J_OUTPUT}} |
| **all categories** | **{{TOK_TOTAL}}** | | |

: Provider-reported tokens for the creation session, and each category's share of tokens and of central energy.

![Token share versus central-energy share by category. Cache reads dominate the token count; how much they matter for energy is set by the assumed coefficients.](../output/figures/token_energy_share.png){#fig:token_energy_share width=95%}

Per step, the same counts are:

{{STEP_TABLE}}

: Tokens and energy by step. Step windows are assigned after the fact and are judgment calls.

## Energy {#sec:res_energy}

Under the assumed bands the interval total is {{J_LOW}} to {{J_HIGH}} J, central {{J_CENTRAL}} J ({{WH_LOW}} to {{WH_HIGH}} Wh, central {{WH_CENTRAL}} Wh). Monte-Carlo draws ({{MC_SAMPLES}}) give a 95% interval of {{P_LOW}} to {{P_HIGH}} J with median {{P_MED}} J. Local compute added {{J_LOCAL}} J (method: {{LOCAL_METHOD}}), which is negligible beside the model-side estimate.

![Energy by step. Left: central estimate stacked by token category. Right: the assumed band on a log axis, central as a dot.](../output/figures/step_energy.png){#fig:step_energy width=100%}



## Everyday comparisons {#sec:res_compare}

Joules are hard to feel, so the central estimate is also expressed in familiar units. It equals {{EQ_GALLON_MILL}} thousandths of a US gallon of gasoline, about {{EQ_PHONE}} smartphone batteries, {{EQ_LAPTOP}} laptop batteries or {{EQ_AA}} AA cells, {{EQ_KETTLE}} litres of water brought to the boil, {{EQ_EV_PCT}} percent of an electric-car pack, or {{EQ_HOME_MIN}} minutes of a US household's electricity. The band spans about two orders of magnitude, so these are scale references and not precise equivalents.

{{COMPARE_TABLE}}

: The creation expressed in everyday units. Unit values are round public reference figures, declared in the source; the band is the assumed low-to-high energy range.

![The creation in everyday units on a log axis, with the assumed band.](../output/figures/comparison.png){#fig:comparison width=90%}

Gasoline is a useful anchor because it carries chemical, not delivered, energy: burning a gallon in a car delivers a fraction of its content as motion, whereas the ledger's joules are electricity at the datacenter boundary. The comparison is of energy content only.

## Clock time and resources {#sec:res_clock}

The session took **{{WALL_MIN}} minutes** of wall-clock. At the default threshold {{ACTIVE_MIN}} minutes ({{ACTIVE_PCT}}) were agent-active; the active fraction is {{ACTIVE_PCT_60}} at the 60 s threshold and {{ACTIVE_PCT_300}} at 300 s. Central energy over active time implies a mean power of {{MEAN_POWER_W}} W, a model-implied figure.

![Creation on the clock. Top: steps on UTC clock time coloured by kind, one tick per model request, with wall-clock, active share and request count. Bottom: cumulative central energy with the assumed band.](../output/figures/timeline.png){#fig:timeline width=100%}

{{CLOCK_TABLE}}

: Clock time per step. Active time uses the default idle threshold; the remainder of each step is unobserved or waiting.

{{KIND_TABLE}}

: Resources by kind of work.

![Resources by kind of work: wall-clock and active minutes, central energy, and model-implied mean power.](../output/figures/resources.png){#fig:resources width=100%}

**Cost of a manuscript.** Steps tagged manuscript took {{MAN_ONLY_MIN}} minutes and {{MAN_ONLY_KJ}} kJ ({{MAN_ONLY_PCT}} of the total). That is a lower bound for producing the manuscript, since it depends on the software, analysis and operations around it; the whole-project figures are the upper bound. The numbered sections hold {{MANUSCRIPT_WORDS}} words of prose, so the whole project cost {{KJ_PER_KWORD}} kJ and {{MIN_PER_KWORD}} minutes per thousand words, or {{TOK_PER_WORD}} tokens per word.

## Information {#sec:res_info}

Binning the Monte-Carlo draws gives the posterior in the posterior figure: {{POST_B1}} below 10 kJ, {{POST_B2}} for 10 to 100 kJ, {{POST_B3}} for 100 kJ to 1 MJ and {{POST_B4}} above 1 MJ. Entropy falls from {{PRIOR_BITS}} to {{POST_BITS}} bits, a gain of **{{BITS_GAINED}} bits**. This gives **{{J_PER_BIT}} J per bit** (band {{J_PER_BIT_LOW}} to {{J_PER_BIT_HIGH}}), about {{LANDAUER_RATIO}} times the Landauer floor.

| quantity | value |
|---|---:|
| bits gained about the energy decade | {{BITS_GAINED}} bits |
| energy per bit (central) | {{J_PER_BIT}} J/bit |
| energy per bit (band) | {{J_PER_BIT_LOW}} to {{J_PER_BIT_HIGH}} J/bit |
| Landauer floor at 300 K | {{LANDAUER_J}} J/bit |
| observed / Landauer floor | {{LANDAUER_RATIO}} |
| bits per megajoule (nominal portfolio) | {{BITS_PER_MJ}} |

: Energy per bit of uncertainty reduced. The first five rows use the energy-decade question; the last uses the nominal four-question portfolio and is an upper bound.

![Left: Monte-Carlo distribution of total energy with decade edges, median and 95% interval. Right: prior and posterior belief over the energy decade.](../output/figures/posterior.png){#fig:posterior width=100%}

A secondary question asks whether output tokens account for more than half of the joules. Given the bands the probability is {{P_OUTPUT_DOMINATED}}: cache reads are so numerous that the answer depends on the ratio of cache-read to output coefficients, which the assumed bands do not pin down. Only measurement narrows it, as described in the local-LLM calibration section.

## What the work is worth in bits {#sec:res_worth}

{{QUESTION_TABLE}}

: Questions scored in bits. Measured questions use the log score; conditional ones use entropy reduction.

![Bits per question against each question's ceiling. Measured and assumption-conditional bits are separate classes.](../output/figures/portfolio.png){#fig:portfolio width=90%}

The nominal total is {{BITS_NOMINAL}} bits, {{BITS_MEASURED}} measured and {{BITS_CONDITIONAL}} conditional, an upper bound. Against it the session cost {{J_PER_NOMINAL_BIT}} J per nominal bit, or {{BITS_PER_MJ}} bits per megajoule, {{BITS_PER_MIN}} bits per minute and {{BITS_PER_KWORD}} bits per thousand words. These rates compare designs of the same ledger, not research projects: the measured questions are near the ceiling by construction, so the informative number is the one about the physical quantity, {{BITS_GAINED}} bits about energy.

**Which measurement is worth most.** Learning {{VOI_TOP}} exactly adds an expected {{VOI_TOP_BITS}} bits about the energy decade, {{VOI_SECOND}} adds {{VOI_SECOND_BITS}}, and all other coefficients together {{VOI_REST_BITS}}. A local calibration should therefore target those two coefficients first.

![Expected bits added by learning each coefficient exactly.](../output/figures/voi.png){#fig:voi width=75%}

## Reading the result {#sec:reading}

The posterior mass is a statement about our *assumptions*. Narrowing the coefficient bands, not collecting more tokens, is what would add bits. The ledger therefore reports a large joules-per-bit figure without apology: energy was spent and the declared model leaves part of the decade question open.
