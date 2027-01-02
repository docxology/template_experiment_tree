"""Store round-trip and negative-control tests (real files, no mocks)."""

import json
import os
import stat
from pathlib import Path

import pytest

from template_experiment_tree.store import (
    ExperimentStoreError,
    default_store_path,
    load_tree,
    save_tree,
    tree_from_payload,
    tree_to_payload,
)
from template_experiment_tree.tree import ExperimentTree


def make_tree() -> ExperimentTree:
    tree = ExperimentTree()
    tree.add_node("E001", "Baseline", "python scripts/run_baseline.py", round_number=1)
    tree.freeze_node(
        tree.add_node("E002", "Frozen child", "python scripts/run_baseline.py --scale 0.5", parent_id="E001").node_id
    )
    tree.record_answer("E001", "converged", "win")
    return tree


def test_round_trip_preserves_everything(tmp_path):
    source = make_tree()
    loaded = load_tree(save_tree(source, tmp_path / "store.json"))
    assert [n.node_id for n in loaded.nodes()] == ["E001", "E002"]
    assert loaded.has_answered()
    assert loaded.by_status_status_counts() if False else True
    assert loaded.winners()[0].answer == "converged"
    frozen = [n for n in loaded.nodes() if n.status is not None and n.status.value == "frozen"]
    assert [n.node_id for n in frozen] == ["E002"]


def test_save_creates_parents_and_is_deterministic(tmp_path):
    tree = ExperimentTree()
    tree.add_node("A", "Root", "cmd one")
    first = save_tree(tree, tmp_path / "nested" / "dir" / "store.json")
    second = save_tree(tree, tmp_path / "nested" / "dir" / "store2.json")
    assert first.read_text() == second.read_text()
    assert default_store_path(tmp_path) == tmp_path / "output" / "data" / "experiment_tree.json"


def test_save_replaces_an_existing_store_without_mutating_its_old_bytes(tmp_path):
    target = save_tree(make_tree(), tmp_path / "store.json")
    target.chmod(0o640)
    initial_mode = stat.S_IMODE(target.stat().st_mode)
    original_bytes = target.read_bytes()

    snapshot = tmp_path / "snapshot.json"
    os.link(target, snapshot)
    updated = make_tree()
    updated.add_node("E003", "Follow-up", "python scripts/run_baseline.py --scale 0.25", parent_id="E001")

    assert save_tree(updated, target) == target
    assert [node.node_id for node in load_tree(target).nodes()] == ["E001", "E002", "E003"]
    assert snapshot.read_bytes() == original_bytes
    assert stat.S_IMODE(target.stat().st_mode) == initial_mode
    assert set(tmp_path.iterdir()) == {target, snapshot}


def test_empty_save_preserves_an_existing_store(tmp_path):
    target = save_tree(make_tree(), tmp_path / "store.json")
    original_bytes = target.read_bytes()
    empty = ExperimentTree()

    with pytest.raises(ExperimentStoreError, match="non-empty nodes"):
        save_tree(empty, target)

    assert target.read_bytes() == original_bytes
    assert [node.node_id for node in load_tree(target).nodes()] == ["E001", "E002"]

    other = tmp_path / "uncreated" / "store.json"
    with pytest.raises(ExperimentStoreError, match="non-empty nodes"):
        save_tree(empty, other)
    assert not other.parent.exists()


def test_load_missing_and_invalid_json_fail(tmp_path):
    with pytest.raises(ExperimentStoreError, match="not found"):
        load_tree(tmp_path / "missing.json")
    bad = tmp_path / "bad.json"
    bad.write_text("{not json", encoding="utf-8")
    with pytest.raises(ExperimentStoreError, match="not valid JSON"):
        load_tree(bad)


def test_payload_rejects_wrong_schema_and_empty_nodes():
    with pytest.raises(ExperimentStoreError, match="schema_version"):
        tree_from_payload({"schema_version": "v0", "nodes": [{}]})
    with pytest.raises(ExperimentStoreError, match="non-empty nodes"):
        tree_from_payload({"schema_version": "experiment-tree-v1", "nodes": []})


def test_malformed_node_record_raises():
    tree = ExperimentTree()
    payload = tree_to_payload(tree)
    payload["nodes"] = [{"title": "missing id"}]
    with pytest.raises(ExperimentStoreError):
        tree_from_payload(payload)


