from __future__ import annotations

import json
import os
from collections import Counter, defaultdict
from typing import Any

from dotenv import load_dotenv

from .utils import safe_str, utc_now_iso

load_dotenv()


def _get_client():
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        return None, "GROQ_API_KEY is not set."
    try:
        from groq import Groq  # type: ignore
    except Exception as e:
        return None, f"groq package not available: {e}"
    return Groq(api_key=api_key), None


def _model_name() -> str:
    return os.getenv("GROQ_MODEL", "openai/gpt-oss-120b").strip() or "openai/gpt-oss-120b"


def generate_theme_insights(records: list[dict[str, Any]], max_insights: int = 8) -> list[dict[str, Any]]:
    """Generate evidence-backed insight candidates by grouping classified records.
    This is a deterministic first pass (no hallucinated quotes) used when LLM is unavailable or as baseline.
    """
    classified = [r for r in records if safe_str(r.get("classification_status")) == "classified"]
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in classified:
        theme = safe_str(r.get("primary_theme")) or "Other / unclear"
        groups[theme].append(r)

    insights = []
    ranked = [
        (theme, items)
        for theme, items in sorted(groups.items(), key=lambda kv: len(kv[1]), reverse=True)
        if theme != "Other / unclear"
    ]
    for theme, items in ranked[:max_insights]:
        sources = sorted({safe_str(r.get("source_platform")) for r in items if safe_str(r.get("source_platform"))})
        urls = [safe_str(r.get("original_url")) for r in items if safe_str(r.get("original_url"))]
        cats = sorted({safe_str(r.get("service_category")) for r in items if safe_str(r.get("service_category"))})
        cities = sorted({safe_str(r.get("city")) for r in items if safe_str(r.get("city"))})
        quotes = []
        for r in items:
            q = safe_str(r.get("evidence_quote")) or safe_str(r.get("cleaned_text"))[:180]
            url = safe_str(r.get("original_url"))
            if q:
                quotes.append({"quote": q, "url": url, "record_id": safe_str(r.get("record_id"))})
            if len(quotes) >= 3:
                break
        pain_points = [safe_str(r.get("pain_point")) for r in items if safe_str(r.get("pain_point"))]
        needs = [safe_str(r.get("customer_need")) for r in items if safe_str(r.get("customer_need"))]
        common_pain = Counter(pain_points).most_common(1)[0][0] if pain_points else ""
        common_need = Counter(needs).most_common(1)[0][0] if needs else ""
        signals = Counter([safe_str(r.get("repeat_non_return_signal")) or "unclear" for r in items])

        insights.append({
            "insight_id": f"ins_{abs(hash(theme)) % 10**8}",
            "title": f"{theme}: recurring customer signal",
            "theme": theme,
            "customer_problem_or_pattern": common_pain or common_need or f"Recurring feedback pattern related to {theme.lower()}",
            "explanation": (
                f"Based on {len(items)} classified record(s) from {len(sources)} source(s), customers mention issues/needs related to '{theme}'. "
                f"Common pain point: {common_pain or 'not clearly stated'}. Common need: {common_need or 'not clearly stated'}. "
                "This is an evidence-backed pattern summary, not a confirmed causal explanation."
            ),
            "supporting_quotes": quotes,
            "source_urls": urls[:10],
            "record_count": len(items),
            "unique_source_count": len(sources),
            "service_categories": cats,
            "cities": cities,
            "confidence_level": "medium" if len(items) >= 3 and len(sources) >= 2 else "low",
            "contradictory_evidence": "Some records in the same theme may show positive experiences; review record-level sentiment before acting.",
            "data_limitations": "Based on available public feedback only; sample may be biased toward vocal users. No private retention data used.",
            "potential_product_opportunity": "Validate this pattern with primary research and design an experience intervention that reduces the identified friction.",
            "relationship_to_90_day_repeat": "Hypothesis: reducing this friction may improve likelihood of another qualifying booking within 90 days (requires validation).",
            "evidence_label": "Observed evidence" if len(items) >= 2 else "AI-generated hypothesis",
            "repeat_non_return_signals": dict(signals),
            "generated_at": utc_now_iso(),
            "generator": "heuristic_theme_grouping",
        })
    return insights


def llm_enrich_insight(insight: dict[str, Any], records: list[dict[str, Any]]) -> dict[str, Any]:
    """Optionally enrich an insight using LLM, grounded only on provided evidence."""
    client, err = _get_client()
    if err:
        return {**insight, "llm_enrichment_status": "skipped", "llm_enrichment_error": err}

    evidence = []
    for q in insight.get("supporting_quotes", [])[:5]:
        evidence.append({"quote": q.get("quote", ""), "url": q.get("url", ""), "record_id": q.get("record_id", "")})
    prompt = {
        "task": "Rewrite this insight to be clearer for a product manager. Do not add facts not present in evidence.",
        "rules": [
            "No fabricated stats, quotes, or URLs.",
            "Distinguish observed evidence from hypothesis.",
            "Do not claim causation or actual retention impact.",
            "Keep it concise."
        ],
        "insight": {
            "title": insight.get("title"),
            "theme": insight.get("theme"),
            "customer_problem_or_pattern": insight.get("customer_problem_or_pattern"),
            "record_count": insight.get("record_count"),
            "unique_source_count": insight.get("unique_source_count"),
            "service_categories": insight.get("service_categories"),
            "cities": insight.get("cities"),
            "repeat_non_return_signals": insight.get("repeat_non_return_signals"),
        },
        "evidence": evidence,
    }
    try:
        resp = client.chat.completions.create(
            model=_model_name(),
            temperature=0.1,
            messages=[
                {"role": "system", "content": "You are a careful product research assistant. Return ONLY valid JSON. Never fabricate evidence."},
                {"role": "user", "content": "Return JSON with keys: explanation, potential_product_opportunity, relationship_to_90_day_repeat, contradictory_evidence, data_limitations, confidence_rationale.\n\n" + json.dumps(prompt, ensure_ascii=False)},
            ],
            response_format={"type": "json_object"},
        )
        content = resp.choices[0].message.content or "{}"
        obj = json.loads(content)
        out = dict(insight)
        for k in ["explanation", "potential_product_opportunity", "relationship_to_90_day_repeat", "contradictory_evidence", "data_limitations"]:
            if safe_str(obj.get(k)):
                out[k] = safe_str(obj.get(k))
        out["confidence_rationale"] = safe_str(obj.get("confidence_rationale"))
        out["llm_enrichment_status"] = "enriched"
        out["llm_enrichment_error"] = ""
        return out
    except Exception as e:
        return {**insight, "llm_enrichment_status": "error", "llm_enrichment_error": str(e)[:200]}
