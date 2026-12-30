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
    output = subprocess.check_output(
        ["git", "-C", str(PROJECT_ROOT), "ls-files", "--stage", "-z"]
    )
    modes = {}
    for row in output.decode("utf-8").split("\0"):
        if row:
            fields, relative = row.split("\t", 1)
            mode, _, stage = fields.split()
            assert stage == "0" and mode in {"100644", "100755"}, relative
            modes[relative] = int(mode, 8) & 0o777

    required = modes.keys() - MANIFEST_FILES
    export_files = set(json.loads(EXPORT_MANIFEST.read_text(encoding="utf-8"))["files"])
    published = json.loads(PUBLICATION_MANIFEST.read_text(encoding="utf-8"))["files"]
    assert export_files == required
    assert set(published) == required | {".template-export.json"}
    for relative, entry in published.items():
        assert entry["mode"] == modes[relative], f"stale mode: {relative}"
