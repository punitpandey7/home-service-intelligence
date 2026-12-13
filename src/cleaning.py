from __future__ import annotations

import re
from typing import Any

import pandas as pd

from .metadata import normalize_meta_value
from .utils import clean_text, safe_str, utc_now_iso


SPAM_PATTERNS = [
    r"\b(?:buy now|click here|subscribe|promo code|free money|visit my channel)\b",
    r"(?:https?://\S+){2,}",  # multiple links
    r"\b(?:whatsapp me|call now)\b.*\b\d{8,}\b",
]
IRRELEVANT_PATTERNS = [
    r"^\s*(?:ok|okay|nice|good|thanks|thank you|great)\s*[!.]*\s*$",
]
URBAN_COMPANY_PATTERNS = [
    r"\burban\s*company\b",
    r"\burbanclap\b",
    r"\buc\b",  # weak; handled carefully
]
HOME_SERVICE_HINTS = [
    r"\b(?:plumb\w*|electric\w*|clean\w*|ac\b|repair\w*|pest\w*|paint\w*|salon|massage|carpent\w*|appliance\w*|geyser|ro\b|sofa|bathroom|kitchen|home service\w*|handyman|booking\w*|technician\w*)\b",
]


def detect_language(text: str) -> str:
    """Lightweight heuristic language detection.
    Returns 'hi' for Devanagari-heavy text, 'en' for Latin-heavy text, 'mixed' or 'unknown'.
    This is intentionally simple and transparent; do not treat as perfect.
    """
    t = text or ""
    if not t.strip():
        return "unknown"
    devanagari = len(re.findall(r"[\u0900-\u097F]", t))
    latin = len(re.findall(r"[A-Za-z]", t))
    total = devanagari + latin
    if total == 0:
        return "unknown"
    if devanagari > 0 and latin > 0:
        # mixed
        if devanagari / total > 0.3 and latin / total > 0.3:
            return "mixed"
    if devanagari / total >= 0.3:
        return "hi"
    if latin / total >= 0.3:
        return "en"
    return "unknown"


def is_spam(text: str) -> bool:
    t = (text or "").strip()
    if not t:
        return False
    for pat in SPAM_PATTERNS:
        if re.search(pat, t, flags=re.IGNORECASE):
            return True
    # very repetitive characters
    if re.search(r"(.)\1{7,}", t):
        return True
    return False


def is_irrelevant(text: str) -> bool:
    t = (text or "").strip()
    if not t:
        return False
    for pat in IRRELEVANT_PATTERNS:
        if re.search(pat, t, flags=re.IGNORECASE):
            return True
    # Too short and no service/home context.
    if len(t) < 15 and not re.search("|".join(HOME_SERVICE_HINTS), t, flags=re.IGNORECASE):
        return True
    return False


def mentions_urban_company(text: str) -> bool:
    t = text or ""
    if re.search(r"\burban\s*company\b", t, flags=re.IGNORECASE):
        return True
    if re.search(r"\burbanclap\b", t, flags=re.IGNORECASE):
        return True
    # 'UC' only when it looks like a brand reference (capitalized token, not part of other words)
    if re.search(r"(?<![A-Za-z])UC(?![A-Za-z])", t):
        # avoid false positives by requiring some service/review context nearby
        if re.search(r"\b(?:app|service|booking|professional|partner|review|experience|order)\b", t, flags=re.IGNORECASE):
            return True
    return False


def mentions_home_service(text: str) -> bool:
    return bool(re.search("|".join(HOME_SERVICE_HINTS), (text or ""), flags=re.IGNORECASE))


def has_insufficient_context(text: str) -> bool:
    t = clean_text(text)
    if not t:
        return True
    # very short with no clear signal
    words = re.findall(r"\w+", t)
    if len(words) < 4:
        return True
    return False


