"""Manuscript variable generation tests (strict + negative controls)."""

import json

import pytest

from template_experiment_tree.manuscript_variables import (
    ManuscriptVariablesError,
    generate_variables,
    resolve_tokens,
    write_resolved_manuscript_tree,
)
from template_experiment_tree.store import save_tree
from template_experiment_tree.tree import ExperimentTree


def make_store(tmp_path):
    tree = ExperimentTree()
    tree.add_node("E001", "Baseline", "python scripts/run_baseline.py", round_number=1)
    tree.record_answer("E001", "converged", "win")
    store = tmp_path / "tree.json"
    save_tree(tree, store)
    return store


def test_generate_variables_writes_json(tmp_path):
    out = tmp_path / "vars" / "manuscript_variables.json"
    variables = generate_variables(make_store(tmp_path), out)
    assert out.is_file()
    on_disk = json.loads(out.read_text())
    assert on_disk["exp_wins"] == 1
    assert "results" in variables["exp_sections"]


def test_require_answered_fail_closed(tmp_path):
    tree = ExperimentTree()
    tree.add_node("P", "Planned", "cmd planned")
    store = save_tree(tree, tmp_path / "empty.json")
    with pytest.raises(ManuscriptVariablesError, match="no answered nodes"):
        generate_variables(store, tmp_path / "v.json", require_answered=True)


def test_missing_store_fails(tmp_path):
    with pytest.raises(ManuscriptVariablesError, match="not found"):
        generate_variables(tmp_path / "missing.json", tmp_path / "v.json")


def test_resolve_tokens_fail_closed():
    with pytest.raises(ManuscriptVariablesError, match="no tree-derived"):
        resolve_tokens({"x": "{{NOT_A_TOKEN}}"}, {"exp_wins": 1})


def test_resolve_tokens_unclosed_placeholder():
    with pytest.raises(ManuscriptVariablesError, match=r"\{\{EXP_WINS"):
        resolve_tokens({"x": "Total {{EXP_WINS"}, {"exp_wins": 1})


def test_resolve_tokens_allows_braces_in_recorded_answer():
    tree = ExperimentTree()
    tree.add_node("A", "T", "cmd")
    tree.record_answer("A", "literal {{ brace in answer", "win")
    from template_experiment_tree.report import flatten_sections

    resolved = resolve_tokens(
        {"x": "Results: {{EXP_SECTIONS_RESULTS}}"},
        {"EXP_SECTIONS_RESULTS": flatten_sections(tree)["results"]},
    )
    assert "literal {{ brace in answer" in resolved["x"]


def test_write_resolved_manuscript_tree(tmp_path):
    project = tmp_path / "project"
    (project / "manuscript").mkdir(parents=True)
    (project / "manuscript" / "01_results.md").write_text("Answered: {{EXP_ANSWERED}}\n", encoding="utf-8")
    (project / "manuscript" / "README.md").write_text("Docs {{NOT_RENDERED}}\n", encoding="utf-8")
    written = write_resolved_manuscript_tree(project, {"EXP_ANSWERED": "3"})
    assert [path.name for path in written] == ["01_results.md"]
    rendered = project / "output" / "manuscript" / "01_results.md"
    assert rendered.read_text(encoding="utf-8") == "Answered: 3\n"
    assert not (project / "output" / "manuscript" / "README.md").exists()


def test_write_resolved_manuscript_tree_fails_closed(tmp_path):
    project = tmp_path / "project"
    (project / "manuscript").mkdir(parents=True)
    (project / "manuscript" / "01_results.md").write_text("Answered: {{EXP_UNKNOWN}}\n", encoding="utf-8")
    with pytest.raises(ManuscriptVariablesError, match="no tree-derived"):
        write_resolved_manuscript_tree(project, {"EXP_ANSWERED": "3"})
    assert not (project / "output" / "manuscript").exists()
