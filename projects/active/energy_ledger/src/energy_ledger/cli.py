"""CLI: ``python -m energy_ledger {question,begin,end,run,belief,resolve,verify,report}``."""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

from energy_ledger.accounting import build_report, render_markdown, report_json, validate_semantics
from energy_ledger.energy import EnergyModel
from energy_ledger.information import Belief
from energy_ledger.models import Step
from energy_ledger.steps import run_step
from energy_ledger.store import Ledger, LedgerError
from energy_ledger.transcript import (
    deduplicate_usage,
    find_session_transcripts,
    parse_transcript,
    usage_from_json,
    usage_to_json,
)


def _open_file(led: Ledger) -> Path:
    return Path(led.path.with_suffix(".open.json"))


def _cmd_question(a: argparse.Namespace, led: Ledger) -> int:
    hyps = [h.strip() for h in a.hypotheses.split(",") if h.strip()]
    if not hyps:
        raise ValueError("question requires at least one hypothesis")
    prior = Belief.of(json.loads(a.prior)) if a.prior else Belief.uniform(hyps)
    if set(prior.p) != set(hyps):
        raise ValueError("question prior keys must match the declared hypotheses")
    led.append("question", {"text": a.text, "hypotheses": hyps, "prior": dict(prior.p)})
    print(f"question recorded: {len(hyps)} hypotheses, prior entropy {prior.entropy_bits:.3f} bits")
    return 0


def _cmd_begin(a: argparse.Namespace, led: Ledger) -> int:
    f = _open_file(led)
    payload = json.dumps({"name": a.name, "start": time.time()})
    with led.exclusive():
        f.parent.mkdir(parents=True, exist_ok=True)
        tmp = f.with_name(f.name + ".tmp")
        tmp.write_text(payload)
        tmp.replace(f)
    return 0


def _cmd_end(a: argparse.Namespace, led: Ledger) -> int:
    f = _open_file(led)
    with led.exclusive():
        if not f.exists():
            print("no open step", file=sys.stderr)
            return 2
        o = json.loads(f.read_text())
    # Only remove the open-step marker after the append succeeded, so an append failure never loses the step.
    led.append("step", Step(o["name"], o["start"], time.time(), command="(agent session)").__dict__)
    with led.exclusive():
        f.unlink(missing_ok=True)
    return 0


def _cmd_run(a: argparse.Namespace, led: Ledger) -> int:
    cmd = list(a.cmd)
    if cmd and cmd[0] == "--":
        cmd = cmd[1:]
    if not cmd:
        raise ValueError("run requires a command after '--'")
    step = run_step(led, a.name, cmd, a.watts_per_cpu_second)
    print(f"step {a.name}: {step.local_joules:,.1f} J local ({step.local_method}), exit {step.exit_code}")
    return step.exit_code or 0


def _cmd_export_usage(a: argparse.Namespace, led: Ledger) -> int:
    recs = parse_transcript(_expand(a.transcripts))
    Path(a.out).write_text(usage_to_json(recs))
    print(f"exported {len(recs)} deduplicated requests -> {a.out}")
    return 0


def _cmd_belief(a: argparse.Namespace, led: Ledger) -> int:
    after = Belief.of(json.loads(a.after))
    events = led.events()
    question_indices = [i for i, e in enumerate(events) if e["kind"] == "question"]
    if not question_indices:
        raise ValueError("record a question before recording a belief")
    q_idx = question_indices[-1]
    q_data = events[q_idx]["data"]
    if set(after.p) != set(q_data["prior"]):
        raise ValueError(
            f"belief hypotheses {sorted(after.p)} do not match the active question {sorted(q_data['prior'])}"
        )
    prev = [e for i, e in enumerate(events) if i > q_idx and e["kind"] == "belief"]
    before = prev[-1]["data"]["after"] if prev else q_data["prior"]
    led.append("belief", {"step": a.step, "before": before, "after": dict(after.p), "note": a.note})
    return 0


