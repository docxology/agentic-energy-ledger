"""Exercise the stage CLI against an isolated, real provenance store."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/pipeline/stage_09_provenance_record.py"


def run_stage(root: Path, *flags: str, code: int = 0) -> None:
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--project", "demo", "--stage", "demo", *flags],
        cwd=root,
        timeout=30,
        capture_output=True,
        text=True,
    )
    assert result.returncode == code, result.stdout + result.stderr
    assert "Traceback" not in result.stderr


@pytest.fixture
def project(tmp_path: Path) -> Path:
    directory = tmp_path / "projects" / "demo"
    directory.mkdir(parents=True)
    (directory / "input.txt").write_text("input", encoding="utf-8")
    (directory / "output.txt").write_text("output", encoding="utf-8")
    return directory


def test_stage_records_both_directions(tmp_path: Path, project: Path) -> None:
    run_stage(tmp_path, "--inputs", "in*.txt", "--outputs", "out*.txt")
    graph = json.loads((project / ".provenance/graph.json").read_text(encoding="utf-8"))
    nodes = {n["node_id"]: n.get("path") or n["kind"] for n in graph["nodes"]}
    edges = {(nodes[e["from_id"]], e["relation"], nodes[e["to_id"]]) for e in graph["edges"]}
    assert edges == {
        ("input.txt", "depends_on", "run"),
        ("run", "produced_by", "output.txt"),
    }


def test_recursive_globs_are_relative_sorted_and_idempotent(tmp_path: Path, project: Path) -> None:
    sub = project / "more files"
    sub.mkdir()
    (sub / "input.txt").write_bytes(b"nested")
    (sub / ".ignored.txt").write_bytes(b"hidden")
    flags = ("--inputs", "**/**/in[pu]*.txt", "--outputs", "out?ut.txt")
    run_stage(tmp_path, *flags)
    graph = project / ".provenance/graph.json"
    original = graph.read_bytes()
    run_stage(tmp_path, *flags)
    assert graph.read_bytes() == original
    data = json.loads(original)
    assert [(n["path"], n["size_bytes"]) for n in data["nodes"] if n["kind"] == "artifact"] == [
        ("input.txt", 5),
        ("more files/input.txt", 6),
        ("output.txt", 6),
    ]
    assert len(data["edges"]) == 3


@pytest.mark.parametrize("flag", ["--inputs", "--outputs"])
def test_custom_graph_never_records_itself(tmp_path: Path, project: Path, flag: str) -> None:
    run_stage(tmp_path, "--store-path", "graph.json")
    graph = project / "graph.json"
    (project / "alias.json").hardlink_to(graph)
    run_stage(tmp_path, "--store-path", "graph.json", flag, "*.json")
    data = json.loads(graph.read_bytes())
    assert [n["kind"] for n in data["nodes"]] == ["run"]
    assert data["edges"] == []


@pytest.mark.parametrize(
    "flags",
    [
        ("--inputs", "../outside.txt"),
        ("--inputs", "input.txt", "--outputs", "../outside.txt"),
        ("--outputs", "/absolute"),
        ("--inputs", ""),
        ("--outputs", "C:/other"),
        ("--outputs", "nested\\name"),
        ("--store-path", ".."),
        ("--inputs", "input.txt", "--outputs", "*.txt"),
    ],
)
def test_bad_arguments_do_not_create_a_graph(tmp_path: Path, project: Path, flags: tuple[str, ...]) -> None:
    run_stage(tmp_path, *flags, code=1)
    assert not (project / ".provenance").exists()


@pytest.mark.parametrize("flag", ["--inputs", "--outputs", "--store-path"])
def test_directory_links_are_rejected_before_writes(tmp_path: Path, project: Path, flag: str) -> None:
    other = project / "other"
    other.mkdir()
    (other / "result.txt").write_bytes(b"internal")
    (project / "linked").symlink_to(other, target_is_directory=True)
    run_stage(tmp_path, flag, "linked/result.txt", code=1)
    assert not (project / ".provenance").exists()
    assert (other / "result.txt").read_bytes() == b"internal"


def test_recursive_match_prunes_links_and_rejects_linked_files(tmp_path: Path, project: Path) -> None:
    outside = tmp_path / "other"
    outside.mkdir()
    (outside / "foreign.txt").write_bytes(b"external")
    (project / "external").symlink_to(outside, target_is_directory=True)
    (project / "loop").symlink_to(project, target_is_directory=True)
    run_stage(tmp_path, "--inputs", "**/*.txt")
    graph = project / ".provenance/graph.json"
    original = graph.read_bytes()
    assert {n["path"] for n in json.loads(original)["nodes"] if "path" in n} == {"input.txt", "output.txt"}
    (project / "linked.txt").symlink_to(project / "output.txt")
    run_stage(tmp_path, "--label", "new run", "--inputs", "input.txt", "--outputs", "linked.txt", code=1)
    assert graph.read_bytes() == original


def test_configured_store_and_graceful_skip(tmp_path: Path, project: Path) -> None:
    config = project / "manuscript/config.yaml"
    config.parent.mkdir()
    config.write_text("provenance:\n  auto_record: false\n", encoding="utf-8")
    run_stage(tmp_path, code=2)
    assert not (project / ".provenance").exists()
    config.write_text("provenance:\n  store_path: results/graph.json\n", encoding="utf-8")
    run_stage(tmp_path, "--outputs", "results/*.json")
    run_stage(tmp_path, "--inputs", "results/*.json")
    data = json.loads((project / "results/graph.json").read_text(encoding="utf-8"))
    assert len(data["nodes"]) == 1
    assert data["edges"] == []


def test_reused_run_cannot_consume_its_own_output(tmp_path: Path, project: Path) -> None:
    run_stage(tmp_path, "--outputs", "output.txt")
    graph = project / ".provenance/graph.json"
    original = graph.read_bytes()
    run_stage(tmp_path, "--inputs", "output.txt", code=1)
    assert graph.read_bytes() == original
    run_stage(tmp_path, "--label", "another run", "--inputs", "output.txt")
    assert len(json.loads(graph.read_bytes())["edges"]) == 2


def test_managed_project_link_preserves_relative_paths(tmp_path: Path, project: Path) -> None:
    directory = project.rename(tmp_path / "managed")
    project.symlink_to(directory, target_is_directory=True)
    run_stage(tmp_path, "--inputs", "./input.txt")
    graph = json.loads((directory / ".provenance/graph.json").read_bytes())
    assert [n["path"] for n in graph["nodes"] if "path" in n] == ["input.txt"]
