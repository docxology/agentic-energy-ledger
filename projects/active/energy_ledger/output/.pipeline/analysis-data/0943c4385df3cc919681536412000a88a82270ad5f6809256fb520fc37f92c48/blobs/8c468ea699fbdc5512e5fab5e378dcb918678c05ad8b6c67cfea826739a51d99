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

Total joules (model plus local) divided by bits gained gives joules per bit. Erasing one bit at temperature $T$ costs at least $k_B T \ln 2$ [@landauer1961irreversibility; @berut2012experimental], {{LANDAUER_J}} J at 300 K. We report the ratio of observed joules per bit to that floor to make the gap visible; it is a scale reference, not a claim that inference operates near it.

## Integrity {#sec:integrity}

Ledger events are JSON lines, each carrying the SHA-256 of its predecessor and its own body. Verification and reporting refuse an edited, reordered or inserted event. This is tamper-evidence, not proof that what was logged is true.
