# Abstract {#sec:abstract}

Agentic research consumes tokens, tokens consume electricity, and the point of research is to remove uncertainty about a question. We describe a ledger that joins these three quantities per step: provider-reported tokens by model (input, cache-write, cache-read, output), energy in joules with explicit low/central/high uncertainty bands, and bits of uncertainty reduced about a stated question, scored both by entropy reduction and, when ground truth exists, by a proper log score [@good1952rational; @gneiting2007strictly]. The ledger reports joules per bit and its ratio to the Landauer limit $k_B T \ln 2$ [@landauer1961irreversibility].

The first measurement is the ledger's own creation. 116 model requests on `claude-sonnet-5-5` used 231 uncached input, 255,585 cache-write, 25,665,585 cache-read and 126,140 output tokens. Under assumed per-token energy bands this is 641,421 J (178 Wh) central, with a band of 72,672 to 6,125,662 J. Asked "what was the total energy of creating this repository?" over four decade-wide bins (prior 2.00 bits), the propagated belief has entropy 1.01 bits, a gain of 0.99 bits, or about 649,624 J per bit.

Because providers publish no per-token energy, the ledger also measures local open-weights inference through the Ollama API with idle-baseline subtraction and a regression for prefill and decode joules per token. That calibration protocol is implemented and tested against a real loopback server but **has not yet been run on physical hardware**; every energy figure here is therefore conditional on assumed coefficients.

**Keywords:** energy accounting; large language models; agentic workflows; information gain; Landauer limit
