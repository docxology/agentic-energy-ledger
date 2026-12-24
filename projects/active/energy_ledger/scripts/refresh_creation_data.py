#!/usr/bin/env python3
"""Thin orchestrator: refresh the creation usage data from a Claude Code session so token amounts stay current.

Usage: refresh_creation_data.py --transcripts DIR [--new-step NAME] [--kind KIND]
Re-exports prompt-free usage (data/creation_usage.json). With --new-step, closes the current last step at the previous
final request and opens NAME; the last step always ends just after the final recorded request. Raw transcripts are
never copied.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))


def main(argv: list[str] | None = None) -> int:
    from energy_ledger.transcript import find_session_transcripts, parse_transcript, usage_to_json

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--transcripts", required=True)
    ap.add_argument("--new-step", help="open a new final step starting just after the current last request")
    ap.add_argument("--kind", default="software", choices=["planning", "software", "ops", "manuscript"])
    a = ap.parse_args(argv)
    p = Path(a.transcripts)
    recs = parse_transcript(find_session_transcripts(p) if p.is_dir() else [p])
    if not recs:
        print("no usage records found", file=sys.stderr)
        return 1
    (ROOT / "data" / "creation_usage.json").write_text(usage_to_json(recs))
    steps_path = ROOT / "data" / "creation_steps.json"
    spec = json.loads(steps_path.read_text())
    end = recs[-1].timestamp + 1.0
    if a.new_step:
        boundary = spec["steps"][-1]["end"]
        spec["steps"].append({"name": a.new_step, "kind": a.kind, "start": boundary, "end": end})
    else:
        spec["steps"][-1]["end"] = end
    steps_path.write_text(json.dumps(spec, indent=1))
    total = sum(r.usage.total for r in recs)
    print(f"{len(recs)} requests, {total:,} tokens; last step ends at {end:.0f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
