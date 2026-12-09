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
