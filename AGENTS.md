# AGENTS.md — template_experiment_tree

Technical reference for the living-record exemplar. Companion to
[README.md](README.md). All business logic lives in `src/template_experiment_tree/`;
`scripts/` are thin orchestrators.

## Module map (`src/`)

| Module | Responsibility |
| --- | --- |
| `tree.py` | `ExperimentNode`, `ExperimentTree`, `NodeStatus` (provisional/frozen/answered), run_command contract, frozen-node immutability. |
| `store.py` | Deterministic JSON persistence (`output/data/experiment_tree.json`), schema-checked round-trip. |
| `report.py` | `summarize`, `render_markdown`, `render_variables`, `flatten_sections`, fail-closed token resolution. |
| `manuscript_variables.py` | `generate_variables` writes the local variables JSON. `scripts/z_generate_manuscript_variables.py` also uses the Template SDK to write resolved manuscript files. |

## Invariants (each locked by a negative-control test)

1. Answering a frozen node raises `ExperimentTreeError` (preregistration invariant).
2. Each node declares a distinct `run_command`. Redeclaring an existing command raises `ExperimentTreeError`.
3. A complete token without backing raises `KeyError` in the mapping resolver and `ManuscriptVariablesError` through `resolve_tokens`. The Template SDK file writer preserves unbacked tokens and warns.

## Conventions

- Deterministic, offline, no mocks; 90% coverage floor on `src/`.
- Scripts are thin orchestrators importing from `src/`.
- Qualified pipeline name: `templates/template_experiment_tree`.


## Ground Truth

| Surface | Source of truth |
| --- | --- |
| Tree structure and node statuses | Project-local store at `output/data/experiment_tree.json`. The standalone export requires a retained or initialized store. See the [store contract](docs/api/README.md#local-store). |
| Run command contract | Distinct per node within the tree, enforced by `src/template_experiment_tree/tree.py`. |
| Manuscript values | Generated `{{EXP_*}}` values from the tree. See the [output contract](docs/api/README.md#report-and-manuscript-outputs) for JSON, the mapping resolver, and SDK file generation. |
| Configuration | `manuscript/config.yaml` |

Decision memory and verifier hardening follow [`docs/rules/memory_and_decision_records.md`](https://github.com/docxology/template/blob/ce983dbf5f0bb7cca7cd0f012ccb6be9e36a2775/docs/rules/memory_and_decision_records.md):
record every experiment as an answered tree node with its evidence path, and
never edit answered nodes (regenerate the manuscript from the tree instead).
