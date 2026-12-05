from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

from .utils import ensure_dir, utc_now_iso

GOLDEN_PATH = Path("data/golden/golden_labels.json")
CORRECTIONS_PATH = Path("data/golden/corrections.json")


def _load_json(path: Path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def _save_json(path: Path, data: Any) -> None:
    ensure_dir(path.parent)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def load_golden_labels() -> list[dict[str, Any]]:
    data = _load_json(GOLDEN_PATH, [])
    return data if isinstance(data, list) else []


def save_golden_labels(rows: list[dict[str, Any]]) -> None:
    _save_json(GOLDEN_PATH, rows)


def upsert_golden_label(label: dict[str, Any]) -> list[dict[str, Any]]:
    rows = load_golden_labels()
    rid = str(label.get("record_id", "")).strip()
    if not rid:
        return rows
    out = []
    replaced = False
    for r in rows:
        if str(r.get("record_id", "")) == rid:
            out.append(label)
            replaced = True
        else:
            out.append(r)
    if not replaced:
        out.append(label)
    save_golden_labels(out)
    return out


def load_corrections() -> list[dict[str, Any]]:
    data = _load_json(CORRECTIONS_PATH, [])
    return data if isinstance(data, list) else []


def save_corrections(rows: list[dict[str, Any]]) -> None:
    _save_json(CORRECTIONS_PATH, rows)


def add_correction(row: dict[str, Any]) -> list[dict[str, Any]]:
    rows = load_corrections()
    rows.append(row)
    save_corrections(rows)
    return rows


def evaluate_golden(records: list[dict[str, Any]], golden: list[dict[str, Any]]) -> dict[str, Any]:
    """Compare human labels vs AI labels on primary theme (and sentiment as secondary check)."""
    by_id = {str(r.get("record_id")): r for r in records}
    rows = []
    theme_match = 0
    sentiment_match = 0
    total = 0
    for g in golden:
        rid = str(g.get("record_id", "")).strip()
        rec = by_id.get(rid)
        if not rec:
            continue
        total += 1
        ai_theme = str(rec.get("primary_theme", "")).strip().lower()
        human_theme = str(g.get("human_primary_theme", "")).strip().lower()
        ai_sent = str(rec.get("sentiment", "")).strip().lower()
        human_sent = str(g.get("human_sentiment", "")).strip().lower()
        t_match = bool(human_theme) and ai_theme == human_theme
        s_match = bool(human_sent) and ai_sent == human_sent
        if t_match:
            theme_match += 1
        if s_match:
            sentiment_match += 1
        rows.append({
            "record_id": rid,
            "human_primary_theme": g.get("human_primary_theme", ""),
            "ai_primary_theme": rec.get("primary_theme", ""),
            "theme_match": t_match,
            "human_sentiment": g.get("human_sentiment", ""),
            "ai_sentiment": rec.get("sentiment", ""),
            "sentiment_match": s_match,
            "human_notes": g.get("notes", ""),
            "evidence_quote": rec.get("evidence_quote", ""),
            "original_url": rec.get("original_url", ""),
        })
    return {
        "total_labeled": len(golden),
        "evaluated": total,
        "theme_agreement_count": theme_match,
        "theme_agreement_rate": round(theme_match / total, 3) if total else None,
        "sentiment_agreement_count": sentiment_match,
        "sentiment_agreement_rate": round(sentiment_match / total, 3) if total else None,
        "rows": rows,
        "generated_at": utc_now_iso(),
        "note": "Agreement is a lightweight validation signal, not a full accuracy study.",
    }


def build_evidence_log_payload(records: list[dict[str, Any]], golden: list[dict[str, Any]], corrections: list[dict[str, Any]], insights: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    df = pd.DataFrame(records) if records else pd.DataFrame()
    source_summary = []
    if not df.empty and "source_platform" in df.columns:
        for src, grp in df.groupby(df["source_platform"].fillna("").replace("", "unknown")):
            dates = [d for d in grp.get("publication_date", pd.Series(dtype=str)).fillna("").astype(str).tolist() if d]
            source_summary.append({
                "source_platform": src,
                "record_count": int(len(grp)),
                "date_range": {"min": min(dates) if dates else "", "max": max(dates) if dates else ""},
                "collection_methods": sorted(set([m for m in grp.get("source_type", pd.Series(dtype=str)).fillna("").astype(str).tolist() if m])),
            })
    eval_result = evaluate_golden(records, golden)
    return {
        "generated_at": utc_now_iso(),
        "sources_analyzed": source_summary,
        "golden_dataset": golden,
        "golden_dataset_evaluation": eval_result,
        "ai_correction_log": corrections,
        "insight_evidence": insights or [],
        "research_limitations": [
            "Public feedback is biased toward vocal users and may over-represent negative experiences.",
            "Silent non-returners may leave no public explanation.",
            "Platform populations differ (app stores, Reddit, forums, social).",
            "Complaints do not establish churn causation.",
            "No private Urban Company retention/booking data was used; no actual retention rates are claimed.",
        ],
    }
