from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

import pandas as pd

from .utils import ensure_dir, utc_now_iso

DEFAULT_DB_PATH = Path("data/processed/app.db")
DEFAULT_PROCESSED_JSON = Path("data/processed/records.json")
DEFAULT_PROCESSED_CSV = Path("data/processed/records.csv")


def get_conn(db_path: str | Path = DEFAULT_DB_PATH) -> sqlite3.Connection:
    ensure_dir(Path(db_path).parent)
    conn = sqlite3.connect(str(db_path))
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn


def init_db(db_path: str | Path = DEFAULT_DB_PATH) -> None:
    conn = get_conn(db_path)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS records (
                record_id TEXT PRIMARY KEY,
                source_platform TEXT,
                original_url TEXT,
                publication_date TEXT,
                collection_date TEXT,
                original_text TEXT,
                cleaned_text TEXT,
                service_category TEXT,
                city TEXT,
                language TEXT,
                source_type TEXT,
                ingested_from TEXT,
                ingested_at TEXT,
                cleaned_at TEXT,
                quality_flags_json TEXT,
                is_duplicate INTEGER,
                is_spam INTEGER,
                is_irrelevant INTEGER,
                has_insufficient_context INTEGER,
                mentions_urban_company INTEGER,
                mentions_home_service_generic INTEGER,
                raw_json TEXT,
                updated_at TEXT
            )
            """
        )
        conn.execute("CREATE INDEX IF NOT EXISTS idx_records_source ON records(source_platform)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_records_category ON records(service_category)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_records_city ON records(city)")
        conn.commit()
    finally:
        conn.close()


def upsert_records(records: list[dict[str, Any]], db_path: str | Path = DEFAULT_DB_PATH) -> int:
    if not records:
        return 0
    init_db(db_path)
    conn = get_conn(db_path)
    now = utc_now_iso()
    n = 0
    try:
        for r in records:
            conn.execute(
                """
                INSERT INTO records (
                    record_id, source_platform, original_url, publication_date, collection_date,
                    original_text, cleaned_text, service_category, city, language, source_type,
                    ingested_from, ingested_at, cleaned_at, quality_flags_json,
                    is_duplicate, is_spam, is_irrelevant, has_insufficient_context,
                    mentions_urban_company, mentions_home_service_generic, raw_json, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(record_id) DO UPDATE SET
                    source_platform=excluded.source_platform,
                    original_url=excluded.original_url,
                    publication_date=excluded.publication_date,
                    collection_date=excluded.collection_date,
                    original_text=excluded.original_text,
                    cleaned_text=excluded.cleaned_text,
                    service_category=excluded.service_category,
                    city=excluded.city,
                    language=excluded.language,
                    source_type=excluded.source_type,
                    ingested_from=excluded.ingested_from,
                    ingested_at=excluded.ingested_at,
                    cleaned_at=excluded.cleaned_at,
                    quality_flags_json=excluded.quality_flags_json,
                    is_duplicate=excluded.is_duplicate,
                    is_spam=excluded.is_spam,
                    is_irrelevant=excluded.is_irrelevant,
                    has_insufficient_context=excluded.has_insufficient_context,
                    mentions_urban_company=excluded.mentions_urban_company,
                    mentions_home_service_generic=excluded.mentions_home_service_generic,
                    raw_json=excluded.raw_json,
                    updated_at=excluded.updated_at
                """,
                (
                    r.get("record_id", ""),
                    r.get("source_platform", ""),
                    r.get("original_url", ""),
                    r.get("publication_date", ""),
                    r.get("collection_date", ""),
                    r.get("original_text", ""),
                    r.get("cleaned_text", ""),
                    r.get("service_category", ""),
                    r.get("city", ""),
                    r.get("language", ""),
                    r.get("source_type", ""),
                    r.get("ingested_from", ""),
                    r.get("ingested_at", ""),
                    r.get("cleaned_at", ""),
                    json.dumps(r.get("quality_flags", []), ensure_ascii=False),
                    int(bool(r.get("is_duplicate", False))),
                    int(bool(r.get("is_spam", False))),
                    int(bool(r.get("is_irrelevant", False))),
                    int(bool(r.get("has_insufficient_context", False))),
                    int(bool(r.get("mentions_urban_company", False))),
                    int(bool(r.get("mentions_home_service_generic", False))),
                    json.dumps(r, ensure_ascii=False),
                    now,
                ),
            )
            n += 1
        conn.commit()
    finally:
        conn.close()
    return n


def load_records(db_path: str | Path = DEFAULT_DB_PATH) -> list[dict[str, Any]]:
    init_db(db_path)
    conn = get_conn(db_path)
    try:
        rows = conn.execute("SELECT raw_json FROM records ORDER BY updated_at DESC").fetchall()
    finally:
        conn.close()
    out = []
    for (raw,) in rows:
        try:
            out.append(json.loads(raw))
        except Exception:
            continue
    return out


def load_records_df(db_path: str | Path = DEFAULT_DB_PATH) -> pd.DataFrame:
    records = load_records(db_path)
    if not records:
        return pd.DataFrame()
    return pd.DataFrame(records)


def export_records(records: list[dict[str, Any]], json_path: str | Path = DEFAULT_PROCESSED_JSON, csv_path: str | Path = DEFAULT_PROCESSED_CSV) -> None:
    ensure_dir(Path(json_path).parent)
    ensure_dir(Path(csv_path).parent)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)
    pd.DataFrame(records).to_csv(csv_path, index=False, encoding="utf-8-sig")


def clear_records(db_path: str | Path = DEFAULT_DB_PATH) -> None:
    init_db(db_path)
    conn = get_conn(db_path)
    try:
        conn.execute("DELETE FROM records")
        conn.commit()
    finally:
        conn.close()
