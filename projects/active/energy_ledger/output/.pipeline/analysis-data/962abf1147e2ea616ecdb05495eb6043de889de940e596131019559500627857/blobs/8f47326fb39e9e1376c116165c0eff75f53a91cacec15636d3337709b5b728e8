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
