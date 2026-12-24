"""Ingest Claude Code session transcripts (``~/.claude/projects/**/*.jsonl``).

A single provider request is streamed as several transcript lines that share
``message.id``; summing lines would over-count. We keep one record per id,
taking the field-wise maximum of the usage seen (usage is cumulative within a
request). Sub-agent transcripts are included when passed as extra paths.
"""

from __future__ import annotations

import json
from collections.abc import Iterable
from datetime import datetime
from pathlib import Path

from energy_ledger.models import TokenUsage, UsageRecord


def _ts(s: str) -> float:
    return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()


def _usage(u: dict) -> TokenUsage:
    out = u.get("output_tokens", 0) or 0
    details = u.get("output_tokens_details")
    thinking = (details.get("thinking_tokens", 0) or 0) if isinstance(details, dict) else 0
    return TokenUsage(
        input=u.get("input_tokens", 0) or 0,
        cache_write=u.get("cache_creation_input_tokens", 0) or 0,
        cache_read=u.get("cache_read_input_tokens", 0) or 0,
        output=out,
        thinking=thinking,
    )


def _max(a: TokenUsage, b: TokenUsage) -> TokenUsage:
    return TokenUsage(
        *(
            max(x, y)
            for x, y in zip(
                (a.input, a.cache_write, a.cache_read, a.output, a.thinking),
                (b.input, b.cache_write, b.cache_read, b.output, b.thinking),
                strict=True,
            )
        )
    )


def parse_transcript(paths: Iterable[Path | str]) -> list[UsageRecord]:
    """Deduplicated usage records sorted by time. Unparseable lines are skipped, not guessed."""
    seen: dict[str, UsageRecord] = {}
    for path in paths:
        for line in Path(path).read_text().splitlines():
            try:
                d = json.loads(line)
                if not isinstance(d, dict):
                    continue
                msg = d.get("message")
                if not isinstance(msg, dict):
                    continue
                usage = msg.get("usage")
                if d.get("type") != "assistant" or not isinstance(usage, dict) or not msg.get("id"):
                    continue
                rec = UsageRecord(
                    message_id=msg["id"],
                    model=msg.get("model") or d.get("requestedModel") or "unknown",
                    timestamp=_ts(d["timestamp"]),
                    usage=_usage(usage),
                    session_id=d.get("sessionId", ""),
                    sidechain=bool(d.get("isSidechain")),
                    advisor_model=d.get("advisorModel") or "",
                    effort=d.get("effort") or "",
                )
            except (KeyError, TypeError, ValueError, json.JSONDecodeError):
                continue
            old = seen.get(rec.message_id)
            if old is None:
                seen[rec.message_id] = rec
            else:  # same request again: merge cumulative usage, keep earliest timestamp
                seen[rec.message_id] = UsageRecord(
                    rec.message_id,
                    rec.model,
                    min(old.timestamp, rec.timestamp),
                    _max(old.usage, rec.usage),
                    rec.session_id,
                    rec.sidechain,
                    rec.advisor_model,
                    rec.effort,
                )
    return sorted(seen.values(), key=lambda r: r.timestamp)


def find_session_transcripts(session_dir: Path | str) -> list[Path]:
    """All ``*.jsonl`` under a ``~/.claude/projects/<proj>`` dir (main + sub-agent files)."""
    return sorted(Path(session_dir).rglob("*.jsonl"))


def usage_to_json(records: list[UsageRecord]) -> str:
    """Prompt-free interchange of usage (safe to commit): ids, models, times, token counts only."""
    return json.dumps([r.to_dict() for r in records], indent=1, sort_keys=True)


def usage_from_json(text: str) -> list[UsageRecord]:
    return [UsageRecord(**{**d, "usage": TokenUsage(**d["usage"])}) for d in json.loads(text)]
