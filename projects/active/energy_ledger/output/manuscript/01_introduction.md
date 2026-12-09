# Introduction {#sec:introduction}

Two bodies of work rarely meet. Energy studies of machine learning estimate the cost of training and serving models [@strubell2019energy; @patterson2021carbon; @luccioni2023estimating]. Research methodology asks how much a piece of work taught us. An agentic research project spends both: tokens and watts on one side, answers on the other. We ask a single accounting question of any such project: *how many joules did it take to remove how many bits of uncertainty about what?*

## Contributions {#sec:contributions}

1. **A per-step ledger** of exact provider-reported tokens by model, attributed to named time windows, stored as an append-only hash-chained file.
2. **An energy model with honest uncertainty**: joules per token as low/central/high bands with correlated Monte-Carlo propagation, plus a datacenter overhead (PUE) band. All defaults are labelled assumptions.
3. **An information measure** tied to a stated question: entropy reduction as a running estimate and a proper log score on resolution.
4. **A local-LLM calibration path** that turns a local model's wall-measured energy into measured prefill and decode joules per token with bootstrap intervals.
5. **A first measurement**: the ledger accounts for its own creation (the Results section).

## What this paper does not claim {#sec:noclaims}

It does not claim to know the energy per token of any hosted model. It does not claim that the bits gained about the creation-energy question mean the underlying energy is now known; they measure how far the *declared assumptions* concentrate belief. It does not claim the local calibration has been executed on hardware (the local-LLM calibration section).

The software lives in this repository's `src/energy_ledger/`. It is built and rendered with the conventions of the research-project template [@friedman2026template]; no part of the method was added to that template.
