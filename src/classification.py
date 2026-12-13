from __future__ import annotations

import json
import os
import re
from typing import Any

from dotenv import load_dotenv

from .metadata import normalize_meta_value
from .utils import safe_str, utc_now_iso

load_dotenv()

THEME_TAXONOMY = [
    "Service quality",
    "Trust and safety",
    "Professional reliability",
    "Booking convenience",
    "Scheduling and availability",
    "Discovery of additional services",
    "Pricing transparency",
    "Post-service experience",
    "Home maintenance awareness",
    "Repeat booking motivation",
    "Reasons for not returning",
    "Alternative local providers",
    "Family and neighbour recommendations",
    "WhatsApp and offline workarounds",
    "Customer support and resolution",
    "Unmet household needs",
    "Other / unclear",
]

ALLOWED_SENTIMENTS = {"positive", "negative", "neutral", "mixed", "unknown"}


def _get_client():
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        return None, "GROQ_API_KEY is not set. AI classification is unavailable; non-AI features still work."
    try:
        from groq import Groq  # type: ignore
    except Exception as e:
        return None, f"groq package is not available: {e}"
    return Groq(api_key=api_key), None


def _model_name() -> str:
    return os.getenv("GROQ_MODEL", "openai/gpt-oss-120b").strip() or "openai/gpt-oss-120b"


def _extract_json_object(text: str) -> dict[str, Any]:
    text = (text or "").strip()
    if not text:
        raise ValueError("Empty LLM response")
    # direct JSON
    try:
        obj = json.loads(text)
        if isinstance(obj, dict):
            return obj
    except Exception:
        pass
    # fenced block
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, flags=re.DOTALL | re.IGNORECASE)
    if m:
        obj = json.loads(m.group(1))
        if isinstance(obj, dict):
            return obj
    # first {...} block
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        obj = json.loads(text[start : end + 1])
        if isinstance(obj, dict):
            return obj
    raise ValueError("Could not parse JSON object from LLM response")


def _clip_quote(quote: str, original_text: str, max_len: int = 280) -> str:
    q = safe_str(quote)
    orig = safe_str(original_text)
    if not q:
        # fallback to a short excerpt from original text
        return orig[:max_len]
    # keep quote grounded: if not found, still keep but mark by trimming; caller stores as-is
    if len(q) > max_len:
        q = q[: max_len - 3].rstrip() + "..."
    return q


def _normalize_confidence(value: Any) -> float:
    try:
        n = float(value)
    except Exception:
        return 0.0
    if n > 1.0 and n <= 100:
        n = n / 100.0
    return max(0.0, min(1.0, round(n, 3)))


def _normalize_theme(value: Any) -> str:
    t = safe_str(value)
    if not t:
        return "Other / unclear"
    # exact/ case-insensitive match
    for allowed in THEME_TAXONOMY:
        if t.lower() == allowed.lower():
            return allowed
    # allow emergent new themes (explicitly supported by PRD), but keep readable
    return t[:80]


def _normalize_sentiment(value: Any) -> str:
    s = safe_str(value).lower()
    if s in ALLOWED_SENTIMENTS:
        return s
    mapping = {
        "pos": "positive",
        "neg": "negative",
        "neu": "neutral",
        "mixed/neutral": "mixed",
    }
    return mapping.get(s, "unknown")


def _normalize_evidence_field(value: Any) -> dict[str, Any]:
    # Expected shape: {"type":"explicit|inferred|none","evidence_quote":"...","note":"..."}
    if isinstance(value, dict):
        t = safe_str(value.get("type")).lower()
        if t not in {"explicit", "inferred", "none"}:
            t = "none"
        return {
            "type": t,
            "evidence_quote": safe_str(value.get("evidence_quote")),
            "note": safe_str(value.get("note")),
        }
    # fallback if model returns string
    s = safe_str(value)
    if not s:
        return {"type": "none", "evidence_quote": "", "note": ""}
    return {"type": "inferred", "evidence_quote": "", "note": s[:280]}


def build_classification_prompt(record: dict[str, Any]) -> tuple[str, str]:
    system = (
        "You are a careful research analyst extracting evidence from public customer feedback about home services. "
        "Return ONLY valid JSON. Do not fabricate facts, URLs, locations, categories, or customer attributes. "
        "Use only the provided record. If information is missing, use empty string or 'unknown'. "
        "Distinguish explicit evidence from inferred behaviour. "
        "Dissatisfaction does NOT automatically mean the customer stopped booking. "
        "A positive review does NOT prove repeat booking. "
        "Do not recommend discounts/promotions/memberships."
    )

    taxonomy = "\n".join(f"- {t}" for t in THEME_TAXONOMY)
    user = f"""
Classify this record and extract structured fields.

Allowed initial themes (you may add a NEW concise theme only if clearly needed):
{taxonomy}

Record:
- record_id: {safe_str(record.get('record_id'))}
- source_platform: {safe_str(record.get('source_platform'))}
- original_url: {safe_str(record.get('original_url'))}
- publication_date: {safe_str(record.get('publication_date'))}
- service_category: {safe_str(record.get('service_category'))}
- city: {safe_str(record.get('city'))}
- language: {safe_str(record.get('language'))}
- original_text: {safe_str(record.get('original_text'))}

Return JSON with exactly these keys:
{{
  "primary_theme": "string",
  "secondary_theme": "string or empty",
  "themes": ["primary", "secondary/other if any"],
  "customer_need": "string",
  "motivation": "string",
  "pain_point": "string",
  "customer_expectation": "string",
  "behaviour_described": "string",
  "alternative_workaround": "string",
  "explicit_repeat_booking_evidence": {{"type":"explicit|inferred|none","evidence_quote":"string","note":"string"}},
  "explicit_non_return_evidence": {{"type":"explicit|inferred|none","evidence_quote":"string","note":"string"}},
  "repeat_non_return_signal": "explicit_repeat|explicit_non_return|inferred_repeat|inferred_non_return|none|unclear",
  "sentiment": "positive|negative|neutral|mixed|unknown",
  "relevant_service_category": "string or empty",
  "relevant_city": "string or empty",
  "evidence_quote": "short quote copied from original_text (or empty if insufficient context)",
  "confidence_score": 0.0,
  "confidence_rationale": "short reason",
  "insufficient_context": true,
  "classification_notes": "short note"
}}
""".strip()
    return system, user


