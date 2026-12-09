#!/usr/bin/env python3
"""Thin orchestrator (run on YOUR hardware): measure joules/token of a local Ollama model.

Example (wall meter that prints watts):
  uv run python scripts/calibrate_local_llm.py --model gemma3:4b --power-cmd "kasa --host 192.168.1.20 --json emeter"
Example (NVIDIA GPU board only):  --nvidia
Writes data/local_calibration/<model>.json (measurements + fit). Not run in the sandbox that built this repo.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))


def main(argv: list[str] | None = None) -> int:
    from energy_ledger import (
        CommandSource,
        NvidiaSmiSource,
        OllamaClient,
        fit_per_token,
        measure_idle_watts,
        run_design,
    )

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True)
    ap.add_argument("--url", default="http://127.0.0.1:11434")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--power-cmd", help="command printing instantaneous watts (wall meter / smart plug)")
    g.add_argument("--nvidia", action="store_true", help="nvidia-smi GPU board power (excludes host)")
    ap.add_argument("--idle-seconds", type=float, default=60.0)
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--out", default=str(ROOT / "data" / "local_calibration"))
    a = ap.parse_args(argv)
    src = CommandSource(a.power_cmd) if a.power_cmd else NvidiaSmiSource()
    client = OllamaClient(a.url)
    idle = measure_idle_watts(src, a.idle_seconds)
    ms = run_design(client, a.model, src, idle, repeats=a.repeats)
    fit = fit_per_token(ms)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{a.model.replace(':', '_').replace('/', '_')}.json").write_text(
        json.dumps({"idle_watts": idle, "fit": asdict(fit), "measurements": [asdict(m) for m in ms]}, indent=1)
    )
    print(
        f"{a.model}: prefill {fit.prefill.central:.4g} J/tok [{fit.prefill.low:.4g},{fit.prefill.high:.4g}], "
        f"decode {fit.decode.central:.4g} J/tok [{fit.decode.low:.4g},{fit.decode.high:.4g}], R2={fit.r2:.3f}, n={fit.n}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