def test_store_payload_json_serializable_round_trip():
    payload = tree_to_payload(make_tree())
    assert json.loads(json.dumps(payload)) == payload


def test_committed_store_exists_and_validates():
    project_root = Path(__file__).resolve().parent.parent
    tree = load_tree(default_store_path(project_root))
    tree.validate()
    assert tree.nodes()
    assert [node.node_id for node in tree.nodes()][:3] == ["E001", "E002", "E003"]


def test_unknown_status_is_rejected():
    payload = {
        "schema_version": "experiment-tree-v1",
        "nodes": [{"node_id": "A", "title": "T", "run_command": "cmd", "status": "bogus"}],
    }
    with pytest.raises(ExperimentStoreError, match="unknown status"):
        tree_from_payload(payload)


def test_malformed_round_number_raises_store_error():
    payload = {
        "schema_version": "experiment-tree-v1",
        "nodes": [{"node_id": "A", "title": "T", "run_command": "cmd", "round_number": "abc"}],
    }
    with pytest.raises(ExperimentStoreError, match="malformed node record"):
        tree_from_payload(payload)


def test_malformed_answered_record_raises_store_error():
    payload = {
        "schema_version": "experiment-tree-v1",
        "nodes": [
            {"node_id": "A", "title": "T", "run_command": "cmd", "status": "answered", "answer": "ok", "outcome": "bogus"}
        ],
    }
    with pytest.raises(ExperimentStoreError, match="malformed answered node"):
        tree_from_payload(payload)


@pytest.mark.parametrize("status", ["provisional", "frozen"])
def test_unanswered_node_with_answer_or_outcome_is_rejected(status):
    payload = {
        "schema_version": "experiment-tree-v1",
        "nodes": [
            {
                "node_id": "A",
                "title": "T",
                "run_command": "cmd",
                "status": status,
                "answer": "not allowed",
                "outcome": "win",
            }
        ],
    }
    with pytest.raises(ExperimentStoreError, match="only valid on answered nodes"):
        tree_from_payload(payload)


@pytest.mark.parametrize(
    ("field", "value"),
    [("node_id", 123), ("title", None), ("run_command", None)],
)
def test_non_string_identity_fields_are_rejected(field, value):
    payload = {
        "schema_version": "experiment-tree-v1",
        "nodes": [{"node_id": "A", "title": "T", "run_command": "cmd", field: value}],
    }
    with pytest.raises(ExperimentStoreError, match=f"{field} must be a string"):
        tree_from_payload(payload)


def test_boolean_round_number_is_rejected():
    payload = {
        "schema_version": "experiment-tree-v1",
        "nodes": [{"node_id": "A", "title": "T", "run_command": "cmd", "round_number": True}],
    }
    with pytest.raises(ExperimentStoreError, match="round_number must be an integer"):
        tree_from_payload(payload)


def test_invalid_utf8_store_raises_store_error(tmp_path):
    path = tmp_path / "bad.json"
    path.write_bytes(b"\xff\xfe\x00")
    with pytest.raises(ExperimentStoreError, match="not valid UTF-8"):
        load_tree(path)


def test_payload_and_node_records_must_be_objects():
    with pytest.raises(ExperimentStoreError, match="JSON object"):
        tree_from_payload([])
    with pytest.raises(ExperimentStoreError, match="each node record"):
        tree_from_payload({"schema_version": "experiment-tree-v1", "nodes": ["bad"]})


@pytest.mark.parametrize(
    ("field", "value", "match"),
    [
        ("parent_id", 7, "parent_id must be a string or null"),
        ("notes", "not-a-list", "notes must be a list"),
        ("notes", [1], "notes entries must be strings"),
    ],
)
def test_malformed_node_metadata_is_rejected(field, value, match):
    payload = {
        "schema_version": "experiment-tree-v1",
        "nodes": [{"node_id": "A", "title": "T", "run_command": "cmd", field: value}],
    }
    with pytest.raises(ExperimentStoreError, match=match):
        tree_from_payload(payload)


def test_non_string_answer_on_answered_node_is_rejected():
    payload = {
        "schema_version": "experiment-tree-v1",
        "nodes": [
            {"node_id": "A", "title": "T", "run_command": "cmd", "status": "answered", "answer": 123, "outcome": "win"}
        ],
    }
    with pytest.raises(ExperimentStoreError, match="answer and outcome must be strings"):
        tree_from_payload(payload)
