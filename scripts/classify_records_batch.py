"""Batch-classify public feedback records with Groq.

This is a utility for preparing a fully classified dataset for the discovery
engine. It intentionally uses small batches to stay within provider limits and
keeps the original record fields untouched.
"""

from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path
from typing import Any

import pandas as pd
from dotenv import load_dotenv

from src.classification import (
    _clip_quote,
    _extract_json_object,
    _normalize_confidence,
    _normalize_evidence_field,
    _normalize_sentiment,
    _normalize_theme,
    THEME_TAXONOMY,
)
from src.cleaning import clean_records
from src.metadata import normalize_meta_value
from src.utils import safe_str, utc_now_iso

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env", override=True)

SYSTEM = (
    "You are a careful research analyst extracting evidence from public customer feedback about home services. "
    "Return ONLY valid JSON. Use only the supplied records. Never invent facts, URLs, locations, categories, "
    "or customer attributes. If information is missing, use an empty string or 'unknown'. "
    "Distinguish explicit evidence from inference. Dissatisfaction does not automatically mean the customer stopped "
    "booking; positive feedback does not prove repeat booking. Do not recommend discounts, promotions or memberships."
)

TAXONOMY = "\n".join(f"- {t}" for t in THEME_TAXONOMY)


def _load_clean_records(raw_path: Path) -> list[dict[str, Any]]:
    df = pd.read_csv(raw_path)
    records = df.to_dict(orient="records")
    cleaned, _ = clean_records(records)
    return cleaned


def _build_prompt(records: list[dict[str, Any]]) -> str:
    payload = []
    for r in records:
        payload.append(
            {
                "record_id": safe_str(r.get("record_id")),
                "source_platform": safe_str(r.get("source_platform")),
                "publication_date": safe_str(r.get("publication_date")),
                "service_category": safe_str(r.get("service_category")),
                "city": safe_str(r.get("city")),
                "original_text": safe_str(r.get("original_text")),
            }
        )
    return f"""
Classify these {len(payload)} records.

Allowed themes (you may add a new concise theme only if clearly needed):
{TAXONOMY}

Return a JSON object with one key: "records" — an array with one object per input record, in the same order.
Each object must contain exactly these keys:
{{
  "record_id": "same record_id as input",
  "primary_theme": "string",
  "secondary_theme": "string or empty",
  "themes": ["primary", "secondary/other if any"],
  "customer_need": "short string",
  "pain_point": "short string",
  "sentiment": "positive|negative|neutral|mixed|unknown",
  "repeat_non_return_signal": "explicit_repeat|explicit_non_return|inferred_repeat|inferred_non_return|none|unclear",
  "explicit_repeat_booking_evidence": {{"type":"explicit|inferred|none","evidence_quote":"string","note":"string"}},
  "explicit_non_return_evidence": {{"type":"explicit|inferred|none","evidence_quote":"string","note":"string"}},
  "evidence_quote": "short quote copied from original_text, or empty if insufficient",
  "confidence_score": 0.0,
  "confidence_rationale": "short reason",
  "insufficient_context": true,
  "classification_notes": "short note"
}}

Records:
{json.dumps(payload, ensure_ascii=False)}
""".strip()


def _normalize_result(item: dict[str, Any], source: dict[str, Any], model: str) -> dict[str, Any]:
    themes = item.get("themes")
    if not isinstance(themes, list):
        themes = []
    themes = [_normalize_theme(t) for t in themes if safe_str(t)]
    primary = _normalize_theme(item.get("primary_theme"))
    secondary = _normalize_theme(item.get("secondary_theme")) if safe_str(item.get("secondary_theme")) else ""
    if primary not in themes:
        themes.insert(0, primary)
    seen = set()
    norm_themes = []
    for theme in themes:
        key = theme.lower()
        if not theme or key in seen:
            continue
        seen.add(key)
        norm_themes.append(theme)
    if not norm_themes:
        norm_themes = [primary]

    return {
        **source,
        "primary_theme": primary,
        "secondary_theme": secondary if secondary and secondary.lower() != primary.lower() else "",
        "themes": norm_themes,
        "customer_need": safe_str(item.get("customer_need")),
        "motivation": "",
        "pain_point": safe_str(item.get("pain_point")),
        "customer_expectation": "",
        "behaviour_described": "",
        "alternative_workaround": "",
        "explicit_repeat_booking_evidence": _normalize_evidence_field(item.get("explicit_repeat_booking_evidence")),
        "explicit_non_return_evidence": _normalize_evidence_field(item.get("explicit_non_return_evidence")),
        "repeat_non_return_signal": safe_str(item.get("repeat_non_return_signal")) or "unclear",
        "sentiment": _normalize_sentiment(item.get("sentiment")),
        "service_category": normalize_meta_value(source.get("service_category")),
        "city": normalize_meta_value(source.get("city")),
        "relevant_service_category": normalize_meta_value(source.get("service_category")),
        "relevant_city": normalize_meta_value(source.get("city")),
        "evidence_quote": _clip_quote(safe_str(item.get("evidence_quote")), safe_str(source.get("original_text"))),
        "confidence_score": _normalize_confidence(item.get("confidence_score")),
        "confidence_rationale": safe_str(item.get("confidence_rationale")),
        "insufficient_context": bool(item.get("insufficient_context", False)),
        "classification_notes": safe_str(item.get("classification_notes")),
        "classification_status": "classified",
        "classification_error": "",
        "classified_at": utc_now_iso(),
        "classification_model": model,
    }


