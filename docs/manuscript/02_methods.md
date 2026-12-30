# From usage records to an estimate

The analysis reads the frozen usage export, the step windows and local
computation estimates from the project’s data directory. It records the
question and initial probabilities, appends the steps in order and associates
the final belief update with the last step. If an existing ledger disagrees
with that sequence, the analysis stops before replacing the historical record.

The step report groups the recorded token counts by model and usage category.
The energy calculation weights those categories separately and adds the local
contribution. Its low, central and high estimates reflect the declared
assumptions. A seeded sampling run propagates coefficient uncertainty into
probabilities for the energy ranges.

To reproduce the calculation, run the analysis stage described in
`docs/verification.md`. Compare the generated step report and posterior with
the saved copies under the Ledger project’s `output/data/` directory.
