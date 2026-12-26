# Testing

CI (`.github/workflows/ci.yml`) runs `uv run --locked pytest tests/ --cov=src --cov-fail-under=90` and `uv build`.

Run the local test checks with:

```bash
uv run --locked pytest tests/ --cov=src --cov-fail-under=90
```

Keep tests deterministic, offline, and based on real files or crafted temporary fixtures.
