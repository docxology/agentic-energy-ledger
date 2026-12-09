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

![Cumulative output tokens and energy over the session. Grey bands alternate steps; the shaded region is the assumed band.](../output/figures/timeline.png){#fig:timeline width=90%}

## Information {#sec:res_info}

Binning the Monte-Carlo draws gives the posterior in the posterior figure: {{POST_B1}} below 10 kJ, {{POST_B2}} for 10 to 100 kJ, {{POST_B3}} for 100 kJ to 1 MJ and {{POST_B4}} above 1 MJ. Entropy falls from {{PRIOR_BITS}} to {{POST_BITS}} bits, a gain of **{{BITS_GAINED}} bits**. This gives **{{J_PER_BIT}} J per bit** (band {{J_PER_BIT_LOW}} to {{J_PER_BIT_HIGH}}), about {{LANDAUER_RATIO}} times the Landauer floor.

![Left: Monte-Carlo distribution of total energy with decade edges, median and 95% interval. Right: prior and posterior belief over the energy decade.](../output/figures/posterior.png){#fig:posterior width=100%}

A secondary question asks whether output tokens account for more than half of the joules. Given the bands the probability is {{P_OUTPUT_DOMINATED}}: cache reads are so numerous that the answer depends on the ratio of cache-read to output coefficients, which the assumed bands do not pin down. Only measurement narrows it, as described in the local-LLM calibration section.

## Reading the result {#sec:reading}

The posterior mass is a statement about our *assumptions*. Narrowing the coefficient bands, not collecting more tokens, is what would add bits. The ledger therefore reports a large joules-per-bit figure without apology: energy was spent and the declared model leaves part of the decade question open.
