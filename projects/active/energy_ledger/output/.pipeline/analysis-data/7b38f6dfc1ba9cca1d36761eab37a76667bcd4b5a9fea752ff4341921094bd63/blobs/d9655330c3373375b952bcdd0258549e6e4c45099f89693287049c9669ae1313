# Results: the ledger accounts for its own creation {#sec:results}

**Question.** What was the total energy, in joules, of the agentic work that created this repository? **Hypotheses** are four decade bins of total joules (below 10 kJ, 10 to 100 kJ, 100 kJ to 1 MJ, above 1 MJ). **Prior** is uniform (2.00 bits).

## Tokens {#sec:res_tokens}

The creation session spanned 70 minutes and made 197 deduplicated requests across 16 attributed steps on `claude-sonnet-5-5`. Advisor models configured for the session: `claude-opus-5-5`; their tokens are not reported in the transcript usage and are **not counted**, so all totals are lower bounds.

| category | tokens | share of tokens | share of central energy |
|---|---:|---:|---:|
| uncached input | 400 | 0.0% | 0.0% |
| cache write | 457,782 | 1.0% | 5.0% |
| cache read | 45,304,886 | 98.6% | 50.0% |
| output (of which thinking: 54,450) | 203,938 | 0.4% | 45.0% |
| **all categories** | **45,967,006** | | |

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
| 16-manuscript-final-render | 43 | 89 | 53,347 | 8,250,288 | 25,190 | 165,872 | 17,976 to 1,695,547 |

: Tokens and energy by step. Step windows are assigned after the fact and are judgment calls.

## Energy {#sec:res_energy}

Under the assumed bands the interval total is 122,175 to 10,542,076 J, central 1,088,092 J (33.9 to 2,928 Wh, central 302 Wh). Monte-Carlo draws (20,000) give a 95% interval of 272,952 to 6,241,774 J with median 1,647,245 J. Local compute added 700 J (method: cpu-time-estimate), which is negligible beside the model-side estimate.

![Energy by step. Left: central estimate stacked by token category. Right: the assumed band on a log axis, central as a dot.](../figures/step_energy.png){#fig:step_energy width=100%}



## Clock time and resources {#sec:res_clock}

The session took **69.5 minutes** of wall-clock. At the default threshold 41.2 minutes (59%) were agent-active; the active fraction is 48% at the 60 s threshold and 67% at 300 s. Central energy over active time implies a mean power of 440 W, a model-implied figure.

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
| 16-manuscript-final-render | manuscript | 26.7 | 9.4 | 35% | 43 |

: Clock time per step. Active time uses the default idle threshold; the remainder of each step is unobserved or waiting.

| kind | wall min | active min | central kJ | share of kJ |
|--------------|---------:|-----------:|------------:|------------:|
| planning | 4.0 | 2.2 | 72 | 7% |
| software | 16.3 | 12.9 | 441 | 41% |
| ops | 9.6 | 5.8 | 161 | 15% |
| manuscript | 39.7 | 20.3 | 414 | 38% |

: Resources by kind of work.

![Resources by kind of work: wall-clock and active minutes, central energy, and model-implied mean power.](../figures/resources.png){#fig:resources width=100%}

**Cost of a manuscript.** Steps tagged manuscript took 39.7 minutes and 414 kJ (38% of the total). That is a lower bound for producing the manuscript, since it depends on the software, analysis and operations around it; the whole-project figures are the upper bound. The numbered sections hold 2,875 words of prose, so the whole project cost 378 kJ and 24.2 minutes per thousand words, or 15,989 tokens per word.

## Information {#sec:res_info}

Binning the Monte-Carlo draws gives the posterior in the posterior figure: 0.000 below 10 kJ, 0.000 for 10 to 100 kJ, 0.314 for 100 kJ to 1 MJ and 0.686 above 1 MJ. Entropy falls from 2.00 to 0.90 bits, a gain of **1.10 bits**. This gives **987,829 J per bit** (band 111,481 to 9,565,154), about 3.44e+26 times the Landauer floor.

![Left: Monte-Carlo distribution of total energy with decade edges, median and 95% interval. Right: prior and posterior belief over the energy decade.](../figures/posterior.png){#fig:posterior width=100%}

A secondary question asks whether output tokens account for more than half of the joules. Given the bands the probability is 0.36: cache reads are so numerous that the answer depends on the ratio of cache-read to output coefficients, which the assumed bands do not pin down. Only measurement narrows it, as described in the local-LLM calibration section.

## What the work is worth in bits {#sec:res_worth}

| id | question | basis | bins | bits |
|-----|--------------------------------------|------------------------|------:|-------:|
| Q1 | Total energy decade (J) | assumption-conditional | 4 | 1.10 |
| Q2 | Cache-read share of tokens | measured | 4 | 2.00 |
| Q3 | Session wall-clock | measured | 4 | 2.00 |
| Q4 | Agent-active fraction of wall-clock | assumption-conditional | 4 | 1.08 |

: Questions scored in bits. Measured questions use the log score; conditional ones use entropy reduction.

![Bits per question against each question's ceiling. Measured and assumption-conditional bits are separate classes.](../figures/portfolio.png){#fig:portfolio width=90%}

The nominal total is 6.2 bits, 4.0 measured and 2.2 conditional, an upper bound. Against it the session cost 175,955 J per nominal bit, or 5.7 bits per megajoule, 0.09 bits per minute and 2.2 bits per thousand words. These rates compare designs of the same ledger, not research projects: the measured questions are near the ceiling by construction, so the informative number is the one about the physical quantity, 1.10 bits about energy.

**Which measurement is worth most.** Learning `sonnet/cache_read` exactly adds an expected 0.27 bits about the energy decade, `sonnet/output` adds 0.15, and all other coefficients together 0.01. A local calibration should therefore target those two coefficients first.

![Expected bits added by learning each coefficient exactly.](../figures/voi.png){#fig:voi width=75%}

## Reading the result {#sec:reading}

The posterior mass is a statement about our *assumptions*. Narrowing the coefficient bands, not collecting more tokens, is what would add bits. The ledger therefore reports a large joules-per-bit figure without apology: energy was spent and the declared model leaves part of the decade question open.
