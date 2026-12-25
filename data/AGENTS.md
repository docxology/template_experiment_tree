# data/ — agent notes

Layout map: one file, [claim_ledger.yaml](claim_ledger.yaml), an advisory
ledger binding each public claim to the evidence paths that verify it.
`manuscript/config.yaml` does not consume it; `src/template_experiment_tree/report.py`
reads the tree, not this directory.

Invariants: every `evidence` path must exist at HEAD. The ledger is not
enforced by the variables generator. See
[../AGENTS.md](../AGENTS.md) for the tree-freeze invariant.

Verification: `uv run --locked pytest tests/test_claim_ledger.py` (from the
repository root) checks that the ledger parses and every evidence path
exists.
