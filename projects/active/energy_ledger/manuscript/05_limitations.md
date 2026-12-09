# Limitations and threats to validity {#sec:limits}

- **Assumed coefficients.** Every hosted-model energy figure rests on declared bands, not vendor data. The posterior over energy decades is conditional on them.
- **Lower bound on tokens.** Advisor-model tokens and any provider-side hidden computation are not in the transcript usage. Steps outside the transcript (human time, other tools) are not counted.
- **System boundary.** Datacenter energy is modelled at the IT boundary times a PUE band; embodied energy of hardware, networking, cooling of user devices and the user's own client are excluded.
- **Step attribution.** Step windows for the creation were assigned after the fact from timestamps and the work phase, not recorded live; boundaries are judgment calls.
- **No ground truth.** Without a resolution, only entropy reduction is available, and it is gameable. We state the bits as conditional, not as knowledge about the physical world.
- **Prior arbitrariness.** The decade bins and uniform prior are a modelling choice; another binning gives a different bit count.
- **Local calibration unexecuted.** See the verification subsection of the calibration section.
- **Single run.** One creation session is one sample; nothing here generalises across projects.
- **Idle threshold.** Active versus waiting time depends on a declared threshold; results are shown at three. Unobserved time inside a step is neither active nor waiting.
- **Post-hoc priors and correlated questions.** Priors for the portfolio were declared after the session and the four outcomes are correlated, so the nominal bit sum is an upper bound and not an amount of knowledge.
- **Manuscript cost bounds.** Steps tagged manuscript give a lower bound on manuscript cost; the whole project is the upper bound. Tags are judgment calls.
- **Clock times.** Timestamps come from request records; tool run time between requests is inferred from gaps, not measured.
