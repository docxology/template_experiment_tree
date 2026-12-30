# Verification — template_experiment_tree

Run the coverage gate from a clean checkout with uv and Python 3.14 or 3.15.

```bash
./run.sh
```

| Surface | Verified by |
| --- | --- |
| Tests | CI (`.github/workflows/ci.yml`) runs `uv sync --locked --extra dev` before `uv run --locked pytest tests/ --cov=src --cov-fail-under=90` and `uv build`. |
| Repository standard | `scripts/check_compliance.py --root .` from the docxology public repository standard tooling |
| Manuscript sources | every section listed in `docs/manuscript/config.yaml` exists, is non-empty, and contains no unresolved placeholders |
| Versioning | version `2026.12.30` is aligned across `pyproject.toml`, `CITATION.cff`, `CHANGELOG.md`, and package metadata where present |

## Expected results

All commands above pass from a clean checkout. Record exact command output when
changing results, figures, or manuscript claims.
