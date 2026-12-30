# Testing

CI (`.github/workflows/ci.yml`) runs `uv sync --locked --extra dev` before `uv run --locked pytest tests/ --cov=src --cov-fail-under=90` and `uv build`.

From a fresh checkout, the test runner installs the locked `dev` extra for pytest and coverage.

```bash
./run.sh
```

Keep tests deterministic, offline, and based on real files or crafted temporary fixtures.
