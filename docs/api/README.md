# Experiment tree interfaces

The [package exports](../../src/template_experiment_tree/__init__.py) define
the public Python interface. The [script guide](../../scripts/README.md)
describes the project-local command entry points.

| Area | Contract |
| --- | --- |
| [Tree](../../src/template_experiment_tree/tree.py) | `ExperimentNode`, `ExperimentTree`, and `NodeStatus` model the record and its states. Invalid operations raise `ExperimentTreeError`. |
| [Store](../../src/template_experiment_tree/store.py) | `load_tree` and `save_tree` read or write a local store. `tree_from_payload` and `tree_to_payload` convert the JSON-compatible representation. The module exposes `default_store_path` and `ExperimentStoreError`. |
| [Report](../../src/template_experiment_tree/report.py) | `summarize`, `render_markdown`, `render_variables`, and `flatten_sections` project the record into report or manuscript inputs. |
| [Hydration](../../src/template_experiment_tree/manuscript_variables.py) | `generate_variables`, `validate_tree`, and `resolve_tokens` validate and hydrate manuscript values. The module exposes `ManuscriptVariablesError` for variable failures. |

The local engine uses a file-backed store. The shared Template renderer is a
separate consumer of the manuscript inputs. [Standalone engine and rendering](../../STANDALONE.md).