def classify_record(record: dict[str, Any], client: Any = None) -> dict[str, Any]:
    """Classify a single record. Returns record merged with classification fields."""
    base = dict(record)
    base.setdefault("record_id", "")
    base.setdefault("original_url", "")
    base.setdefault("original_text", "")

    if client is None:
        client, err = _get_client()
        if err:
            return {
                **base,
                "classification_status": "skipped",
                "classification_error": err,
                "classified_at": utc_now_iso(),
            }

    system, user = build_classification_prompt(base)
    model = _model_name()

    last_err = None
    for attempt in range(2):
        try:
            resp = client.chat.completions.create(
                model=model,
                temperature=0.1 if attempt == 0 else 0,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user + ("" if attempt == 0 else "\n\nIMPORTANT: Return valid JSON only.")},
                ],
                response_format={"type": "json_object"},
            )
            content = resp.choices[0].message.content or ""
            obj = _extract_json_object(content)

            themes = obj.get("themes")
            if not isinstance(themes, list):
                themes = []
            themes = [ _normalize_theme(t) for t in themes if safe_str(t)]
            primary = _normalize_theme(obj.get("primary_theme"))
            secondary = _normalize_theme(obj.get("secondary_theme")) if safe_str(obj.get("secondary_theme")) else ""
            if primary not in themes:
                themes.insert(0, primary)
            # dedupe while preserving order
            seen = set()
            norm_themes = []
            for t in themes:
                k = t.lower()
                if k in seen or not t:
                    continue
                seen.add(k)
                norm_themes.append(t)
            if not norm_themes:
                norm_themes = [primary]

            evidence_quote = _clip_quote(safe_str(obj.get("evidence_quote")), safe_str(base.get("original_text")))
            result = {
                **base,
                "primary_theme": primary,
                "secondary_theme": secondary if secondary and secondary.lower() != primary.lower() else "",
                "themes": norm_themes,
                "customer_need": safe_str(obj.get("customer_need")),
                "motivation": safe_str(obj.get("motivation")),
                "pain_point": safe_str(obj.get("pain_point")),
                "customer_expectation": safe_str(obj.get("customer_expectation")),
                "behaviour_described": safe_str(obj.get("behaviour_described")),
                "alternative_workaround": safe_str(obj.get("alternative_workaround")),
                "explicit_repeat_booking_evidence": _normalize_evidence_field(obj.get("explicit_repeat_booking_evidence")),
                "explicit_non_return_evidence": _normalize_evidence_field(obj.get("explicit_non_return_evidence")),
                "repeat_non_return_signal": safe_str(obj.get("repeat_non_return_signal")) or "unclear",
                "sentiment": _normalize_sentiment(obj.get("sentiment")),
                "relevant_service_category": normalize_meta_value(obj.get("relevant_service_category")) or normalize_meta_value(base.get("service_category")),
                "relevant_city": normalize_meta_value(obj.get("relevant_city")) or normalize_meta_value(base.get("city")),
                "evidence_quote": evidence_quote,
                "confidence_score": _normalize_confidence(obj.get("confidence_score")),
                "confidence_rationale": safe_str(obj.get("confidence_rationale")),
                "insufficient_context": bool(obj.get("insufficient_context", False)),
                "classification_notes": safe_str(obj.get("classification_notes")),
                "classification_status": "classified",
                "classification_error": "",
                "classified_at": utc_now_iso(),
                "classification_model": model,
            }
            return result
        except Exception as e:
            last_err = str(e)

    return {
        **base,
        "classification_status": "error",
        "classification_error": last_err or "Unknown classification error",
        "classified_at": utc_now_iso(),
        "classification_model": model,
    }


def classify_records(records: list[dict[str, Any]], max_records: int | None = None, progress_callback=None) -> list[dict[str, Any]]:
    """Classify multiple records. Reuses one client."""
    client, err = _get_client()
    if err:
        return [{**dict(r), "classification_status": "skipped", "classification_error": err, "classified_at": utc_now_iso()} for r in records]

    items = records if max_records is None else records[:max_records]
    out: list[dict[str, Any]] = []
    total = len(items)
    for i, rec in enumerate(items, start=1):
        out.append(classify_record(rec, client=client))
        if progress_callback:
            try:
                progress_callback(i, total)
            except Exception:
                pass
    return out
