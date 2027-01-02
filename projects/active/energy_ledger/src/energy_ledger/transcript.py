"""Ingest Claude Code session transcripts (``~/.claude/projects/**/*.jsonl``).

A single provider request is streamed as several transcript lines that share
``message.id``; summing lines would over-count. We keep one record per id,
taking the field-wise maximum of the usage seen (usage is cumulative within a
request). Sub-agent transcripts are included when passed as extra paths.
"""

from __future__ import annotations

import json
from collections.abc import Iterable, Iterator, Mapping
from dataclasses import replace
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


def _transcript_records(paths: Iterable[Path | str]) -> Iterator[UsageRecord]:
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
                if d.get("type") != "assistant" or not isinstance(usage, dict):
                    continue
                message_id = msg.get("id")
                timestamp = d.get("timestamp")
                if not isinstance(message_id, str) or not message_id or not isinstance(timestamp, str):
                    continue
                rec = UsageRecord(
                    message_id=message_id,
                    model=msg.get("model") or d.get("requestedModel") or "unknown",
                    timestamp=_ts(timestamp),
                    usage=_usage(usage),
                    session_id=d.get("sessionId", ""),
                    sidechain=bool(d.get("isSidechain")),
                    advisor_model=d.get("advisorModel") or "",
                    effort=d.get("effort") or "",
                )
            except (KeyError, TypeError, ValueError, json.JSONDecodeError):
                continue
            yield rec


def deduplicate_usage(records: Iterable[UsageRecord]) -> list[UsageRecord]:
    """Merge cumulative usage for each message ID and sort by earliest time."""
    seen: dict[str, UsageRecord] = {}
    unidentified: list[UsageRecord] = []
    for record in records:
        key = record.message_id
        if not key:
            unidentified.append(record)
            continue
        old = seen.get(key)
        if old is not None:
            record = replace(
                record,
                timestamp=min(old.timestamp, record.timestamp),
                usage=_max(old.usage, record.usage),
            )
        seen[key] = record
    return sorted([*seen.values(), *unidentified], key=lambda record: record.timestamp)


def parse_transcript(paths: Iterable[Path | str]) -> list[UsageRecord]:
    """Deduplicated usage records sorted by time. Unparseable lines are skipped, not guessed."""
    return deduplicate_usage(_transcript_records(paths))


def find_session_transcripts(session_dir: Path | str) -> list[Path]:
    """All ``*.jsonl`` under a ``~/.claude/projects/<proj>`` dir (main + sub-agent files)."""
    return sorted(Path(session_dir).rglob("*.jsonl"))


def usage_to_json(records: list[UsageRecord]) -> str:
    """Prompt-free interchange of usage (safe to commit): ids, models, times, token counts only."""
    return json.dumps([r.to_dict() for r in records], indent=1, sort_keys=True)


def usage_from_json(text: str) -> list[UsageRecord]:
    try:
        payload = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"usage JSON is not valid: {exc}") from exc
    if not isinstance(payload, list):
        raise ValueError("usage JSON must be a list of records")
    record_fields = set(UsageRecord.__dataclass_fields__)
    token_fields = set(TokenUsage.__dataclass_fields__)
    records: list[UsageRecord] = []
    for i, d in enumerate(payload):
        if not isinstance(d, Mapping):
            raise ValueError(f"usage record {i} must be a mapping")
        unknown = set(d) - record_fields
        if unknown:
            raise ValueError(f"usage record {i} has unknown fields: {sorted(unknown)}")
        missing = {"message_id", "model", "timestamp", "usage"} - set(d)
        if missing:
            raise ValueError(f"usage record {i} is missing required fields: {sorted(missing)}")
        usage = d["usage"]
        if not isinstance(usage, Mapping):
            raise ValueError(f"usage record {i} must have a mapping 'usage'")
        unknown_usage = set(usage) - token_fields
        if unknown_usage:
            raise ValueError(f"usage record {i} has unknown usage fields: {sorted(unknown_usage)}")
        for k, v in usage.items():
            if isinstance(v, bool) or not isinstance(v, int) or v < 0:
                raise ValueError(f"usage record {i} field {k!r} must be a non-negative integer")
        if not isinstance(d["message_id"], str):
            raise ValueError(f"usage record {i} 'message_id' must be a string")
        if not isinstance(d["model"], str):
            raise ValueError(f"usage record {i} 'model' must be a string")
        if isinstance(d["timestamp"], bool) or not isinstance(d["timestamp"], int | float):
            raise ValueError(f"usage record {i} 'timestamp' must be a number")
        records.append(UsageRecord(**{**d, "usage": TokenUsage(**usage)}))
    return records
