"""Confine Stage 09 artifact discovery to a resolved project directory."""

from __future__ import annotations

from fnmatch import fnmatchcase
from graphlib import CycleError, TopologicalSorter
from pathlib import Path, PurePosixPath, PureWindowsPath
from stat import S_ISDIR, S_ISLNK, S_ISREG

from infrastructure.provenance.models import ArtifactNode, Edge, RunNode


def _parts(value: str, label: str) -> tuple[str, ...]:
    if not isinstance(value, str) or not value.strip() or "\x00" in value or "\\" in value:
        raise ValueError(f"{label} must be a nonempty relative POSIX path")
    path = PurePosixPath(value)
    if path.is_absolute() or not path.parts or any(part == ".." or PureWindowsPath(part).drive for part in path.parts):
        raise ValueError(f"{label} must remain inside the project root")
    return path.parts


def project_file(root: Path, value: str, *, label: str) -> Path:
    """Check each component before descending, including an existing leaf."""
    item = root
    for part in _parts(value, label):
        item = item / part
        if item.is_symlink() or item.is_junction():
            raise ValueError(f"{label} may not contain links: {item}")
    if item.exists() and not item.is_file():
        raise ValueError(f"{label} must name a regular file")
    return item


def _collect(root: Path, pattern: tuple[str, ...], store: Path) -> dict[str, ArtifactNode]:
    """Expand relative glob segments without ever walking through a directory link."""
    artifacts: dict[str, ArtifactNode] = {}
    if not pattern:
        return artifacts
    pending = [(root, pattern)]
    seen: set[tuple[Path, tuple[str, ...]]] = set()
    while pending:
        directory, parts = pending.pop()
        if (directory, parts) in seen:
            continue
        seen.add((directory, parts))
        part, rest = parts[0], parts[1:]
        recursive = part == "**"
        if recursive and rest:
            pending.append((directory, rest))  # ** may match no directories.
        for path in directory.iterdir():
            if path.name.startswith(".") and not part.startswith("."):
                continue
            if not fnmatchcase(path.name, part):
                continue
            status = path.stat(follow_symlinks=False)
            if S_ISLNK(status.st_mode) or path.is_junction():
                if recursive and rest:
                    continue  # Never descend. A link selected by the suffix still fails.
                raise ValueError(f"Cannot record linked path: {path}")
            if S_ISDIR(status.st_mode):
                if recursive or rest:
                    pending.append((path, parts if recursive else rest))
            elif not rest and S_ISREG(status.st_mode):
                if path == store or (store.exists() and path.samefile(store)):
                    continue
                name = path.relative_to(root).as_posix()
                artifacts[name] = ArtifactNode.create(label=path.name, path=name, size_bytes=status.st_size)
    return artifacts


def stage_artifacts(
    root: Path, store: Path, inputs: str | None, outputs: str | None
) -> tuple[list[ArtifactNode], list[ArtifactNode]]:
    """Validate both patterns and snapshot matches before the first store write."""
    input_parts = _parts(inputs, "inputs") if inputs is not None else ()
    output_parts = _parts(outputs, "outputs") if outputs is not None else ()
    consumed = _collect(root, input_parts, store)
    produced = _collect(root, output_parts, store)
    return [consumed[k] for k in sorted(consumed)], [produced[k] for k in sorted(produced)]


def validate_stage_edges(
    existing: list[Edge], run: RunNode, inputs: list[ArtifactNode], outputs: list[ArtifactNode]
) -> None:
    """Reused run and artifact IDs may close a cycle, even across invocations."""
    graph: TopologicalSorter[str] = TopologicalSorter()
    for edge in existing:
        graph.add(edge.to_id, edge.from_id)
    for node in inputs:
        graph.add(run.node_id, node.node_id)
    for node in outputs:
        graph.add(node.node_id, run.node_id)
    try:
        graph.prepare()
    except CycleError as exc:
        raise ValueError("Provenance graph would contain a cycle") from exc