def classify_batch(client, records: list[dict[str, Any]], model: str) -> list[dict[str, Any]]:
    prompt = _build_prompt(records)
    last_err = None
    max_tokens = max(1800, 700 + len(records) * 650)
    for attempt in range(4):
        try:
            resp = client.chat.completions.create(
                model=model,
                temperature=0.1,
                max_tokens=max_tokens,
                messages=[
                    {"role": "system", "content": SYSTEM},
                    {"role": "user", "content": prompt + ("\n\nReturn valid JSON only." if attempt else "")},
                ],
                response_format={"type": "json_object"},
            )
            obj = _extract_json_object(resp.choices[0].message.content or "")
            items = obj.get("records")
            if not isinstance(items, list):
                raise ValueError("Response missing records array")
            by_id = {safe_str(i.get("record_id")): i for i in items if isinstance(i, dict)}
            out = []
            missing = []
            for rec in records:
                item = by_id.get(safe_str(rec.get("record_id")))
                if not item:
                    missing.append(rec)
                    continue
                out.append(_normalize_result(item, rec, model))
            usage = getattr(resp, "usage", None)
            if usage is not None:
                print(
                    f"  tokens prompt={getattr(usage,'prompt_tokens',None)} "
                    f"completion={getattr(usage,'completion_tokens',None)} "
                    f"total={getattr(usage,'total_tokens',None)}",
                    flush=True,
                )
            if missing:
                print(f"  retrying {len(missing)} missing record(s) one by one", flush=True)
                for rec in missing:
                    out.extend(classify_batch(client, [rec], model))
            return out
        except Exception as exc:  # noqa: BLE001 - provider errors vary
            last_err = exc
            message = str(exc)
            wait = 20 * (attempt + 1)
            print(f"  batch error (attempt {attempt + 1}/4): {message[:240]}", flush=True)
            if "429" in message or "rate limit" in message.lower():
                time.sleep(wait)
            else:
                time.sleep(3)
    raise RuntimeError(f"Batch failed: {last_err}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=str(ROOT / "data/raw/all_public_reviews.csv"))
    parser.add_argument("--output-json", default=str(ROOT / "data/processed/records_classified.json"))
    parser.add_argument("--output-csv", default=str(ROOT / "data/processed/records_classified.csv"))
    parser.add_argument("--batch-size", type=int, default=5)
    parser.add_argument("--limit", type=int, default=0, help="Optional cap for a trial run")
    parser.add_argument("--delay", type=float, default=30.0, help="Seconds between batches (TPM safety)")
    parser.add_argument("--resume", action="store_true", help="Reuse classified records from output JSON")
    args = parser.parse_args()

    raw_path = Path(args.input)
    out_json = Path(args.output_json)
    out_csv = Path(args.output_csv)
    out_json.parent.mkdir(parents=True, exist_ok=True)

    records = _load_clean_records(raw_path)
    if args.resume and out_json.exists():
        existing = {str(r.get("record_id")): r for r in json.loads(out_json.read_text(encoding="utf-8"))}
        records = [existing.get(str(r.get("record_id")), r) for r in records]

    todo = [r for r in records if r.get("classification_status") != "classified"]
    if args.limit:
        todo = todo[: args.limit]

    if not todo:
        print("Nothing to classify.")
        return

    from groq import Groq

    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("GROQ_API_KEY is not set")
    client = Groq(api_key=api_key)
    model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b").strip() or "openai/gpt-oss-120b"

    print(f"Classifying {len(todo)} record(s) in batches of {args.batch_size} with {model}", flush=True)
    classified: dict[str, dict[str, Any]] = {}
    failures: list[dict[str, Any]] = []

    def save_checkpoint() -> list[dict[str, Any]]:
        merged = [classified.get(str(rec.get("record_id")), rec) for rec in records]
        out_json.write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")
        pd.DataFrame(merged).to_csv(out_csv, index=False, encoding="utf-8-sig")
        done = sum(1 for r in merged if r.get("classification_status") == "classified")
        print(f"  checkpoint: classified={done}/{len(merged)}", flush=True)
        return merged

    for start in range(0, len(todo), args.batch_size):
        batch = todo[start : start + args.batch_size]
        print(f"Batch {start // args.batch_size + 1}: {len(batch)} record(s)", flush=True)
        try:
            results = classify_batch(client, batch, model)
            classified.update({str(r["record_id"]): r for r in results})
        except Exception as exc:  # keep going; retry failures at the end
            print(f"  batch skipped: {str(exc)[:240]}", flush=True)
            failures.extend(batch)
        save_checkpoint()
        if start + args.batch_size < len(todo):
            time.sleep(max(0.0, args.delay))

    if failures:
        print(f"Retrying {len(failures)} failed record(s) individually...", flush=True)
        remaining = []
        for rec in failures:
            try:
                results = classify_batch(client, [rec], model)
                classified.update({str(r["record_id"]): r for r in results})
            except Exception as exc:
                print(f"  still failing {rec.get('record_id')}: {str(exc)[:180]}", flush=True)
                remaining.append(rec)
            time.sleep(5)
        failures = remaining
        save_checkpoint()

    merged = save_checkpoint()
    done = sum(1 for r in merged if r.get("classification_status") == "classified")
    print(f"Saved {len(merged)} records; classified={done}; failed={len(failures)}", flush=True)
    if failures:
        print("Failed IDs:", ", ".join(str(r.get("record_id")) for r in failures), flush=True)


if __name__ == "__main__":
    main()
