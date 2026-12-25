"""Advisory claim-ledger integrity tests."""

from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LEDGER = PROJECT_ROOT / "data" / "claim_ledger.yaml"


def test_claim_ledger_evidence_paths_exist():
    data = yaml.safe_load(LEDGER.read_text(encoding="utf-8"))
    claims = data["claims"]
    assert claims
    ids = [entry["id"] for entry in claims]
    assert len(ids) == len(set(ids))
    for entry in claims:
        assert entry["claim"]
        assert entry["evidence"]
        for path in entry["evidence"]:
            assert (PROJECT_ROOT / path).exists(), f"{entry['id']}: missing evidence {path}"
