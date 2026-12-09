![Cover. Title and author block, headline numbers from the run (requests, tokens, central energy, wall-clock, bits gained), and three summaries: clock time by kind of work, token share versus energy share by category, and the belief over the total-energy decade.](../figures/cover.png){#fig:cover width=100%}

# Abstract {#sec:abstract}

Agentic research consumes tokens, tokens consume electricity, and the point of research is to remove uncertainty about a question. We describe a ledger that joins these three quantities per step: provider-reported tokens by model (input, cache-write, cache-read, output), energy in joules with explicit low/central/high uncertainty bands, and bits of uncertainty reduced about a stated question, scored both by entropy reduction and, when ground truth exists, by a proper log score [@good1952rational; @gneiting2007strictly]. The ledger reports joules per bit and its ratio to the Landauer limit $k_B T \ln 2$ [@landauer1961irreversibility].

The first measurement is the ledger's own creation. 201 model requests on `claude-sonnet-5-5` used 409 uncached input, 465,286 cache-write, 46,173,698 cache-read and 210,037 output tokens. Under assumed per-token energy bands this is 1,114,057 J (309 Wh) central, with a band of 125,226 to 10,775,152 J. Asked "what was the total energy of creating this repository?" over four decade-wide bins (prior 2.00 bits), the propagated belief has entropy 0.89 bits, a gain of 1.11 bits, or about 1,002,612 J per bit.

Clock time is recorded alongside order and progress: the session took 73.3 minutes of wall-clock, 42.7 of them agent-active (58%), for 201 requests, about 361 kJ and 23.7 minutes per thousand words of manuscript prose. Scoring four questions the work answered gives a nominal 6.2 bits (4.0 from measured quantities, 2.2 conditional on assumptions), an upper bound because the questions are correlated and their priors were set after the fact.

Because providers publish no per-token energy, the ledger also measures local open-weights inference through the Ollama API with idle-baseline subtraction and a regression for prefill and decode joules per token. That calibration protocol is implemented and tested against a real loopback server but **has not yet been run on physical hardware**; every energy figure here is therefore conditional on assumed coefficients.

**Keywords:** energy accounting; large language models; agentic workflows; information gain; Landauer limit
