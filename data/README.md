# data/

Committed evidence inputs backing the tree's public claims. The single file
here is [claim_ledger.yaml](claim_ledger.yaml): one advisory entry per public
claim with the source paths that verify it. This ledger is documentation,
not an enforced binding — neither `manuscript/config.yaml` nor
`src/template_experiment_tree/manuscript_variables.py` reads it.

Regenerate nothing by hand; add a `claims:` entry only together with the
answering tree node it documents, and verify that every evidence path exists.
