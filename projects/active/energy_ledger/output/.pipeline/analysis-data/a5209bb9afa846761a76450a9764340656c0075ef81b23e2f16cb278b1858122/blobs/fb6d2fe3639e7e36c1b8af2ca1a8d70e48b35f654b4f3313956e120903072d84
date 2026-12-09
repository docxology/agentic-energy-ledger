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

Total joules (model plus local) divided by bits gained gives joules per bit. Erasing one bit at temperature $T$ costs at least $k_B T \ln 2$ [@landauer1961irreversibility; @berut2012experimental], {{LANDAUER_J}} J at 300 K. We report the ratio of observed joules per bit to that floor to make the gap visible; it is a scale reference, not a claim that inference operates near it.

## Integrity {#sec:integrity}

Ledger events are JSON lines, each carrying the SHA-256 of its predecessor and its own body. Verification and reporting refuse an edited, reordered or inserted event. This is tamper-evidence, not proof that what was logged is true.
