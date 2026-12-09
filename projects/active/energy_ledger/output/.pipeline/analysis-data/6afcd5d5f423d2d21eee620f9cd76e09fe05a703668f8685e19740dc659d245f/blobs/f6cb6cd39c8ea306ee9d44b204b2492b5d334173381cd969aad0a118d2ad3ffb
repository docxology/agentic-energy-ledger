# Abstract {#sec:abstract}

Agentic research consumes tokens, tokens consume electricity, and the point of research is to remove uncertainty about a question. We describe a ledger that joins these three quantities per step: provider-reported tokens by model (input, cache-write, cache-read, output), energy in joules with explicit low/central/high uncertainty bands, and bits of uncertainty reduced about a stated question, scored both by entropy reduction and, when ground truth exists, by a proper log score [@good1952rational; @gneiting2007strictly]. The ledger reports joules per bit and its ratio to the Landauer limit $k_B T \ln 2$ [@landauer1961irreversibility].

The first measurement is the ledger's own creation. 168 model requests on `claude-sonnet-5-5` used 338 uncached input, 426,923 cache-write, 39,493,394 cache-read and 191,138 output tokens. Under assumed per-token energy bands this is 983,923 J (273 Wh) central, with a band of 111,218 to 9,431,971 J. Asked "what was the total energy of creating this repository?" over four decade-wide bins (prior 2.00 bits), the propagated belief has entropy 0.93 bits, a gain of 1.07 bits, or about 921,812 J per bit.

Clock time is recorded alongside order and progress: the session took 47.4 minutes of wall-clock, 36.2 of them agent-active (77%), for 168 requests, about 348 kJ and 16.7 minutes per thousand words of manuscript prose. Scoring four questions the work answered gives a nominal 6.1 bits (4.0 from measured quantities, 2.1 conditional on assumptions), an upper bound because the questions are correlated and their priors were set after the fact.

Because providers publish no per-token energy, the ledger also measures local open-weights inference through the Ollama API with idle-baseline subtraction and a regression for prefill and decode joules per token. That calibration protocol is implemented and tested against a real loopback server but **has not yet been run on physical hardware**; every energy figure here is therefore conditional on assumed coefficients.

**Keywords:** energy accounting; large language models; agentic workflows; information gain; Landauer limit
