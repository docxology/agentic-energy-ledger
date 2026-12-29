# Ledger interfaces

The [project source](../../projects/active/energy_ledger/src/energy_ledger/__init__.py)
lists the public Python exports. The [CLI parser](../../projects/active/energy_ledger/src/energy_ledger/cli.py)
defines the command names, arguments, and output options. Use the
[project guide](../../projects/active/energy_ledger/README.md) for setup.

| Boundary | Contract |
| --- | --- |
| Transcript input | `parse_transcript` reads captured provider messages. `usage_to_json` and `usage_from_json` move usage-only data across the raw-transcript boundary. |
| Ledger and steps | `Ledger`, `Step`, and `run_step` support local record persistence and step attribution. The step runner can execute a caller-selected command. |
| Energy and evidence | `EnergyModel`, `Band`, and `LocalMeter` distinguish coefficient assumptions and local measurement. `Belief`, `entropy_reduction`, and `log_score_gain` are question-specific information diagnostics. |
| Reporting | `build_report` combines ledger inputs into a `Report`. `render_markdown` and `report_json` expose report representations. |

`EnergyModel.from_dict` matches tier substrings without regard to case, in
configuration order. Tier names must be nonempty strings and unique after
lowercasing. Unknown models still receive the widest fallback band.

`build_report` keeps one row per step. For repeated names, it first matches
the belief timestamp to a half-open step window `[start, end)`. Overlaps
prefer the latest start, then the last recorded occurrence. After a step
ends, the most recent completed matching step already recorded at the belief
event receives the update. Ties in end time follow ledger order. A missing
`before` uses the previous belief for the active question, or its prior on
the first update. These per-step bits describe changes in entropy. Use the
log-score gain when a resolution is available.

Keep raw transcripts out of public artifacts. Consult the
[project instructions](../../projects/active/energy_ledger/AGENTS.md) before
changing record contracts or interpreting measurements.
