"""Agentic energy & information ledger.

Counts provider-reported tokens per model per research step, converts them to
joules with explicit uncertainty bands (plus measured local compute), and
measures bits of uncertainty reduced about a stated question.

Quick start::

    from energy_ledger import Ledger, EnergyModel, parse_transcript, build_report
"""

from __future__ import annotations

from energy_ledger.accounting import Report, build_report, render_markdown, report_json
from energy_ledger.energy import Band, EnergyModel, landauer_joules_per_bit
from energy_ledger.information import Belief, entropy_reduction, log_score_gain
from energy_ledger.models import Step, TokenUsage, UsageRecord
from energy_ledger.calibration import Fit, anchor_hosted, calibrated_model, fit_per_token, to_coefficients
from energy_ledger.localllm import Measurement, OllamaClient, measure_generation, run_design
from energy_ledger.power import (
    CommandSource,
    ConstantSource,
    LocalEnergy,
    LocalMeter,
    NvidiaSmiSource,
    PowerSampler,
    RaplSource,
    measure_idle_watts,
)
from energy_ledger.store import Ledger, LedgerError
from energy_ledger.steps import run_step
from energy_ledger.transcript import (
    find_session_transcripts,
    parse_transcript,
    usage_from_json,
    usage_to_json,
)
from energy_ledger.uncertainty import binned_posterior, probability, sample_total_joules

__all__ = [
    "Band",
    "Belief",
    "EnergyModel",
    "Ledger",
    "LedgerError",
    "LocalEnergy",
    "LocalMeter",
    "Report",
    "Step",
    "TokenUsage",
    "UsageRecord",
    "build_report",
    "entropy_reduction",
    "find_session_transcripts",
    "landauer_joules_per_bit",
    "log_score_gain",
    "parse_transcript",
    "probability",
    "render_markdown",
    "report_json",
    "run_step",
    "usage_from_json",
    "usage_to_json",
]
