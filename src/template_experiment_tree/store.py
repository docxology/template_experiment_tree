"""JSON persistence for the experiment tree.

The canonical store location is ``output/data/experiment_tree.json``; the
store format is a plain, deterministic, human-reviewable JSON document.
"""

from __future__ import annotations

import json
import os
import stat
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any, Union

from template_experiment_tree.tree import ExperimentNode, ExperimentTree, NodeStatus

SCHEMA_VERSION = "experiment-tree-v1"

PathLike = Union[str, Path]


class ExperimentStoreError(ValueError):
    """Raised when the on-disk tree store cannot be read or trusted."""


def _node_to_dict(node: ExperimentNode) -> dict[str, Any]:
    return {
        "node_id": node.node_id,
        "title": node.title,
        "parent_id": node.parent_id,
        "status": node.status.value,
        "run_command": node.run_command,
        "answer": node.answer,
        "outcome": node.outcome,
        "round_number": node.round_number,
        "notes": list(node.notes),
    }


def tree_to_payload(tree: ExperimentTree) -> dict[str, Any]:
    """Serialize a tree to the canonical JSON payload shape."""
    return {
        "schema_version": SCHEMA_VERSION,
        "nodes": [_node_to_dict(node) for node in tree.nodes()],
    }


def _parse_status(raw: dict[str, Any], node_id: str) -> NodeStatus:
    raw_status = raw.get("status", NodeStatus.PROVISIONAL.value)
    valid = {status.value for status in NodeStatus}
    if not isinstance(raw_status, str) or raw_status not in valid:
        raise ExperimentStoreError(f"node {node_id!r}: unknown status {raw_status!r}")
    return NodeStatus(raw_status)


def _parse_notes(raw: dict[str, Any], node_id: str) -> tuple[str, ...]:
    raw_notes = raw.get("notes", ())
    if not isinstance(raw_notes, (list, tuple)):
        raise ExperimentStoreError(f"node {node_id!r}: notes must be a list")
    for item in raw_notes:
        if not isinstance(item, str):
            raise ExperimentStoreError(f"node {node_id!r}: notes entries must be strings")
    return tuple(raw_notes)


def _require_string(raw: dict[str, Any], key: str, node_id: str) -> str:
    value = raw.get(key)
    if not isinstance(value, str):
        raise ExperimentStoreError(f"node {node_id!r}: {key} must be a string")
    return value


def _parse_round_number(raw: dict[str, Any], node_id: str) -> int:
    value = raw.get("round_number", 1)
    if isinstance(value, bool) or not isinstance(value, int):
        raise ExperimentStoreError(
            f"malformed node record for {node_id!r}: round_number must be an integer"
        )
    return value


def _parse_parent_id(raw: dict[str, Any], node_id: str) -> str | None:
    value = raw.get("parent_id")
    if value is not None and not isinstance(value, str):
        raise ExperimentStoreError(f"node {node_id!r}: parent_id must be a string or null")
    return value


def tree_from_payload(payload: Any) -> ExperimentTree:
    """Rebuild a tree from a payload, re-checking every invariant."""
    if not isinstance(payload, dict):
        raise ExperimentStoreError("tree payload must be a JSON object")
    version = payload.get("schema_version")
    if version != SCHEMA_VERSION:
        raise ExperimentStoreError(f"unsupported schema_version: {version!r}")
    raw_nodes = payload.get("nodes")
    if not isinstance(raw_nodes, list) or not raw_nodes:
        raise ExperimentStoreError("tree payload must contain a non-empty nodes list")
    tree = ExperimentTree()
    statuses: dict[str, NodeStatus] = {}
    for raw in raw_nodes:
        if not isinstance(raw, dict):
            raise ExperimentStoreError("each node record must be an object")
        raw_id = raw.get("node_id")
        node_id = raw_id if isinstance(raw_id, str) else repr(raw_id)
        try:
            status = _parse_status(raw, node_id)
            node = tree.add_node(
                node_id=_require_string(raw, "node_id", node_id),
                title=_require_string(raw, "title", node_id),
                run_command=_require_string(raw, "run_command", node_id),
                parent_id=_parse_parent_id(raw, node_id),
                round_number=_parse_round_number(raw, node_id),
                notes=_parse_notes(raw, node_id),
            )
            if status is NodeStatus.FROZEN:
                tree.freeze_node(node.node_id)
            if status is not NodeStatus.ANSWERED and (
                raw.get("answer") is not None or raw.get("outcome") is not None
            ):
                raise ExperimentStoreError(
                    f"node {node.node_id!r}: answer/outcome are only valid on answered nodes"
                )
        except ExperimentStoreError:
            raise
        except KeyError as exc:
            raise ExperimentStoreError(f"malformed node record for {node_id!r}: missing {exc}") from exc
        except (TypeError, ValueError) as exc:
            raise ExperimentStoreError(f"malformed node record for {node_id!r}: {exc}") from exc
        statuses[node.node_id] = status
    # Answers and outcomes are restored through the public mutation API so
    # every status invariant is re-checked on load.
    for raw in raw_nodes:
        if statuses[str(raw.get("node_id", ""))] is NodeStatus.ANSWERED:
            node_id = str(raw["node_id"])
            try:
                raw_answer = raw.get("answer")
                raw_outcome = raw.get("outcome")
                if not isinstance(raw_answer, str) or not isinstance(raw_outcome, str):
                    raise ExperimentStoreError(
                        f"malformed answered node {node_id!r}: answer and outcome must be strings"
                    )
                tree.record_answer(node_id, raw_answer, raw_outcome)
            except ExperimentStoreError:
                raise
            except (KeyError, TypeError, ValueError) as exc:
                raise ExperimentStoreError(f"malformed answered node {node_id!r}: {exc}") from exc
    try:
        tree.validate()
    except ValueError as exc:
        raise ExperimentStoreError(f"invalid tree payload: {exc}") from exc
    return tree


def save_tree(tree: ExperimentTree, path: PathLike) -> Path:
    """Atomically replace the store with deterministic JSON and return its path."""
    target = Path(path)
    payload = tree_to_payload(tree)
    if not payload["nodes"]:
        raise ExperimentStoreError("tree payload must contain a non-empty nodes list")
    text = json.dumps(payload, indent=2, sort_keys=False) + "\n"
    target.parent.mkdir(parents=True, exist_ok=True)
    destination = target.resolve()
    try:
        mode = stat.S_IMODE(destination.stat().st_mode)
    except FileNotFoundError:
        mode = None

    with TemporaryDirectory(prefix=".experiment-tree-", dir=destination.parent) as directory:
        staged = Path(directory) / "tree.json"
        with staged.open("w", encoding="utf-8") as stream:
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        if mode is not None:
            staged.chmod(mode)
        staged.replace(destination)
    return target


def load_tree(path: PathLike) -> ExperimentTree:
    """Load and validate a tree from a JSON file."""
    source = Path(path)
    if not source.is_file():
        raise ExperimentStoreError(f"tree store not found: {source}")
    try:
        payload = json.loads(source.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ExperimentStoreError(f"tree store is not valid JSON: {exc}") from exc
    except UnicodeDecodeError as exc:
        raise ExperimentStoreError(f"tree store is not valid UTF-8: {exc}") from exc
    except OSError as exc:
        raise ExperimentStoreError(f"tree store could not be read: {exc}") from exc
    return tree_from_payload(payload)


def default_store_path(project_root: PathLike) -> Path:
    """Canonical store path ``output/data/experiment_tree.json`` under a project root."""
    return Path(project_root) / "output" / "data" / "experiment_tree.json"
