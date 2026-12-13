from __future__ import annotations

import hashlib
import json
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd


REQUIRED_FIELDS = [
    "record_id",
    "source_platform",
    "original_url",
    "publication_date",
    "collection_date",
    "original_text",
    "service_category",
    "city",
    "language",
    "source_type",
]

# Common alternate column names from exports/surveys/platform pulls.
FIELD_ALIASES: dict[str, list[str]] = {
    "record_id": ["record_id", "id", "review_id", "comment_id", "post_id"],
    "source_platform": ["source_platform", "platform", "source", "source_name"],
    "original_url": ["original_url", "url", "link", "source_url", "review_url"],
    "publication_date": ["publication_date", "date", "published_at", "review_date", "created_at", "time"],
    "collection_date": ["collection_date", "collected_at", "ingested_at", "scraped_at"],
    "original_text": ["original_text", "text", "review_text", "comment", "content", "body", "feedback"],
    "service_category": ["service_category", "category", "service", "service_name"],
    "city": ["city", "location", "place"],
    "language": ["language", "lang"],
    "source_type": ["source_type", "type", "content_type"],
}


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def ensure_dir(path: str | Path) -> Path:
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def clean_text(value: Any) -> str:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return ""
    text = str(value).replace("\u00a0", " ").strip()
    text = re.sub(r"\s+", " ", text)
    return text


def normalize_url(url: Any) -> str:
    u = clean_text(url)
    if not u:
        return ""
    return u.strip()


def make_record_id(source_platform: str, original_url: str, original_text: str, index: int) -> str:
    base = f"{source_platform}|{original_url}|{original_text}".strip().lower()
    if base.strip("|"):
        digest = hashlib.sha1(base.encode("utf-8", errors="ignore")).hexdigest()[:12]
        return f"rec_{digest}"
    return f"rec_{uuid.uuid4().hex[:12]}_{index}"


def safe_str(value: Any) -> str:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return ""
    return str(value).strip()


def normalize_meta_value(value: Any) -> str:
    """Normalize metadata fields without treating a real review word as empty.

    CSV round-trips often turn a blank city/category into the literal string
    "nan". Metadata must be displayed as unknown, not as a fake category.
    Do not use this for original_text.
    """
    text = safe_str(value)
    if text.lower() in {"", "nan", "none", "null", "<na>", "n/a", "na", "unknown"}:
        return ""
    return text


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    renamed = {}
    lower_cols = {c.lower().strip(): c for c in df.columns}
    for target, aliases in FIELD_ALIASES.items():
        for alias in aliases:
            key = alias.lower().strip()
            if key in lower_cols:
                renamed[lower_cols[key]] = target
                break
    out = df.rename(columns=renamed).copy()
    return out


def coerce_record_df(df: pd.DataFrame, default_source_platform: str = "uploaded_file") -> pd.DataFrame:
    out = normalize_columns(df)

    for col in REQUIRED_FIELDS:
        if col not in out.columns:
            out[col] = ""

    # Preserve any extra columns, but ensure required columns exist.
    for col in REQUIRED_FIELDS:
        out[col] = out[col].apply(safe_str)

    # Defaults
    now = utc_now_iso()
    out["source_platform"] = out["source_platform"].replace("", default_source_platform)
    out["collection_date"] = out["collection_date"].replace("", now)
    out["source_type"] = out["source_type"].replace("", "public_feedback")
    out["original_url"] = out["original_url"].apply(normalize_url)
    out["original_text"] = out["original_text"].apply(clean_text)

    # Record IDs
    new_ids = []
    for i, row in out.iterrows():
        rid = safe_str(row.get("record_id", ""))
        if not rid:
            rid = make_record_id(
                safe_str(row.get("source_platform", "")),
                safe_str(row.get("original_url", "")),
                safe_str(row.get("original_text", "")),
                i if isinstance(i, int) else 0,
            )
        new_ids.append(rid)
    out["record_id"] = new_ids

    # Keep unknowns as empty strings (do not invent values).
    for col in ["service_category", "city", "language", "publication_date"]:
        out[col] = out[col].apply(normalize_meta_value)

    return out


def df_to_records(df: pd.DataFrame) -> list[dict[str, Any]]:
    return json.loads(df.to_json(orient="records"))


def records_to_df(records: list[dict[str, Any]]) -> pd.DataFrame:
    if not records:
        return pd.DataFrame(columns=REQUIRED_FIELDS)
    return pd.DataFrame(records)
