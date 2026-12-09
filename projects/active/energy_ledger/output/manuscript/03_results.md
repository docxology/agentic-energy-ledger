# Results: the ledger accounts for its own creation {#sec:results}

**Question.** What was the total energy, in joules, of the agentic work that created this repository? **Hypotheses** are four decade bins of total joules (below 10 kJ, 10 to 100 kJ, 100 kJ to 1 MJ, above 1 MJ). **Prior** is uniform (2.00 bits).

## Tokens {#sec:res_tokens}

The creation session spanned 37 minutes and made 141 deduplicated requests across 14 attributed steps on `claude-sonnet-5-5`. Advisor models configured for the session: `claude-opus-5-5`; their tokens are not reported in the transcript usage and are **not counted**, so all totals are lower bounds.

| category | tokens | share of tokens | share of central energy |
|---|---:|---:|---:|
| uncached input | 283 | 0.0% | 0.0% |
| cache write | 299,893 | 0.9% | 4.4% |
| cache read | 33,979,548 | 98.7% | 50.2% |
| output (of which thinking: 41,006) | 153,575 | 0.4% | 45.4% |
| **all categories** | **34,433,299** | | |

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

: Tokens and energy by step. Step windows are assigned after the fact and are judgment calls.

## Energy {#sec:res_energy}

Under the assumed bands the interval total is 91,359 to 7,850,821 J, central 812,356 J (25.4 to 2,181 Wh, central 226 Wh). Monte-Carlo draws (20,000) give a 95% interval of 210,750 to 4,653,605 J with median 1,217,396 J. Local compute added 700 J (method: cpu-time-estimate), which is negligible beside the model-side estimate.

![Energy by step. Left: central estimate stacked by token category. Right: the assumed band on a log axis, central as a dot.](../figures/step_energy.png){#fig:step_energy width=100%}

![Cumulative output tokens and energy over the session. Grey bands alternate steps; the shaded region is the assumed band.](../figures/timeline.png){#fig:timeline width=90%}

## Information {#sec:res_info}

Binning the Monte-Carlo draws gives the posterior in the posterior figure: 0.000 below 10 kJ, 0.000 for 10 to 100 kJ, 0.422 for 100 kJ to 1 MJ and 0.578 above 1 MJ. Entropy falls from 2.00 to 0.98 bits, a gain of **1.02 bits**. This gives **798,830 J per bit** (band 90,449 to 7,714,143), about 2.78e+26 times the Landauer floor.

![Left: Monte-Carlo distribution of total energy with decade edges, median and 95% interval. Right: prior and posterior belief over the energy decade.](../figures/posterior.png){#fig:posterior width=100%}

A secondary question asks whether output tokens account for more than half of the joules. Given the bands the probability is 0.37: cache reads are so numerous that the answer depends on the ratio of cache-read to output coefficients, which the assumed bands do not pin down. Only measurement narrows it, as described in the local-LLM calibration section.

## Reading the result {#sec:reading}

The posterior mass is a statement about our *assumptions*. Narrowing the coefficient bands, not collecting more tokens, is what would add bits. The ledger therefore reports a large joules-per-bit figure without apology: energy was spent and the declared model leaves part of the decade question open.
