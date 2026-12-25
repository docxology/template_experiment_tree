# Experiment tree interfaces

The [package exports](../../src/template_experiment_tree/__init__.py) define
the public Python interface. The [script guide](../../scripts/README.md)
describes the project-local command entry points.

| Area | Contract |
| --- | --- |
| [Tree](../../src/template_experiment_tree/tree.py) | `ExperimentNode`, `ExperimentTree`, and `NodeStatus` model the record and its states. Invalid operations raise `ExperimentTreeError`. |
| [Store](../../src/template_experiment_tree/store.py) | `load_tree` and `save_tree` read or write a local store. `tree_from_payload` and `tree_to_payload` convert the JSON-compatible representation. The module exposes `default_store_path` and `ExperimentStoreError`. |
| [Report](../../src/template_experiment_tree/report.py) | `summarize`, `render_markdown`, `render_variables`, and `flatten_sections` project the record into report or manuscript inputs. |
| [Hydration](../../src/template_experiment_tree/manuscript_variables.py) | `generate_variables`, `validate_tree`, and `resolve_tokens` write variables JSON, check tree invariants, and resolve tokens in a mapping, respectively. The module exposes `ManuscriptVariablesError` for variable failures. |

## Node lifecycle and queries

[`ExperimentTree.add_node`](../../src/template_experiment_tree/tree.py)
returns the new `ExperimentNode`. It defaults to `NodeStatus.PROVISIONAL`.
Use a unique node ID and a distinct `run_command` string within the tree.
Supply an existing parent ID for a child or omit it for a root. The tree
keeps the command as recorded text.

| Operation | Accepted state | Result |
| --- | --- | --- |
| `freeze_node(node_id)` | `provisional` | Replaces the stored node with a frozen preregistration. |
| `record_answer(node_id, answer, outcome)` | `provisional` | Requires a nonblank answer and one of `win`, `loss`, or `dead_end`. Replaces the stored node with the answered record. |

Both operations return the replacement node. An earlier reference still
holds the old immutable node. Freeze and answer are separate transitions
from the provisional state. Repeating either operation or recording an
answer on a frozen node raises `ExperimentTreeError`. A frozen or answered
node can still be the parent of a new node.

Use `require(node_id)` to read the current node or raise
`ExperimentTreeError` for an unknown ID. `nodes()`, `children(parent_id)`,
and `by_status(status)` return lists in insertion order. `children(None)`
lists roots and a parent with no matching children gives an empty list.
`find_by_run_command(run_command)` matches the recorded string exactly
and returns `None` when it finds no node. `winners_per_round()` groups
answered wins in ascending round order and preserves insertion order
within each round.

## Local store

`default_store_path(project_root)` points to `output/data/experiment_tree.json`.
Supply a retained store or run [`init_tree.py`](../../scripts/init_tree.py) in
a new project to create the illustrative seed. Initialization exits 1 if
the default store already exists unless `--force` is explicit. For an export
that already has measured records, keep the retained store as an input.

The [store format](../../src/template_experiment_tree/store.py) is a UTF-8
JSON object with `schema_version: "experiment-tree-v1"` and a nonempty
`nodes` array. Each written node has `node_id`, `title`, `parent_id`,
`status`, `run_command`, `answer`, `outcome`, `round_number`, and `notes`.
Entries follow tree insertion order. The loader rebuilds nodes in payload
order, then applies answers in a second pass and checks tree invariants.
`node_id`, `title`, and `run_command` must be strings; `round_number` must be
a non-boolean integer; and `answer`/`outcome` are accepted only on answered
nodes. Malformed records, invalid JSON, and non-UTF-8 or unreadable files
raise `ExperimentStoreError`. `save_tree` creates parent directories, writes
the target directly and returns its path.

## Report and manuscript outputs

- [`report.py`](../../scripts/report.py) reads the store selected by
  `--store` and writes `experiment_record.md` and `tree_state.png` under
  `--out-dir` (default `output/reports/`). The public scripting functions
  `summarize`, `render_markdown`, `render_variables`, and
  `flatten_sections` return their projections in memory.
- `generate_variables(tree_store, output_path, *, require_answered=False)`
  writes and returns the variables mapping, including the `exp_sections`
  Markdown fragments. With `require_answered=True`, a store with no
  answered nodes raises `ManuscriptVariablesError` before the write.
  `resolve_tokens` separately resolves placeholders in top-level string
  values of a mapping and raises `ManuscriptVariablesError` for an unbacked
  complete token or an unclosed `{{` placeholder. Placeholders are resolved
  in a single pass over the template, so literal `{{` inside a replacement
  value is preserved.
- [`z_generate_manuscript_variables.py`](../../scripts/z_generate_manuscript_variables.py)
  imports only the project-local `template_experiment_tree` package. It
  writes `output/data/manuscript_variables.json`, then resolves the
  `manuscript/*.md` sections (excluding `README.md` and `AGENTS.md`) into
  `output/manuscript/`. Pass `--require-answered` to fail before the write
  when the tree has no answered nodes. Any unbacked or malformed token exits
  with status 1 and leaves `output/manuscript/` uncreated.
- The [standalone technical companion](../manuscript/README.md) uses a
  separate pinned Template render of the committed `docs/manuscript/`
  tree. See the [standalone guide](../../STANDALONE.md) for the local test
  entry point and the distinction between the engine and the monorepo.
