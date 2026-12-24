"""Manuscript variable generation from the experiment tree.

The paper is the living record: every run-derived manuscript number comes
from the tree store via :mod:`template_experiment_tree.report` — never
hand-typed. ``generate_variables`` is the canonical hydration entrypoint
invoked by ``scripts/z_generate_manuscript_variables.py``.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from template_experiment_tree.report import flatten_sections, render_variables
from template_experiment_tree.store import ExperimentStoreError, load_tree
from template_experiment_tree.tree import ExperimentTree

_SKIP_MANUSCRIPT_FILES = frozenset({"README.md", "AGENTS.md"})


class ManuscriptVariablesError(ValueError):
    """Raised when manuscript variables cannot be generated from tree state."""


def generate_variables(
    tree_store: Path | str,
    output_path: Path | str,
    *,
    require_answered: bool = False,
) -> dict[str, Any]:
    """Build manuscript variables from the tree store and write them as JSON.

    Args:
        tree_store: Path to ``experiment_tree.json``.
        output_path: Destination for ``manuscript_variables.json``.
        require_answered: When True, fail if the tree has no answered nodes
            (the strict default for publication runs).

    Returns:
        The generated variables mapping.
    """
    try:
        tree = load_tree(tree_store)
    except ExperimentStoreError as exc:
        raise ManuscriptVariablesError(str(exc)) from exc
    if require_answered and not tree.has_answered():
        raise ManuscriptVariablesError("tree has no answered nodes and require_answered=True")

    variables: dict[str, Any] = dict(render_variables(tree))
    variables["exp_sections"] = flatten_sections(tree)
    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(variables, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    return variables


def resolve_tokens(tokens: dict[str, Any], variables: dict[str, Any]) -> dict[str, Any]:
    """Resolve ``{{TOKEN}}`` placeholders, failing closed on unbacked tokens.

    Raises:
        ManuscriptVariablesError: If a token has no tree-derived backing.
    """
    from template_experiment_tree.report import resolve_token_map as _resolve

    try:
        resolved: dict[str, Any] = dict(_resolve(tokens, variables))
        return resolved
    except KeyError as exc:
        raise ManuscriptVariablesError(str(exc)) from exc


def write_resolved_manuscript_tree(
    project_root: Path | str,
    variables: Mapping[str, Any],
    *,
    source_dir: Path | str | None = None,
    target_dir: Path | str | None = None,
) -> list[Path]:
    """Resolve manuscript section tokens and write the hydrated sections.

    Reads ``manuscript/*.md`` (excluding documentation files) and writes the
    rendered sections to ``output/manuscript/``. Fails closed when any token
    has no tree-derived backing.

    Raises:
        ManuscriptVariablesError: If the manuscript directory is missing or a
            token cannot be resolved.
    """
    root = Path(project_root)
    source = Path(source_dir) if source_dir is not None else root / "manuscript"
    target = Path(target_dir) if target_dir is not None else root / "output" / "manuscript"
    if not source.is_dir():
        raise ManuscriptVariablesError(f"manuscript directory not found: {source}")
    tokens: dict[str, Any] = {}
    for path in sorted(source.glob("*.md")):
        if path.name in _SKIP_MANUSCRIPT_FILES:
            continue
        tokens[path.name] = path.read_text(encoding="utf-8")
    if not tokens:
        raise ManuscriptVariablesError(f"no manuscript sections found in {source}")
    resolved = resolve_tokens(tokens, dict(variables))
    target.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for name, text in resolved.items():
        destination = target / name
        destination.write_text(str(text), encoding="utf-8")
        written.append(destination)
    return written


def validate_tree(tree: ExperimentTree) -> None:
    """Re-run tree invariants (thin re-export for scripts)."""
    tree.validate()
