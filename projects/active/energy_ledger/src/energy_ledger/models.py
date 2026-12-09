"""Typed records for the agentic energy/information ledger."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

TOKEN_CATEGORIES = ("input", "cache_write", "cache_read", "output")


@dataclass(frozen=True)
class TokenUsage:
    """Provider-reported token counts for one model request."""

    input: int = 0
    cache_write: int = 0
    cache_read: int = 0
    output: int = 0
    thinking: int = 0  # subset of ``output`` when the provider reports it

    def __add__(self, other: TokenUsage) -> TokenUsage:
        return TokenUsage(
            self.input + other.input,
            self.cache_write + other.cache_write,
            self.cache_read + other.cache_read,
            self.output + other.output,
            self.thinking + other.thinking,
        )

    @property
    def total(self) -> int:
        return self.input + self.cache_write + self.cache_read + self.output

    def by_category(self) -> dict[str, int]:
        return {c: getattr(self, c) for c in TOKEN_CATEGORIES}

    def to_dict(self) -> dict[str, int]:
        return asdict(self)


@dataclass(frozen=True)
class UsageRecord:
    """One deduplicated model request (one provider message id)."""

    message_id: str
    model: str
    timestamp: float  # unix seconds, UTC
    usage: TokenUsage
    session_id: str = ""
    sidechain: bool = False  # sub-agent request
    advisor_model: str = ""
    effort: str = ""

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["usage"] = self.usage.to_dict()
        return d


@dataclass(frozen=True)
class Step:
    """A named half-open time window ``[start, end)`` of the research process."""

    name: str
    start: float
    end: float
    local_joules: float = 0.0
    local_method: str = ""
    command: str = ""
    exit_code: int | None = None

    @property
    def seconds(self) -> float:
        return max(0.0, self.end - self.start)


@dataclass
class StepTotals:
    """Per-step aggregate used by reports."""

    name: str
    seconds: float = 0.0
    requests: int = 0
    tokens: dict[str, TokenUsage] = field(default_factory=dict)  # model -> usage
    joules_low: float = 0.0
    joules_central: float = 0.0
    joules_high: float = 0.0
    local_joules: float = 0.0
    bits_gained: float | None = None
