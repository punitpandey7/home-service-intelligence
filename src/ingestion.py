from __future__ import annotations

import io
import json
from dataclasses import dataclass, field
from typing import Any

import pandas as pd

from .utils import REQUIRED_FIELDS, coerce_record_df, normalize_columns, safe_str, utc_now_iso


@dataclass
class ValidationIssue:
    level: str  # error | warning | info
    message: str
    row: int | None = None


@dataclass
class IngestionResult:
    records: list[dict[str, Any]] = field(default_factory=list)
    issues: list[ValidationIssue] = field(default_factory=list)
    source_name: str = ""
    detected_format: str = ""


SUPPORTED_EXTENSIONS = {".csv", ".json"}


def _read_csv_bytes(data: bytes) -> pd.DataFrame:
    # Try utf-8 first, then fallback.
    for enc in ("utf-8", "utf-8-sig", "cp1252", "latin1"):
        try:
            return pd.read_csv(io.BytesIO(data), encoding=enc)
        except Exception:
            continue
    # Last attempt lets pandas raise the real error.
    return pd.read_csv(io.BytesIO(data))


def _read_json_bytes(data: bytes) -> pd.DataFrame:
    text = data.decode("utf-8-sig", errors="replace").strip()
    if not text:
        return pd.DataFrame()
    obj = json.loads(text)

    if isinstance(obj, list):
        return pd.DataFrame(obj)
    if isinstance(obj, dict):
        # common shapes: {"records": [...]}, {"data": [...]}
        for key in ("records", "data", "items", "rows"):
            if key in obj and isinstance(obj[key], list):
                return pd.DataFrame(obj[key])
        # single record dict
        return pd.DataFrame([obj])
    raise ValueError("Unsupported JSON structure. Expected a list of records or an object containing a records list.")


def validate_dataframe(df: pd.DataFrame) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    if df.empty:
        issues.append(ValidationIssue("warning", "Uploaded file contains no records."))
        return issues

    normalized = normalize_columns(df)
    missing = [c for c in REQUIRED_FIELDS if c not in normalized.columns]
    if missing:
        issues.append(
            ValidationIssue(
                "warning",
                "Missing expected columns (they will be added as empty values): " + ", ".join(missing),
            )
        )

    # Row-level checks
    # Check original text presence
    text_col = None
    for candidate in ("original_text", "text", "review_text", "comment", "content", "body", "feedback"):
        if candidate in df.columns:
            text_col = candidate
            break
    if text_col is None and "original_text" not in normalized.columns:
        issues.append(ValidationIssue("error", "No text column found. Expected a column like 'original_text' or 'text'."))
    else:
        col = "original_text" if "original_text" in normalized.columns else text_col
        if col in df.columns:
            empty_text = df[col].fillna("").astype(str).str.strip().eq("")
            n_empty = int(empty_text.sum())
            if n_empty > 0:
                issues.append(ValidationIssue("warning", f"{n_empty} record(s) have empty text and will be flagged."))

    # URL check
    url_col = "original_url" if "original_url" in normalized.columns else None
    if url_col is None:
        for candidate in ("url", "link", "source_url", "review_url"):
            if candidate in df.columns:
                url_col = candidate
                break
    if url_col and url_col in df.columns:
        bad = 0
        for v in df[url_col].fillna("").astype(str).tolist():
            s = v.strip()
            if s and not (s.startswith("http://") or s.startswith("https://")):
                bad += 1
        if bad:
            issues.append(ValidationIssue("warning", f"{bad} record(s) have a non-http(s) URL. They will be kept but flagged."))

    # Duplicate hint (exact text+url)
    try:
        tcol = "original_text" if "original_text" in normalized.columns else (text_col or "")
        ucol = "original_url" if "original_url" in normalized.columns else (url_col or "")
        if tcol in df.columns:
            subset = [c for c in [ucol, tcol] if c in df.columns]
            if subset:
                dupes = int(df.duplicated(subset=subset).sum())
                if dupes > 0:
                    issues.append(ValidationIssue("info", f"{dupes} exact duplicate row(s) detected (same text/URL)."))
    except Exception:
        pass

    return issues


def ingest_uploaded_file(filename: str, data: bytes, default_source_platform: str = "uploaded_file") -> IngestionResult:
    name = (filename or "upload").strip()
    lower = name.lower()
    result = IngestionResult(source_name=name)

    if not any(lower.endswith(ext) for ext in SUPPORTED_EXTENSIONS):
        result.issues.append(ValidationIssue("error", "Unsupported file type. Please upload a CSV or JSON file."))
        return result

    try:
        if lower.endswith(".csv"):
            df = _read_csv_bytes(data)
            result.detected_format = "csv"
        else:
            df = _read_json_bytes(data)
            result.detected_format = "json"
    except Exception as e:
        result.issues.append(ValidationIssue("error", f"Could not parse file: {e}"))
        return result

    result.issues.extend(validate_dataframe(df))
    if any(i.level == "error" and "No text column found" in i.message for i in result.issues):
        # Still return empty; cannot proceed safely.
        result.records = []
        return result

    if df.empty:
        result.records = []
        return result

    normalized = coerce_record_df(df, default_source_platform=default_source_platform)
    # Add ingestion metadata
    normalized["ingested_from"] = name
    normalized["ingested_at"] = utc_now_iso()
    result.records = json.loads(normalized.to_json(orient="records"))
    result.issues.append(ValidationIssue("info", f"Loaded {len(result.records)} record(s) from {name}."))
    return result


def load_records_from_jsonl_or_json(path: str) -> list[dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as f:
        text = f.read().strip()
    if not text:
        return []
    if text.startswith("["):
        obj = json.loads(text)
        if isinstance(obj, list):
            return obj
        return []
    # JSONL
    records = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        records.append(json.loads(line))
    return records
