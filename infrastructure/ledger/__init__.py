"""Agentic energy & information ledger.

Counts provider-reported tokens per model per research step, converts them to
joules with explicit uncertainty bands (plus measured local compute), and
measures bits of uncertainty reduced about a stated question.

Quick start::

    from infrastructure.ledger import Ledger, EnergyModel, parse_transcript, build_report
"""

from __future__ import annotations

from infrastructure.ledger.accounting import Report, build_report, render_markdown, report_json
from infrastructure.ledger.energy import Band, EnergyModel, landauer_joules_per_bit
from infrastructure.ledger.information import Belief, entropy_reduction, log_score_gain
from infrastructure.ledger.models import Step, TokenUsage, UsageRecord
from infrastructure.ledger.power import LocalEnergy, LocalMeter
from infrastructure.ledger.store import Ledger, LedgerError
from infrastructure.ledger.steps import run_step
from infrastructure.ledger.transcript import (
    find_session_transcripts,
    parse_transcript,
    usage_from_json,
    usage_to_json,
)
from infrastructure.ledger.uncertainty import probability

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
