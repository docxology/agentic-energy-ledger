# Local-LLM calibration protocol {#sec:local}

Hosted-model energy is unpublished, but a local open-weights model can be metered. The `energy_ledger` package implements the following protocol against the Ollama HTTP API [@ollama_api].

1. **Exact tokens.** `/api/generate` with `stream: false` returns `prompt_eval_count` and `eval_count`; tokens are read back, never estimated from word counts.
2. **Meter.** Choose the best available rung: an external wall meter or smart plug via a command that prints watts (system boundary, preferred); NVIDIA board power via `nvidia-smi` (GPU only); RAPL (CPU package only). Power is integrated by trapezoid-rule sampling in a thread, closing the final partial interval.
3. **Idle baseline.** Measure mean idle watts for a fixed interval and subtract it over each run's wall time, so only the *marginal* energy of inference is attributed.
4. **Warm start.** Run one unmetered generation so model load is outside the measured region.
5. **Design.** A full factorial over prompt length and output length with repeats decorrelates prefill from decode.
6. **Fit.** Ordinary least squares $J_{\mathrm{net}} = a\, n_{\mathrm{prompt}} + b\, n_{\mathrm{out}} + c$ with 95% bootstrap intervals gives prefill $a$, decode $b$ and per-request overhead $c$. Rank-deficient designs are rejected.
7. **Use.** `calibrated_model` gives that local model *measured* coefficients while other tiers keep their assumed bands. Cache-read is not observable through Ollama and is set as an explicit assumed ratio of prefill. `anchor_hosted` is an opt-in, explicitly assumed transfer to a hosted tier through a declared scale band; it is never applied by default.

## What was verified, and what was not {#sec:verified}

The tests run a real loopback server speaking the Ollama protocol whose work takes wall time proportional to token counts, with a real power source that reports load watts while busy. The fit recovers the known per-token joules within tolerance, decode exceeds prefill, and invalid designs are refused. This verifies the **estimator**. It does **not** verify any physical model: no Ollama server, GPU or power meter was available where this repository was built, and RAPL was absent. No measured joules-per-token figure from real hardware appears in this paper. Running `scripts/calibrate_local_llm.py` on the user's machine produces one.

## Transfer limits {#sec:transfer}

Even a good local measurement bounds hosted energy only through assumptions about parameter count, batching, quantisation and hardware. We therefore treat local calibration as (i) exact for the local model on that machine, (ii) informative about the *shape* (decode over prefill, cache-read over prefill), and (iii) an anchor for hosted models only with a declared scale band.
