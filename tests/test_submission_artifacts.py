from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.evidence_log import load_corrections, load_golden_labels
from src.insights import generate_theme_insights

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "data/seed/records_classified.json"


def _seed_records():
    if not SEED.exists():
        pytest.skip("seed artifact has not been generated yet")
    return json.loads(SEED.read_text(encoding="utf-8"))


def test_seed_is_classified_and_traceable():
    records = _seed_records()
    assert len(records) >= 160
    assert all(str(r.get("classification_status", "")) == "classified" for r in records)
    assert all(str(r.get("original_url", "")).startswith("http") for r in records)
    assert all(str(r.get("original_text", "")).strip() for r in records)
    assert all(str(r.get("evidence_quote", "")).strip() for r in records)
    assert all("reviewer" not in r for r in records)


def test_golden_and_correction_artifacts_exist():
    labels = load_golden_labels()
    corrections = load_corrections()
    assert len(labels) >= 20
    assert len(corrections) >= 2
    assert all(str(row.get("human_primary_theme", "")).strip() for row in labels)
    assert all(str(row.get("reason", "")).strip() for row in corrections)


def test_insights_are_evidence_backed():
    records = _seed_records()
    insights = generate_theme_insights(records, max_insights=6)
    assert insights
    assert all(not str(ins.get("title", "")).startswith("Other / unclear") for ins in insights)
    assert all(ins.get("supporting_quotes") for ins in insights)
    for ins in insights:
        for quote in ins["supporting_quotes"]:
            assert str(quote.get("url", "")).startswith("http")
            assert str(quote.get("quote", "")).strip()
