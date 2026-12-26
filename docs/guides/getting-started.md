# Getting started

A living research record where every experiment is a node in a version-controlled experiment tree with frozen nodes; the manuscript is a deterministic projection of the committed record.

## Install and run local checks

```bash
uv sync --locked --extra dev
```

## Verification

```bash
uv run --locked pytest tests/ --cov=src --cov-fail-under=90
```

Inspect [../verification.md](../verification.md) for what each check proves and
[../repository-standard.md](../repository-standard.md) for the repository
contract. See [../README.md](../README.md) for the documentation front door.
