"""Publication and export manifest integrity tests."""

import hashlib
import json
import subprocess
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
EXPORT_MANIFEST = PROJECT_ROOT / ".template-export.json"
PUBLICATION_MANIFEST = PROJECT_ROOT / ".template-publication-tree.json"
MANIFEST_FILES = {".template-export.json", ".template-publication-tree.json"}


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_export_manifest_hashes_match_files():
    files = json.loads(EXPORT_MANIFEST.read_text(encoding="utf-8"))["files"]
    assert ".github/workflows/ci.yml" in files
    assert "output/data/experiment_tree.json" in files
    for relative, expected in files.items():
        path = PROJECT_ROOT / relative
        assert path.is_file(), f"missing manifest file: {relative}"
        assert _sha256(path) == expected, f"stale manifest hash: {relative}"


def test_publication_manifest_hashes_match_files():
    files = json.loads(PUBLICATION_MANIFEST.read_text(encoding="utf-8"))["files"]
    assert ".github/workflows/ci.yml" in files
    assert "output/data/experiment_tree.json" in files
    for relative, entry in files.items():
        path = PROJECT_ROOT / relative
        assert path.is_file(), f"missing manifest file: {relative}"
        assert _sha256(path) == entry["sha256"], f"stale manifest hash: {relative}"


def test_manifests_cover_the_tracked_export_layout():
    if not (PROJECT_ROOT / ".git").exists():
        pytest.skip("manifest scope check requires a git checkout")
    tracked = set(
        subprocess.check_output(["git", "-C", str(PROJECT_ROOT), "ls-files"], text=True).splitlines()
    )
    required = tracked - MANIFEST_FILES
    export_files = set(json.loads(EXPORT_MANIFEST.read_text(encoding="utf-8"))["files"])
    publication_files = set(json.loads(PUBLICATION_MANIFEST.read_text(encoding="utf-8"))["files"])
    assert export_files == required
    assert publication_files == required | {".template-export.json"}
