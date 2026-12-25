"""Append-only, hash-chained JSONL ledger (tamper-evident, git-diffable)."""

from __future__ import annotations

import fcntl
import hashlib
import json
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

GENESIS = "0" * 64
KINDS = ("question", "step", "belief", "resolution")


class LedgerError(ValueError):
    pass


def _digest(prev: str, body: dict[str, Any]) -> str:
    blob = json.dumps(body, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256((prev + blob).encode()).hexdigest()


class Ledger:
    def __init__(self, path: Path | str) -> None:
        self.path = Path(path)

    def events(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text().splitlines() if line.strip()]

    def _lock_path(self) -> Path:
        return self.path.with_name(self.path.name + ".lock")

    @contextmanager
    def exclusive(self) -> Iterator[None]:
        """Serialize filesystem work that must be coordinated with ledger appends."""
        with self._exclusive():
            yield

    @contextmanager
    def _exclusive(self) -> Iterator[None]:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._lock_path().open("a+") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)

    def append(self, kind: str, data: dict[str, Any], ts: float | None = None) -> dict[str, Any]:
        if kind not in KINDS:
            raise LedgerError(f"unknown event kind: {kind}")
        with self._exclusive():
            evs = self.events()
            body = {"seq": len(evs), "ts": ts if ts is not None else time.time(), "kind": kind, "data": data}
            prev = evs[-1]["hash"] if evs else GENESIS
            ev = {**body, "prev": prev, "hash": _digest(prev, body)}
            with self.path.open("a") as fh:
                fh.write(json.dumps(ev, sort_keys=True) + "\n")
        return ev

    def verify(self) -> None:
        """Raise ``LedgerError`` at the first broken, malformed or out-of-order event."""
        prev = GENESIS
        if not self.path.exists():
            return
        lines = [line for line in self.path.read_text().splitlines() if line.strip()]
        for i, line in enumerate(lines):
            try:
                ev = json.loads(line)
            except json.JSONDecodeError as exc:
                raise LedgerError(f"ledger event {i} is malformed: {exc}") from exc
            if not isinstance(ev, dict):
                raise LedgerError(f"ledger event {i} is malformed: expected a JSON object")
            try:
                body = {k: ev[k] for k in ("seq", "ts", "kind", "data")}
                if ev["seq"] != i or ev["prev"] != prev or ev["hash"] != _digest(prev, body):
                    raise LedgerError(f"ledger chain broken at seq {i}")
            except (KeyError, TypeError) as exc:
                raise LedgerError(f"ledger event {i} is malformed: {exc}") from exc
            prev = ev["hash"]

    def of_kind(self, kind: str) -> list[dict[str, Any]]:
        return [e for e in self.events() if e["kind"] == kind]
