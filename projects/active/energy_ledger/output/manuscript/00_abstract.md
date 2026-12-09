![Cover. Title and author block, headline numbers from the run (requests, tokens, central energy, wall-clock, bits gained), and three summaries: clock time by kind of work, token share versus energy share by category, and the belief over the total-energy decade.](../figures/cover.png){#fig:cover width=100%}

# Abstract {#sec:abstract}

Agentic research consumes tokens, tokens consume electricity, and the point of research is to remove uncertainty about a question. We describe a ledger that joins these three quantities per step: provider-reported tokens by model (input, cache-write, cache-read, output), energy in joules with explicit low/central/high uncertainty bands, and bits of uncertainty reduced about a stated question, scored both by entropy reduction and, when ground truth exists, by a proper log score [@good1952rational; @gneiting2007strictly]. The ledger reports joules per bit and its ratio to the Landauer limit $k_B T \ln 2$ [@landauer1961irreversibility].

The first measurement is the ledger's own creation. 213 model requests on `claude-sonnet-5-5` used 436 uncached input, 485,125 cache-write, 48,920,486 cache-read and 220,517 output tokens. Under assumed per-token energy bands this is 1,174,554 J (326 Wh) central, with a band of 131,924 to 11,374,169 J. Asked "what was the total energy of creating this repository?" over four decade-wide bins (prior 2.00 bits), the propagated belief has entropy 0.86 bits, a gain of 1.14 bits, or about 1,035,057 J per bit.

Clock time is recorded alongside order and progress: the session took 136.2 minutes of wall-clock, 43.7 of them agent-active (32%), for 213 requests, about 380 kJ and 44.1 minutes per thousand words of manuscript prose. Scoring four questions the work answered gives a nominal 7.1 bits (4.0 from measured quantities, 3.1 conditional on assumptions), an upper bound because the questions are correlated and their priors were set after the fact.

Because providers publish no per-token energy, the ledger also measures local open-weights inference through the Ollama API with idle-baseline subtraction and a regression for prefill and decode joules per token. That calibration protocol is implemented and tested against a real loopback server but **has not yet been run on physical hardware**; every energy figure here is therefore conditional on assumed coefficients.

**Keywords:** energy accounting; large language models; agentic workflows; information gain; Landauer limit