def normalize_for_dedupe(text: str) -> str:
    t = clean_text(text).lower()
    t = re.sub(r"[^a-z0-9\u0900-\u097F\s]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def clean_records(records: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Clean records while preserving original_text.

    Returns (cleaned_records, report).
    Deduplication removes exact/near-exact duplicates from the working set but reports them.
    """
    if not records:
        return [], {"input_count": 0, "output_count": 0, "duplicates_removed": 0}

    df = pd.DataFrame(records).copy()
    if "original_text" not in df.columns:
        df["original_text"] = ""
    if "original_url" not in df.columns:
        df["original_url"] = ""

    # Normalize metadata sentinels such as "nan" that appear after CSV round-trips.
    for col in ["source_platform", "service_category", "city", "publication_date", "source_type"]:
        if col not in df.columns:
            df[col] = ""
        df[col] = df[col].apply(normalize_meta_value)

    df["original_text"] = df["original_text"].apply(safe_str)
    df["cleaned_text"] = df["original_text"].apply(clean_text)
    df["language_detected"] = df["cleaned_text"].apply(detect_language)
    # Keep provided language if present; otherwise fill with detected.
    if "language" not in df.columns:
        df["language"] = ""
    df["language"] = df.apply(
        lambda r: safe_str(r.get("language")) or safe_str(r.get("language_detected")) or "unknown", axis=1
    )

    df["is_spam"] = df["cleaned_text"].apply(is_spam)
    df["is_irrelevant"] = df["cleaned_text"].apply(is_irrelevant)
    df["has_insufficient_context"] = df["cleaned_text"].apply(has_insufficient_context)
    df["mentions_urban_company"] = df["cleaned_text"].apply(mentions_urban_company)
    df["mentions_home_service_generic"] = df["cleaned_text"].apply(mentions_home_service)
    df["is_empty"] = df["cleaned_text"].str.strip().eq("")

    # URL validity flag
    df["has_valid_url"] = df["original_url"].apply(lambda u: isinstance(u, str) and (u.startswith("http://") or u.startswith("https://")))

    # Duplicate detection
    df["_dedupe_key"] = df.apply(
        lambda r: (safe_str(r.get("original_url")).strip().lower() + "||" + normalize_for_dedupe(safe_str(r.get("cleaned_text")))),
        axis=1,
    )
    df["_is_exact_duplicate"] = df.duplicated(subset=["_dedupe_key"], keep="first")
    # also mark empty-text duplicates as duplicates
    df.loc[df["cleaned_text"].str.strip().eq(""), "_is_exact_duplicate"] = df.loc[df["cleaned_text"].str.strip().eq(""), "_is_exact_duplicate"]

    df["is_duplicate"] = df["_is_exact_duplicate"]
    df["cleaned_at"] = utc_now_iso()

    # Quality flag summary
    def quality_flags(row: pd.Series) -> list[str]:
        flags = []
        if bool(row.get("is_empty")):
            flags.append("empty_text")
        if bool(row.get("is_duplicate")):
            flags.append("duplicate")
        if bool(row.get("is_spam")):
            flags.append("spam")
        if bool(row.get("is_irrelevant")):
            flags.append("irrelevant")
        if bool(row.get("has_insufficient_context")):
            flags.append("insufficient_context")
        if not bool(row.get("has_valid_url")) and safe_str(row.get("original_url")):
            flags.append("invalid_url_format")
        if not safe_str(row.get("original_url")):
            flags.append("missing_url")
        return flags

    df["quality_flags"] = df.apply(quality_flags, axis=1)

    duplicates_removed = int(df["is_duplicate"].sum())
    empty_count = int(df["is_empty"].sum())

    # Working dataset: remove exact duplicates and empty records from analysis set.
    working = df[~df["is_duplicate"] & ~df["is_empty"]].copy()

    report = {
        "input_count": int(len(df)),
        "output_count": int(len(working)),
        "duplicates_removed": duplicates_removed,
        "empty_removed": empty_count,
        "spam_flagged": int(working["is_spam"].sum()),
        "irrelevant_flagged": int(working["is_irrelevant"].sum()),
        "insufficient_context_flagged": int(working["has_insufficient_context"].sum()),
        "urban_company_mentions": int(working["mentions_urban_company"].sum()),
        "generic_home_service_mentions": int(working["mentions_home_service_generic"].sum()),
        "missing_url_count": int((working["original_url"].astype(str).str.strip() == "").sum()),
        "language_distribution": working["language"].value_counts(dropna=False).to_dict(),
    }

    # Drop internal cols
    working = working.drop(columns=["_dedupe_key", "_is_exact_duplicate"], errors="ignore")
    return working.to_dict(orient="records"), report