def _cmd_resolve(a: argparse.Namespace, led: Ledger) -> int:
    events = led.events()
    questions = [e for e in events if e["kind"] == "question"]
    if questions:
        prior = Belief.of(questions[-1]["data"]["prior"])
        if a.truth not in prior.p:
            raise ValueError(f"resolution truth {a.truth!r} does not match the active question hypotheses")
    led.append("resolution", {"truth": a.truth, "note": a.note})
    return 0


def _cmd_verify(a: argparse.Namespace, led: Ledger) -> int:
    led.verify()
    validate_semantics(led)
    print(f"ledger OK ({len(led.events())} events)")
    return 0


def _expand(transcripts: list[str]) -> list[Path]:
    paths: list[Path] = []
    for t in transcripts:
        p = Path(t)
        paths += find_session_transcripts(p) if p.is_dir() else [p]
    return paths


def _cmd_report(a: argparse.Namespace, led: Ledger) -> int:
    usages = [usage for path in a.usage_json for usage in usage_from_json(Path(path).read_text())]
    # Transcript metadata takes precedence when a request also appears in an export.
    usages.extend(parse_transcript(_expand(a.transcripts)))
    model = EnergyModel.from_dict(json.loads(Path(a.energy_model).read_text())) if a.energy_model else EnergyModel()
    rep = build_report(led, deduplicate_usage(usages), model)
    text = report_json(rep) if a.format == "json" else render_markdown(rep)
    if a.out:
        Path(a.out).write_text(text)
    else:
        print(text)
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="energy-ledger", description=__doc__)
    p.add_argument("--ledger", default="output/ledger/ledger.jsonl")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("question")
    s.add_argument("--text", required=True)  # noqa: E702
    s.add_argument("--hypotheses", required=True, help="comma-separated")
    s.add_argument("--prior")  # noqa: E702
    s.set_defaults(fn=_cmd_question)
    s = sub.add_parser("begin")
    s.add_argument("name")
    s.set_defaults(fn=_cmd_begin)  # noqa: E702
    s = sub.add_parser("end")
    s.set_defaults(fn=_cmd_end)  # noqa: E702
    s = sub.add_parser("run", help="run a command as a metered step")
    s.add_argument("--name", required=True)  # noqa: E702
    s.add_argument("--watts-per-cpu-second", type=float, default=15.0)
    s.add_argument("cmd", nargs=argparse.REMAINDER)
    s.set_defaults(fn=_cmd_run)  # noqa: E702
    s = sub.add_parser("belief")
    s.add_argument("--step", required=True)  # noqa: E702
    s.add_argument("--after", required=True, help='JSON {"hyp": prob}')
    s.add_argument("--note", default="")  # noqa: E702
    s.set_defaults(fn=_cmd_belief)
    s = sub.add_parser("resolve")
    s.add_argument("--truth", required=True)
    s.add_argument("--note", default="")  # noqa: E702
    s.set_defaults(fn=_cmd_resolve)
    sub.add_parser("verify").set_defaults(fn=_cmd_verify)
    s = sub.add_parser("export-usage", help="write deduplicated usage JSON (no prompt content)")
    s.add_argument("--transcripts", nargs="+", required=True)
    s.add_argument("--out", required=True)
    s.set_defaults(fn=_cmd_export_usage)
    s = sub.add_parser("report")
    s.add_argument("--usage-json", nargs="*", default=[], help="usage files from export-usage")
    s.add_argument("--transcripts", nargs="*", default=[])  # noqa: E702
    s.add_argument("--energy-model", help="JSON file overriding default coefficients")
    s.add_argument("--format", choices=("md", "json"), default="md")
    s.add_argument("--out")  # noqa: E702
    s.set_defaults(fn=_cmd_report)
    return p


def main(argv: list[str] | None = None) -> int:
    a = build_parser().parse_args(argv)
    try:
        return int(a.fn(a, Ledger(a.ledger)))
    except (LedgerError, ValueError, TypeError, KeyError, IndexError, OSError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
