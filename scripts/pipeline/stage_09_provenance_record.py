#!/usr/bin/env python3
"""Provenance Record stage orchestrator (opt-in via [provenance] tag).

Thin dispatcher that records pipeline stage artifacts as provenance nodes
in the content-addressed provenance DAG.

Usage::

    uv run python scripts/pipeline/stage_09_provenance_record.py --project <name> --stage "Connector Search"

Exit codes:
    0: Provenance recording completed successfully.
    1: An unrecoverable error occurred.
    2: Graceful skip — provenance not configured or project not found.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from scripts import ensure_repo_root_on_path  # noqa: E402

ensure_repo_root_on_path()

from infrastructure.core.logging.utils import get_logger, log_header, log_success  # noqa: E402
from infrastructure.core.project_paths import resolve_project_root, validate_project_name  # noqa: E402
from infrastructure.provenance import (  # noqa: E402
    Provenance,
    RunNode,
    EdgeRelation,
)
from infrastructure.provenance.artifacts import project_file, stage_artifacts, validate_stage_edges  # noqa: E402

logger = get_logger(__name__)


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Provenance Record Stage")
    parser.add_argument("--project", default="project", help="Project name in projects/")
    parser.add_argument("--stage", required=True, help="Pipeline stage name")
    parser.add_argument("--label", default=None, help="Human label for the run node")
    parser.add_argument("--inputs", default=None, help="Glob pattern for input files")
    parser.add_argument("--outputs", default=None, help="Glob pattern for output files")
    parser.add_argument("--store-path", default=None, help="Provenance store path")
    args = parser.parse_args()

    log_header(f"STAGE 09: Provenance Record (Project: {args.project})", logger)

    # Resolve project dir without allowing a project argument to escape the
    # managed project roots.
    try:
        validate_project_name(args.project)
        project_dir = resolve_project_root(Path.cwd(), args.project)
    except ValueError as exc:
        logger.error("Invalid project path: %s", exc)
        return 2
    if not project_dir.is_dir():
        logger.warning(f"Project directory not found: {project_dir}")
        return 2

    # Load config
    try:
        config_path = project_file(project_dir, "manuscript/config.yaml", label="config")
    except (OSError, ValueError) as exc:
        logger.error("Invalid provenance configuration path: %s", exc)
        return 1
    store_path = args.store_path
    auto_record = True

    if config_path.exists():
        import yaml

        try:
            cfg = yaml.safe_load(config_path.read_text()) or {}
            pc = cfg.get("provenance", {})
            if not pc.get("enabled", True):
                logger.info("Provenance not enabled in config — skipping")
                return 2
            auto_record = pc.get("auto_record", True)
            if store_path is None:
                configured_store = pc.get("store_path", ".provenance/graph.json")
                if not isinstance(configured_store, str):
                    raise ValueError("provenance.store_path must be a relative string")
                store_path = configured_store
        except Exception as exc:
            logger.error(f"Failed to load config: {exc}")
            return 1

    if not auto_record:
        logger.info("auto_record is disabled — skipping")
        return 2

    if store_path is None:
        store_path = ".provenance/graph.json"

    try:
        graph = project_file(project_dir, store_path, label="store path")
        inputs, outputs = stage_artifacts(project_dir, graph, args.inputs, args.outputs)
    except (OSError, ValueError) as exc:
        logger.error("Invalid provenance paths: %s", exc)
        return 1

    run = RunNode.create(
        label=args.label or f"Pipeline: {args.stage}",
        command=args.stage,
        metadata={"project": args.project},
    )
    store = Provenance.with_path(graph.parent, filename=graph.name)
    try:
        validate_stage_edges(store.query(), run, inputs, outputs)
    except ValueError as exc:
        logger.error("Invalid provenance edges: %s", exc)
        return 1

    store.record(run)
    logger.info(f"Recorded run node: {run.node_id}")

    for artifact in inputs:
        store.record(artifact)
        store.link(artifact.node_id, run.node_id, EdgeRelation.depends_on)
    for artifact in outputs:
        store.record(artifact)
        store.link(run.node_id, artifact.node_id, EdgeRelation.produced_by)
        logger.info(f"  Produced: {artifact.label} ({artifact.node_id})")

    log_success(f"Provenance recorded for stage: {args.stage}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
