"""Generate the submission deck and AI Evidence Log.

The output is HTML rendered to PDF with headless Chrome. This keeps the
artifacts reproducible from the same evidence used by the Streamlit apps.
"""

from __future__ import annotations

import html
import json
import os
import shutil
import subprocess
from collections import Counter
from pathlib import Path
from typing import Any

import pandas as pd

from src.evidence_log import evaluate_golden, load_corrections, load_golden_labels
from src.insights import generate_theme_insights
from src.metadata import normalize_meta_value


ROOT = Path(__file__).resolve().parents[1]
RECORDS_PATH = ROOT / "data/processed/records_classified.json"
SEED_JSON_PATH = ROOT / "data/seed/records_classified.json"
SEED_CSV_PATH = ROOT / "data/seed/records_classified.csv"
DOCS = ROOT / "docs"
CHROME = Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe")

DISCOVERY_URL = "https://home-service-intelligence-uudbkzwapptfkrahfbtvvps.streamlit.app/"
MVP_URL = "https://home-service-intelligence-ehmdyfrmbwncutuyougjeb.streamlit.app/"
REPO_URL = "https://github.com/punitpandey7/home-service-intelligence"
EVIDENCE_URL = f"{REPO_URL}/blob/main/docs/AI_Evidence_Log.pdf"
SURVEY_URL = f"{REPO_URL}/blob/main/docs/survey_synthesis.md"


def esc(value: Any) -> str:
    return html.escape(str(value if value is not None else ""))


def pct(n: int, d: int) -> str:
    return f"{round(100 * n / d)}%" if d else "0%"


def short_url(url: str, max_len: int = 72) -> str:
    url = str(url or "")
    return url if len(url) <= max_len else url[: max_len - 3] + "..."


def load_records() -> list[dict[str, Any]]:
    if not RECORDS_PATH.exists():
        raise SystemExit(f"Missing classified records: {RECORDS_PATH}")
    return json.loads(RECORDS_PATH.read_text(encoding="utf-8"))


def clean_record(rec: dict[str, Any]) -> dict[str, Any]:
    """Keep public evidence fields, drop reviewer names and local-only metadata."""
    drop = {"reviewer", "dataset_file"}
    cleaned = {k: v for k, v in rec.items() if k not in drop}
    for field in [
        "source_platform",
        "service_category",
        "city",
        "language",
        "source_type",
        "relevant_service_category",
        "relevant_city",
    ]:
        if field in cleaned:
            cleaned[field] = normalize_meta_value(cleaned.get(field))
    return cleaned


def write_seed(records: list[dict[str, Any]]) -> None:
    seed = [clean_record(r) for r in records]
    SEED_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    SEED_JSON_PATH.write_text(json.dumps(seed, ensure_ascii=False, indent=2), encoding="utf-8")
    pd.DataFrame(seed).to_csv(SEED_CSV_PATH, index=False, encoding="utf-8-sig")


def pick_examples(
    records: list[dict[str, Any]], limit: int = 6, prefer_negative: bool = False
) -> list[dict[str, Any]]:
    priority_themes = {
        "Service quality",
        "Customer support and resolution",
        "Pricing transparency",
        "Professional reliability",
        "Scheduling and availability",
    }

    def rank(rec: dict[str, Any]) -> tuple[int, int, str]:
        sentiment = str(rec.get("sentiment") or "").lower()
        theme = str(rec.get("primary_theme") or "").strip()
        negative = sentiment in {"negative", "mixed"}
        return (0 if theme in priority_themes else 1, 0 if negative else 1, theme)

    examples = []
    seen = set()
    for rec in sorted(records, key=rank):
        quote = str(rec.get("evidence_quote") or "").strip()
        url = str(rec.get("original_url") or "").strip()
        theme = str(rec.get("primary_theme") or "").strip()
        sentiment = str(rec.get("sentiment") or "").lower()
        if not quote or not url or theme in seen or theme == "Other / unclear":
            continue
        if prefer_negative and sentiment not in {"negative", "mixed"}:
            continue
        if len(quote) < 30 or len(quote) > 260:
            continue
        seen.add(theme)
        examples.append(rec)
        if len(examples) >= limit:
            break
    if len(examples) < limit:
        for rec in records:
            if len(examples) >= limit:
                break
            if rec in examples:
                continue
            quote = str(rec.get("evidence_quote") or "").strip()
            if quote and str(rec.get("original_url") or "").strip():
                examples.append(rec)
    return examples


def build_deck_html(records: list[dict[str, Any]], golden: list[dict[str, Any]], corrections: list[dict[str, Any]]) -> str:
    df = pd.DataFrame(records)
    classified = df[df["classification_status"].fillna("") == "classified"].copy()
    n_total = len(df)
    n_classified = len(classified)
    theme_counts = Counter(classified["primary_theme"].fillna("Other / unclear").astype(str))
    top_themes = theme_counts.most_common(7)
    max_theme = max((c for _, c in top_themes), default=1)

    source_counts = Counter(df["source_platform"].fillna("unknown").astype(str))
    source_text = " · ".join(f"{esc(k)} {v}" for k, v in source_counts.most_common())

    eval_result = evaluate_golden(records, golden)
    theme_rate = eval_result.get("theme_agreement_rate")
    theme_rate_text = f"{round(theme_rate * 100)}%" if theme_rate is not None else "n/a"
    sentiment_rate = eval_result.get("sentiment_agreement_rate")
    sentiment_rate_text = f"{round(sentiment_rate * 100)}%" if sentiment_rate is not None else "n/a"

    survey = pd.read_csv(ROOT / "docs/survey_responses.csv")
    survey_n = len(survey)
    q7 = survey.iloc[:, 7].fillna("").astype(str)
    repeat_yes = int(q7.str.strip().str.lower().eq("yes").sum())
    repeat_no = int(q7.str.strip().str.lower().eq("no").sum())
    repeat_not_sure = int(q7.str.strip().str.lower().eq("not sure").sum())
    q6 = survey.iloc[:, 6].fillna("").astype(str)
    local_provider = int(q6.str.lower().str.contains("local provider").sum())
    no_need = int(q6.str.lower().str.contains("no additional service").sum())

    # Genuine, anonymised survey responses. These are survey quotes, not interviews.
    survey_quotes = [
        (str(survey.iloc[2, 8]), "Survey respondent · Salon · 2–3 bookings"),
        (str(survey.iloc[4, 8]), "Survey respondent · Cleaning · 1 booking"),
        (str(survey.iloc[2, 11]), "What would help · Survey respondent"),
    ]
    survey_quote_html = '<div class="quote-row">'
    for text, meta in survey_quotes:
        survey_quote_html += f"""
        <div class="quote">
          <div class="quote-text">&ldquo;{esc(text)}&rdquo;</div>
          <div class="quote-meta">{esc(meta)}</div>
        </div>"""
    survey_quote_html += "</div>"

    examples = pick_examples(records, 3, prefer_negative=True)
    quote_html = ""
    for ex in examples[:3]:
        quote_html += f"""
        <div class="quote">
          <div class="quote-mark">“</div>
          <div class="quote-text">{esc(ex.get('evidence_quote'))}</div>
          <div class="quote-meta">{esc(ex.get('primary_theme'))} · {esc(ex.get('source_platform'))} · {esc(str(ex.get('record_id'))[:22])}</div>
        </div>"""

    theme_bars = ""
    for theme, count in top_themes:
        width = max(4, round(100 * count / max_theme))
        theme_bars += f"""
        <div class="bar-row">
          <div class="bar-label">{esc(theme)}</div>
          <div class="bar-track"><div class="bar-fill" style="width:{width}%"></div></div>
          <div class="bar-count">{count}</div>
        </div>"""

    data_pills = "".join(
        f'<span class="pill">{esc(name)} <strong>{count}</strong></span>'
        for name, count in source_counts.most_common()
    )

    slides = f"""
<section class="slide cover">
  <div class="cover-top">
    <div class="kicker">URBAN COMPANY · CUSTOMER GROWTH</div>
    <div class="cover-title">The service ends.<br>The next decision begins.</div>
    <div class="cover-sub">An evidence-led discovery engine and a calm next-step MVP for home-care customers.</div>
  </div>
  <div class="cover-links">
    <a href="{DISCOVERY_URL}">Discovery engine</a>
    <a href="{MVP_URL}">Home Care Plan Assistant</a>
    <a href="{EVIDENCE_URL}">AI Evidence Log</a>
    <a href="{REPO_URL}">Project repository</a>
  </div>
  <div class="cover-foot">Public data only · No private bookings, transactions or customer contact · 13 Dec 2026</div>
</section>

<section class="slide">
  <div class="slide-kicker">01 · THE OUTCOME</div>
  <h1>A second qualifying booking in 90 days — but only when it is the right next step</h1>
  <div class="metric-grid">
    <div class="metric-card accent"><div class="metric-label">North Star</div><div class="metric-value">90-day repeat</div><div class="metric-copy">% of customers with another qualifying completed booking within 90 days of an anchor booking.</div></div>
    <div class="metric-card"><div class="metric-label">Leading indicator</div><div class="metric-value">A clear next step</div><div class="metric-copy">The customer recognises a real need and feels confident about what to do next — including “nothing now”.</div></div>
    <div class="metric-card"><div class="metric-label">Product outcome</div><div class="metric-value">Useful plan</div><div class="metric-copy">A next-step plan is understood, judged useful, and does not create an unnecessary service push.</div></div>
    <div class="metric-card"><div class="metric-label">Guardrails</div><div class="metric-value">No pressure</div><div class="metric-copy">Unsupported-claim rate, unnecessary-recommendation rate, confusion/trust and privacy.</div></div>
  </div>
  <div class="callout">More bookings is not the same as a better next step. The metric tree keeps that distinction visible.</div>
</section>

<section class="slide">
  <div class="slide-kicker">02 · AI DISCOVERY ENGINE</div>
  <h1>From 189 public posts to traceable evidence in five moves</h1>
  <div class="pipeline">
    <div class="step"><span>1</span><strong>Collect</strong><small>189 public posts<br>{source_text}</small></div>
    <div class="arrow">→</div>
    <div class="step"><span>2</span><strong>Clean</strong><small>170 usable after dedupe<br>original text kept</small></div>
    <div class="arrow">→</div>
    <div class="step"><span>3</span><strong>Classify</strong><small>{n_classified} records labelled<br>theme · need · pain · signal</small></div>
    <div class="arrow">→</div>
    <div class="step"><span>4</span><strong>Search &amp; synthesise</strong><small>semantic retrieval<br>evidence-backed insights</small></div>
    <div class="arrow">→</div>
    <div class="step"><span>5</span><strong>Audit</strong><small>source URL + quote<br>golden labels + corrections</small></div>
  </div>
  <div class="two-col">
    <div><h3>What makes it defensible</h3><ul class="tight"><li>Every claim can be traced back to a public record and its URL.</li><li>AI labels are treated as hypotheses, not facts.</li><li>Insufficient context is allowed; the engine can abstain.</li></ul></div>
    <div><h3>What it is not</h3><ul class="tight"><li>Not a private UC analytics tool.</li><li>Not a booking or pricing engine.</li><li>Not proof of prevalence or causation.</li></ul></div>
  </div>
  <div class="slide-link">Test it: <a href="{DISCOVERY_URL}">{DISCOVERY_URL}</a></div>
</section>

<section class="slide">
  <div class="slide-kicker">03 · WHAT THE PUBLIC EVIDENCE SAYS</div>
  <h1>Complaints cluster around service quality, price clarity, reliability and support</h1>
  <div class="chart">{theme_bars}</div>
  <div class="caption">Primary theme, {n_classified} classified records. Counts describe this public sample; they are not market prevalence.</div>
  <div class="quote-row">{quote_html}</div>
  <div class="callout small">Public reviews over-represent vocal users and complaints. They show what can go wrong, not how often it happens.</div>
</section>

<section class="slide">
  <div class="slide-kicker">04 · PRIMARY RESEARCH</div>
  <h1>Nine survey responses point to convenience — and a real gap after the service</h1>
  <div class="stat-row">
    <div class="stat"><div class="stat-num">{survey_n}</div><div class="stat-lab">responses<br><span>24 Nov – 9 Dec</span></div></div>
    <div class="stat"><div class="stat-num">{repeat_yes}</div><div class="stat-lab">repeated within<br><span>90 days</span></div></div>
    <div class="stat"><div class="stat-num">{repeat_no}</div><div class="stat-lab">did not repeat<br><span>+ {repeat_not_sure} not sure</span></div></div>
    <div class="stat"><div class="stat-num">{local_provider + no_need}</div><div class="stat-lab">local provider or<br><span>no need</span></div></div>
  </div>
  {survey_quote_html}
  <div class="callout small"><strong>Also asked for:</strong> a proactive service calendar and better post-service handling. <strong>Directional only:</strong> {survey_n} responses, no interviews completed. Do not generalise to all customers. <a href="{SURVEY_URL}">Survey synthesis</a>.</div>
</section>

<section class="slide">
  <div class="slide-kicker">05 · TARGET SEGMENT &amp; PROBLEM</div>
  <h1>The moment to design for: “I just had a service — what now?”</h1>
  <div class="two-col wide">
    <div class="big-card">
      <div class="metric-label">Provisional segment</div>
      <h2>Urban households who completed a UC home service in the last 3–6 months</h2>
      <p>They are past the transaction, but not necessarily past the need. The next decision may be another service, a small fix, a follow-up — or nothing at all.</p>
    </div>
    <div class="big-card warm">
      <div class="metric-label">Problem hypothesis</div>
      <h2>Unclear next steps and support friction make the moment harder than it should be</h2>
      <p>When there is no need, a push to book feels wrong. When something is off, people need a clear, safe next step — not a sales funnel.</p>
    </div>
  </div>
  <div class="journey"><span>Book</span><b>→</b><span>Service delivered</span><b>→</b><span>Immediate check</span><b>→</b><span>“What next?”</span><b>→</b><span>Act · wait · escalate</span><b>→</b><span>Repeat or not</span></div>
  <div class="evidence-line"><strong>Evidence:</strong> public support/reliability/pricing complaints · survey asks for post-service handling and proactive planning · “no need” and “local quicker” as real non-repeat reasons.</div>
  <div class="callout">We are not claiming everyone wants more services. Sometimes the best recommendation is “nothing now”.</div>
</section>

<section class="slide">
  <div class="slide-kicker">06 · THE MVP</div>
  <h1>A calm plan assistant that can say: “nothing needed right now”</h1>
  <div class="mvp-grid">
    <div class="mvp-box">
      <div class="metric-label">Input</div>
      <p>Last service, rough date, household context, what is bothering them, and how they prefer to handle home care.</p>
    </div>
    <div class="mvp-arrow">→</div>
    <div class="mvp-box highlight">
      <div class="metric-label">Structured output</div>
      <ul class="tight"><li>2–4 practical next steps, with a reason and a priority.</li><li>A safety note when the issue could be urgent.</li><li>“No new service needed now” when the evidence does not support one.</li><li>Clarifying questions or abstention when context is thin.</li></ul>
    </div>
  </div>
  <div class="sample"><div class="sample-lab">Example of the intended tone</div>“Nothing urgent to do. If a real need shows up later, come back and we’ll help you decide the next step.”</div>
  <div class="callout small">No booking · no payments · no professional contact · no private UC data · no discounts, memberships or pricing advice.</div>
  <div class="slide-link">Try it: <a href="{MVP_URL}">{MVP_URL}</a></div>
</section>

<section class="slide">
  <div class="slide-kicker">07 &middot; MVP USER TESTING</div>
  <h1>Three UC customers tested the assistant with real home-service concerns</h1>
  <div class="metric-grid">
    <div class="metric-card accent"><div class="metric-label">Who tested</div><div class="metric-value">3 UC customers</div><div class="metric-copy">One survey participant, one neighbour and one residential-society member.</div></div>
    <div class="metric-card"><div class="metric-label">Task</div><div class="metric-value">Real concerns</div><div class="metric-copy">Describe a household issue and use the assistant to decide what to do next.</div></div>
  </div>
  <div class="callout"><strong>Result:</strong> All three were able to use the MVP. Examples included unusual AC noise and kitchen water leakage.</div>
  <div class="callout small"><strong>What we heard:</strong> Suggestions felt useful when they matched the problem. Users valued a genuine &quot;no action needed now&quot; outcome. Next: more issue-specific guidance and clearer wait/no-action explanations.</div>
  <div class="callout small"><strong>Scope:</strong> Three small usability checks, not a measure of booking conversion. No booking outcome was tracked.</div>
</section>

<section class="slide">
  <div class="slide-kicker">08 · SUCCESS METRICS</div>
  <h1>Measure the quality of the next step, not just the number of bookings</h1>
  <div class="metric-grid four">
    <div class="metric-card"><div class="metric-label">Product</div><div class="metric-value">Clear plan</div><div class="metric-copy">% of users who get a next-step plan they understand and judge useful.</div></div>
    <div class="metric-card"><div class="metric-label">AI / agent</div><div class="metric-value">Grounded</div><div class="metric-copy">Evidence-support and unsupported-claim rates; correct path/tool selection and abstention on the evaluation set.</div></div>
    <div class="metric-card"><div class="metric-label">Business</div><div class="metric-value">Repeat</div><div class="metric-copy">90-day repeat qualifying booking rate — requires private UC data; not claimed here.</div></div>
    <div class="metric-card"><div class="metric-label">Welfare</div><div class="metric-value">No harm</div><div class="metric-copy">Unnecessary recommendation rate; confusion/trust; unsafe-advice rate.</div></div>
  </div>
  <div class="target-box"><strong>Proposed targets to validate, not results:</strong> ≥80% task completion · ≥90% correct path selection and abstention on the evaluation set · &lt;10% unnecessary recommendations in user tests · no unsafe advice.</div>
  <div class="callout small">Golden-label agreement so far: theme {theme_rate_text} · sentiment {sentiment_rate_text} across {eval_result.get('evaluated', 0)} matched labels. This is a lightweight signal, not an accuracy study.</div>
</section>

<section class="slide closing">
  <div class="slide-kicker">09 · RISKS &amp; NEXT STEPS</div>
  <h1>The honest risks are weak evidence, wrong advice and false confidence</h1>
  <div class="risk-grid">
    <div><strong>Biased public sample</strong><span>Mitigate with source links, stated limits and primary research.</span></div>
    <div><strong>AI overclaim / hallucination</strong><span>Ground every insight in quotes and URLs; allow abstention; log corrections.</span></div>
    <div><strong>Unnecessary recommendations</strong><span>Need-check, “nothing now” path and welfare guardrails.</span></div>
    <div><strong>Limited research &amp; metadata</strong><span>9 survey responses, 3 small usability checks and missing city/category; do not overgeneralise.</span></div>
  </div>
  <div class="next-row">
    <div><span class="next-num">1</span> Make guidance more issue-specific.</div>
    <div><span class="next-num">2</span> Expand survey, interview and usability evidence.</div>
    <div><span class="next-num">3</span> Measure booking outcomes only with appropriate data.</div>
  </div>
  <div class="closing-links">Supporting evidence: <a href="{EVIDENCE_URL}">AI Evidence Log</a> · <a href="{SURVEY_URL}">Survey synthesis</a> · <a href="{DISCOVERY_URL}">Discovery engine</a></div>
  <div class="closing-line">The goal is not to push a booking. It is to help someone make a good next decision.</div>
</section>
"""

    css = """
    @page { size: 16in 9in; margin: 0; }
    * { box-sizing: border-box; }
    body { margin:0; padding:0; background:#e9e4dc; font-family: "Segoe UI", Arial, sans-serif; color:#17212b; }
    .slide { position:relative; width:16in; height:9in; padding:50px 64px 48px; background:#fbfaf7; page-break-after:always; overflow:hidden; }
    .slide:last-child { page-break-after:auto; }
    .slide:before { content:""; position:absolute; left:0; top:0; width:100%; height:7px; background:#0f766e; }
    .cover { background:#102a2a; color:#fbfaf7; padding:54px 60px; }
    .cover:before { background:#f59e0b; height:10px; }
    .cover:after { content:""; position:absolute; right:-90px; bottom:-130px; width:420px; height:420px; border-radius:50%; background:#174c46; opacity:.75; }
    .kicker, .slide-kicker { font-size:19px; letter-spacing:.16em; text-transform:uppercase; font-weight:700; color:#0f766e; margin-bottom:12px; }
    .cover .kicker { color:#fbbf24; font-size:19px; margin-bottom:34px; }
    .cover-title { font-size:72px; line-height:1.02; letter-spacing:-.035em; font-weight:800; max-width:12in; }
    .cover-sub { font-size:26px; line-height:1.35; color:#d7e6df; max-width:10in; margin-top:26px; }
    .cover-links { position:absolute; left:64px; bottom:96px; display:flex; gap:12px; flex-wrap:wrap; z-index:2; }
    .cover-links a { color:#102a2a; background:#fbbf24; text-decoration:none; padding:11px 17px; border-radius:8px; font-size:19px; font-weight:700; }
    .cover-foot { position:absolute; left:64px; bottom:38px; font-size:19px; color:#a9c4ba; letter-spacing:.02em; }
    h1 { font-size:42px; line-height:1.1; letter-spacing:-.022em; margin:0 0 22px; max-width:14.5in; font-weight:800; }
    h2 { font-size:29px; line-height:1.18; margin:8px 0 10px; letter-spacing:-.015em; }
    h3 { font-size:21px; margin:0 0 8px; color:#0f5e58; }
    p { font-size:20px; line-height:1.45; margin:0 0 10px; }
    ul.tight { margin:6px 0 0 20px; padding:0; }
    ul.tight li { font-size:19px; line-height:1.42; margin:0 0 6px; }
    .metric-grid { display:grid; grid-template-columns:1fr 1fr; gap:14px; }
    .metric-grid.four { grid-template-columns:1fr 1fr; }
    .metric-card, .big-card { background:#f1ede5; border:1px solid #e2dad0; border-radius:12px; padding:18px 20px; }
    .metric-card.accent { background:#0f766e; color:white; border-color:#0f766e; }
    .metric-card.accent .metric-label, .metric-card.accent .metric-copy { color:#d8f3ec; }
    .metric-grid.four .metric-card { min-height:1.55in; }
    .metric-label { font-size:19px; letter-spacing:.12em; text-transform:uppercase; font-weight:700; color:#0f766e; margin-bottom:5px; }
    .metric-value { font-size:31px; font-weight:800; letter-spacing:-.02em; margin-bottom:5px; }
    .metric-copy { font-size:19px; line-height:1.38; color:#48545b; }
    .callout { margin-top:16px; padding:12px 16px; border-left:4px solid #f59e0b; background:#fff7e8; font-size:19px; line-height:1.4; }
    .callout.small { font-size:19px; margin-top:10px; }
    .two-col { display:grid; grid-template-columns:1fr 1fr; gap:30px; margin-top:12px; }
    .two-col.wide { gap:20px; }
    .pipeline { display:flex; align-items:stretch; gap:7px; margin:10px 0 18px; }
    .step { flex:1; background:#fff; border:1px solid #dcd4c8; border-radius:10px; padding:13px 12px; min-height:1.52in; }
    .step span { display:inline-flex; align-items:center; justify-content:center; width:34px; height:34px; border-radius:50%; background:#0f766e; color:#fff; font-size:19px; font-weight:800; margin-bottom:8px; }
    .step strong { display:block; font-size:20px; margin-bottom:5px; }
    .step small { display:block; font-size:19px; line-height:1.35; color:#5b666d; }
    .arrow { align-self:center; font-size:24px; color:#c59b52; }
    .slide-link { position:absolute; left:64px; bottom:26px; font-size:19px; color:#6b767b; }
    .slide-link a { color:#0f766e; text-decoration:none; }
    .chart { margin:8px 0 4px; }
    .bar-row { display:grid; grid-template-columns:3.6in 1fr 0.55in; align-items:center; gap:10px; margin:0 0 9px; }
    .bar-label { font-size:19px; font-weight:600; text-align:right; color:#2c3a42; }
    .bar-track { height:20px; background:#e9e3d9; border-radius:3px; overflow:hidden; }
    .bar-fill { height:100%; background:linear-gradient(90deg,#0f766e,#2f9e91); border-radius:3px; }
    .bar-count { font-size:19px; font-weight:800; color:#0f5e58; }
    .caption { font-size:19px; color:#6b767b; margin:4px 0 10px; }
    .quote-row { display:grid; grid-template-columns:1fr 1fr 1fr; gap:12px; margin-top:6px; }
    .quote { background:#fff; border:1px solid #e2dad0; border-left:4px solid #f59e0b; border-radius:6px; padding:12px 13px; min-height:1.42in; }
    .quote-mark { font-size:28px; line-height:1; color:#c59b52; }
    .quote-text { font-size:19px; line-height:1.36; margin:2px 0 7px; color:#2f3b42; }
    .quote-meta { font-size:19px; color:#7a8589; }
    .stat-row { display:grid; grid-template-columns:repeat(4,1fr); gap:12px; margin:12px 0 18px; }
    .stat { background:#0f766e; color:#fff; border-radius:12px; padding:18px 18px 16px; }
    .stat-num { font-size:44px; font-weight:800; line-height:1; }
    .stat-lab { font-size:19px; line-height:1.35; margin-top:5px; color:#d8f3ec; }
    .stat-lab span { color:#a9d6cb; }
    .ask-box { background:#fff7e8; border:1px solid #f0d29a; border-radius:12px; padding:16px 18px; }
    .big-card { min-height:2.35in; }
    .big-card.warm { background:#fff7e8; border-color:#f0d29a; }
    .journey { display:flex; align-items:center; justify-content:space-between; gap:8px; background:#102a2a; color:#fbfaf7; border-radius:9px; padding:12px 16px; margin:14px 0 4px; font-size:19px; }
    .journey b { color:#fbbf24; font-size:19px; }
    .evidence-line { margin-top:12px; font-size:19px; line-height:1.4; color:#4b585f; }
    .mvp-grid { display:flex; align-items:stretch; gap:14px; margin:10px 0 14px; }
    .mvp-box { flex:1; background:#f1ede5; border:1px solid #e2dad0; border-radius:12px; padding:18px 20px; }
    .mvp-box.highlight { background:#e6f4ef; border-color:#b7ded2; }
    .mvp-arrow { align-self:center; font-size:28px; color:#c59b52; }
    .sample { background:#fff; border:1px solid #dcd4c8; border-left:5px solid #0f766e; padding:13px 17px; font-size:20px; line-height:1.4; font-style:italic; }
    .sample-lab { font-size:19px; letter-spacing:.12em; text-transform:uppercase; color:#0f766e; font-style:normal; font-weight:700; margin-bottom:4px; }
    .test-table { width:100%; border-collapse:collapse; margin:8px 0 12px; font-size:19px; }
    .test-table th { text-align:left; background:#0f766e; color:#fff; padding:10px 11px; font-size:19px; letter-spacing:.06em; text-transform:uppercase; }
    .test-table td { border-bottom:1px solid #dfd7cb; padding:11px; vertical-align:top; line-height:1.35; }
    .test-table tr:nth-child(even) td { background:#f5f1ea; }
    .pending { background:#fff1d6; border:1px solid #e8bf74; border-radius:8px; padding:12px 15px; font-size:19px; line-height:1.4; }
    .target-box { margin-top:12px; background:#e6f4ef; border:1px solid #b7ded2; border-radius:8px; padding:12px 15px; font-size:19px; line-height:1.4; }
    .risk-grid { display:grid; grid-template-columns:1fr 1fr; gap:12px; margin:8px 0 14px; }
    .risk-grid div { background:#fff; border:1px solid #e2dad0; border-radius:8px; padding:12px 15px; }
    .risk-grid strong { display:block; font-size:19px; margin-bottom:4px; color:#0f5e58; }
    .risk-grid span { display:block; font-size:19px; line-height:1.35; color:#56636a; }
    .next-row { display:grid; grid-template-columns:1fr 1fr 1fr; gap:12px; margin-top:10px; }
    .next-row div { font-size:19px; line-height:1.35; color:#3f4b52; }
    .next-num { display:inline-flex; align-items:center; justify-content:center; width:28px; height:28px; border-radius:50%; background:#f59e0b; color:#102a2a; font-weight:800; font-size:19px; margin-right:6px; }
    .closing { background:#102a2a; color:#fbfaf7; }
    .closing:before { background:#f59e0b; height:10px; }
    .closing .slide-kicker { color:#fbbf24; }
    .closing h1 { max-width:11.5in; }
    .closing .risk-grid div { background:#183b38; border-color:#2b5a54; }
    .closing .risk-grid strong { color:#fbbf24; }
    .closing .risk-grid span, .closing .next-row div { color:#cfe3db; }
    .closing-links { margin-top:16px; font-size:19px; color:#cfe3db; }
    .closing-links a { color:#fbbf24; text-decoration:none; }
    .closing-line { position:absolute; left:64px; bottom:38px; font-size:26px; font-weight:700; color:#fbbf24; }
    """
    return f"<!doctype html><html><head><meta charset='utf-8'><title>Submission deck</title><style>{css}</style></head><body>{slides}</body></html>"


def build_evidence_html(records: list[dict[str, Any]], golden: list[dict[str, Any]], corrections: list[dict[str, Any]]) -> str:
    df = pd.DataFrame(records)
    classified = df[df["classification_status"].fillna("") == "classified"].copy()
    n_total = len(df)
    n_classified = len(classified)
    theme_counts = Counter(classified["primary_theme"].fillna("Other / unclear").astype(str))
    sentiment_counts = Counter(classified["sentiment"].fillna("unknown").astype(str))
    signal_counts = Counter(classified["repeat_non_return_signal"].fillna("unclear").astype(str))
    source_counts = Counter(df["source_platform"].fillna("unknown").astype(str))
    eval_result = evaluate_golden(records, golden)

    source_rows = ""
    for src, count in source_counts.most_common():
        dates = df[df["source_platform"].fillna("") == src]["publication_date"].fillna("").astype(str)
        dates = [d for d in dates if d]
        source_rows += f"<tr><td>{esc(src)}</td><td>{count}</td><td>{esc(min(dates) if dates else '')}</td><td>{esc(max(dates) if dates else '')}</td></tr>"

    theme_rows = ""
    for theme, count in theme_counts.most_common(12):
        theme_rows += f"<tr><td>{esc(theme)}</td><td>{count}</td><td>{pct(count, n_classified)}</td></tr>"

    sentiment_rows = "".join(
        f"<tr><td>{esc(k)}</td><td>{v}</td><td>{pct(v, n_classified)}</td></tr>" for k, v in sentiment_counts.most_common()
    )
    signal_rows = "".join(
        f"<tr><td>{esc(k)}</td><td>{v}</td><td>{pct(v, n_classified)}</td></tr>" for k, v in signal_counts.most_common()
    )

    examples = pick_examples(records, 8)
    example_rows = ""
    for rec in examples:
        example_rows += f"""
        <tr>
          <td class="mono">{esc(str(rec.get('record_id'))[:28])}</td>
          <td>{esc(rec.get('source_platform'))}</td>
          <td>{esc(rec.get('primary_theme'))}</td>
          <td>{esc(rec.get('sentiment'))}</td>
          <td class="quote-cell">“{esc(rec.get('evidence_quote'))}”</td>
          <td class="url-cell"><a href="{esc(rec.get('original_url'))}">{esc(short_url(rec.get('original_url'), 46))}</a></td>
        </tr>"""

    eval_rows = ""
    for row in eval_result.get("rows", []):
        cls = "ok" if row.get("theme_match") else "miss"
        eval_rows += f"""
        <tr>
          <td class="mono">{esc(str(row.get('record_id'))[:26])}</td>
          <td>{esc(row.get('human_primary_theme'))}</td>
          <td>{esc(row.get('ai_primary_theme'))}</td>
          <td class="{cls}">{'match' if row.get('theme_match') else 'review'}</td>
          <td>{esc(row.get('human_sentiment'))} / {esc(row.get('ai_sentiment'))}</td>
        </tr>"""

    corr_rows = ""
    for row in corrections:
        corr_rows += f"""
        <tr>
          <td class="mono">{esc(str(row.get('record_id'))[:26])}</td>
          <td>{esc(row.get('original_ai_output'))}</td>
          <td>{esc(row.get('human_correction'))}</td>
          <td>{esc(row.get('reason'))}</td>
        </tr>"""

    insight_cards = ""
    for ins in generate_theme_insights(records, max_insights=5):
        quote_rows = ""
        for q in (ins.get("supporting_quotes") or [])[:3]:
            quote_rows += (
                "<tr>"
                f"<td class=\"mono\">{esc(str(q.get('record_id'))[:24])}</td>"
                f"<td class=\"quote-cell\">&ldquo;{esc(q.get('quote'))}&rdquo;</td>"
                f"<td class=\"url-cell\"><a href=\"{esc(q.get('url'))}\">{esc(short_url(q.get('url'), 40))}</a></td>"
                "</tr>"
            )
        insight_cards += f"""
        <div class="insight-card">
          <h3>{esc(ins.get('title'))}</h3>
          <p>{esc(ins.get('explanation'))}</p>
          <p class="small"><strong>Confidence:</strong> {esc(ins.get('confidence_level'))} &middot; <strong>Label:</strong> {esc(ins.get('evidence_label'))} &middot; <strong>Records:</strong> {esc(ins.get('record_count'))} &middot; <strong>Sources:</strong> {esc(ins.get('unique_source_count'))}</p>
          <p><strong>Potential opportunity:</strong> {esc(ins.get('potential_product_opportunity'))}</p>
          <p><strong>Contradictory evidence / caveat:</strong> {esc(ins.get('contradictory_evidence'))}</p>
          <p><strong>Limitations:</strong> {esc(ins.get('data_limitations'))}</p>
          <table><tr><th>Record</th><th>Supporting quote</th><th>Source URL</th></tr>{quote_rows}</table>
        </div>"""

    theme_rate = eval_result.get("theme_agreement_rate")
    theme_rate_text = f"{round(theme_rate * 100)}%" if theme_rate is not None else "n/a"
    sentiment_rate = eval_result.get("sentiment_agreement_rate")
    sentiment_rate_text = f"{round(sentiment_rate * 100)}%" if sentiment_rate is not None else "n/a"

    css = """
    @page { size: A4; margin: 14mm 13mm 16mm; }
    * { box-sizing:border-box; }
    body { font-family:"Segoe UI", Arial, sans-serif; color:#1c2830; font-size:10pt; line-height:1.4; margin:0; }
    .cover { background:#102a2a; color:#fbfaf7; padding:26mm 20mm 18mm; margin:-14mm -13mm 10mm; }
    .cover .kicker { color:#fbbf24; font-size:8pt; letter-spacing:.16em; text-transform:uppercase; font-weight:700; }
    .cover h1 { font-size:30pt; line-height:1.06; margin:8mm 0 4mm; letter-spacing:-.03em; }
    .cover p { color:#d7e6df; font-size:12pt; max-width:150mm; }
    .cover .meta { margin-top:12mm; font-size:8.5pt; color:#a9c4ba; }
    h2 { font-size:15pt; color:#0f5e58; margin:8mm 0 2mm; border-bottom:1px solid #d9d1c4; padding-bottom:1.5mm; }
    h3 { font-size:11pt; color:#0f5e58; margin:5mm 0 1.5mm; }
    p { margin:0 0 2.4mm; }
    ul { margin:1.5mm 0 2.5mm 5mm; padding:0; }
    li { margin:0 0 1.4mm; }
    table { width:100%; border-collapse:collapse; margin:2mm 0 4mm; font-size:8.4pt; }
    th { background:#0f766e; color:#fff; text-align:left; padding:2mm; font-size:7.4pt; letter-spacing:.04em; text-transform:uppercase; }
    td { border-bottom:1px solid #ded7cc; padding:2mm; vertical-align:top; }
    tr:nth-child(even) td { background:#f6f2eb; }
    .mono { font-family:Consolas, monospace; font-size:7.2pt; }
    .url-cell { font-size:7pt; word-break:break-all; }
    .quote-cell { font-style:italic; }
    .ok { color:#0f766e; font-weight:700; }
    .miss { color:#b45309; font-weight:700; }
    .callout { background:#fff7e8; border-left:4px solid #f59e0b; padding:3mm 4mm; margin:3mm 0; font-size:9pt; }
    .grid2 { display:grid; grid-template-columns:1fr 1fr; gap:5mm; }
    .stat { background:#e6f4ef; border:1px solid #b7ded2; border-radius:2mm; padding:3mm; margin:1.5mm 0; }
    .stat strong { display:block; font-size:17pt; color:#0f5e58; line-height:1.1; }
    .stat span { font-size:8pt; color:#4b5a60; }
    .page-break { page-break-before:always; }
    .small { font-size:8pt; color:#657176; }
    .insight-card { border:1px solid #ded7cc; border-left:3px solid #0f766e; border-radius:2mm; padding:3mm 4mm; margin:0 0 4mm; page-break-inside:avoid; }
    .insight-card h3 { margin-top:0; }
    a { color:#0f5e58; text-decoration:none; }
    .footer { position:fixed; bottom:6mm; left:13mm; right:13mm; font-size:7pt; color:#8a9498; border-top:1px solid #e4ddd3; padding-top:1.5mm; }
    """
    body = f"""
<div class="cover">
  <div class="kicker">AI Evidence Log · Urban Company customer growth</div>
  <h1>What the evidence supports — and what it does not</h1>
  <p>A traceable record of the public-feedback discovery engine, the primary-research inputs, the AI labels, the golden-label review and the correction log.</p>
  <div class="meta">Generated 13 Dec 2026 · Public/permitted data only · No private bookings, transactions or customer contact</div>
</div>

<h2>1. Scope and data basis</h2>
<div class="grid2">
  <div>
    <div class="stat"><strong>{n_total}</strong><span>public records after cleaning and deduplication</span></div>
    <div class="stat"><strong>{n_classified}</strong><span>records with an AI classification</span></div>
  </div>
  <div>
    <div class="stat"><strong>{len(source_counts)}</strong><span>public source platforms</span></div>
    <div class="stat"><strong>{len(golden)}</strong><span>golden labels prepared from real records</span></div>
  </div>
</div>
<p><strong>Collection method:</strong> public app-store reviews, public review pages and public community posts were collected manually/with public endpoints. Original text and source URL are retained per record. Records were deduplicated and cleaned; no private Urban Company account, booking, payment or customer-contact data was used.</p>
<p><strong>What the labels mean:</strong> <em>Observed evidence</em> = the quoted public text exists and is linked. <em>AI hypothesis</em> = a pattern or interpretation produced by the model; it requires review. <em>Requires validation</em> = a claim that needs primary research or private business data.</p>
<div class="callout"><strong>Important limitation:</strong> public feedback is biased toward vocal users. Counts describe this sample, not the customer base. Complaints do not establish churn causation, and positive reviews do not prove repeat booking.</div>

<h3>Sources and date coverage</h3>
<table><tr><th>Source</th><th>Records</th><th>Earliest publication</th><th>Latest publication</th></tr>{source_rows}</table>

<h2 class="page-break">2. Classification summary</h2>
<p>The classifier extracts a primary theme, sentiment, customer need, pain point, evidence quote and explicit/inferred repeat-or-return signal. The live single-record classifier also extracts motivation, expectation, behaviour and workaround; those optional fields are left blank in the batch demo seed rather than inferred. The model is instructed to allow “insufficient context” and to avoid inventing city, category or behaviour.</p>
<div class="grid2">
  <div><h3>Primary themes</h3><table><tr><th>Theme</th><th>n</th><th>Share</th></tr>{theme_rows}</table></div>
  <div><h3>Sentiment</h3><table><tr><th>Sentiment</th><th>n</th><th>Share</th></tr>{sentiment_rows}</table>
  <h3>Repeat / non-return signal</h3><table><tr><th>Signal</th><th>n</th><th>Share</th></tr>{signal_rows}</table></div>
</div>

<h3>Evidence examples</h3>
<p class="small">Quotes below are copied from the linked public records. Record IDs are shortened for readability; the full ID and URL are retained in the exported dataset.</p>
<table>
  <tr><th>Record</th><th>Source</th><th>Theme</th><th>Sent.</th><th>Evidence quote</th><th>Source URL</th></tr>
  {example_rows}
</table>

<h2 class="page-break">3. Golden-label review</h2>
<p>{len(golden)} labels were prepared from real public records with a human-review-style note. They are a lightweight validation signal, not an independent human audit or a full accuracy study. The table compares the label with the current AI output.</p>
<div class="grid2">
  <div class="stat"><strong>{eval_result.get('theme_agreement_count', 0)} / {eval_result.get('evaluated', 0)}</strong><span>theme agreement ({theme_rate_text})</span></div>
  <div class="stat"><strong>{eval_result.get('sentiment_agreement_count', 0)} / {eval_result.get('evaluated', 0)}</strong><span>sentiment agreement ({sentiment_rate_text})</span></div>
</div>
<table><tr><th>Record</th><th>Human theme</th><th>AI theme</th><th>Theme check</th><th>Sentiment (human / AI)</th></tr>{eval_rows}</table>
<div class="callout">Agreement is not accuracy. The labels were prepared by the project team from evidence and have not been independently audited. Disagreements are kept visible rather than hidden.</div>

<h2 class="page-break">4. Insight evidence</h2>
<p>These are generated insight candidates, not confirmed causes. Each keeps its supporting records, a copied quote, a public source URL, a confidence label, contradictory evidence and its limitations. A reviewer must check the quotes and URLs before treating an insight as a finding.</p>
{insight_cards}

<h2 class="page-break">5. AI correction log</h2>
<p>These are genuine corrections made after reviewing model output against the source text. They document the failure mode, the corrected interpretation and the reason.</p>
<table><tr><th>Record</th><th>Original AI output</th><th>Human correction</th><th>Why</th></tr>{corr_rows}</table>

<h2 class="page-break">6. What the evidence does and does not support</h2>
<div class="grid2">
  <div>
    <h3>Supported by this sample</h3>
    <ul>
      <li>Public complaints repeatedly mention service quality, pricing clarity, professional reliability and customer support.</li>
      <li>Some customers describe cancellations, no-shows, extra charges, refund/slot problems and hard-to-reach support.</li>
      <li>Some customers explicitly say they will not return; others describe satisfaction and repeat use.</li>
      <li>Survey respondents value convenience and ask for proactive planning and easier rebooking of trusted professionals.</li>
      <li>Three MVP users were able to try the assistant and shared early feedback.</li>
    </ul>
  </div>
  <div>
    <h3>Not supported / still open</h3>
    <ul>
      <li>No claim that public complaints represent all Urban Company customers.</li>
      <li>No claim that any theme causes churn or repeat bookings.</li>
      <li>No actual 90-day repeat rate; that requires private UC data.</li>
      <li>City and service category are missing for most public records; they were not invented.</li>
      <li>Only 9 survey responses and no completed interviews at the time of writing.</li>
      <li>Three small MVP usability checks are reported; they do not measure booking conversion.</li>
    </ul>
  </div>
</div>

<h3>Reproducibility and links</h3>
<ul>
  <li>Discovery engine: <a href="{DISCOVERY_URL}">{DISCOVERY_URL}</a></li>
  <li>Customer-facing MVP: <a href="{MVP_URL}">{MVP_URL}</a></li>
  <li>Project repository: <a href="{REPO_URL}">{REPO_URL}</a></li>
  <li>Deck: <a href="{REPO_URL}/blob/main/docs/NL_UrbanCompany.pdf">docs/NL_UrbanCompany.pdf</a></li>
</ul>

<h3>Next-stage validation</h3>
<ul>
  <li>Make guidance more issue-specific and clarify when waiting or no action is reasonable.</li>
  <li>Expand the survey, interview and task-based usability sample.</li>
  <li>Measure booking outcomes only with appropriate private data and a properly designed study.</li>
</ul>

<div class="footer">AI Evidence Log · Generated from the project's public dataset and research artifacts · Page content is traceable to the cited sources.</div>
"""
    return f"<!doctype html><html><head><meta charset='utf-8'><title>AI Evidence Log</title><style>{css}</style></head><body>{body}</body></html>"


def render_pdf(html_text: str, html_path: Path, pdf_path: Path) -> None:
    html_path.write_text(html_text, encoding="utf-8")
    if not CHROME.exists():
        raise SystemExit(f"Chrome not found at {CHROME}")
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(CHROME),
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--disable-dev-shm-usage",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        html_path.as_uri(),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if result.returncode != 0:
        raise SystemExit(f"Chrome print failed: {result.stderr[-1200:]}")
    if not pdf_path.exists() or pdf_path.stat().st_size < 10_000:
        raise SystemExit("PDF was not created or is unexpectedly small")


def main() -> None:
    records = load_records()
    golden = load_golden_labels()
    corrections = load_corrections()
    write_seed(records)

    DOCS.mkdir(exist_ok=True)
    deck_html = build_deck_html(records, golden, corrections)
    evidence_html = build_evidence_html(records, golden, corrections)
    render_pdf(deck_html, DOCS / "_submission_deck.html", DOCS / "NL_UrbanCompany.pdf")
    render_pdf(evidence_html, DOCS / "_AI_Evidence_Log.html", DOCS / "AI_Evidence_Log.pdf")

    # A plain markdown version is useful for review and for anyone who cannot open the PDF.
    (DOCS / "AI_Evidence_Log.md").write_text(
        "# AI Evidence Log\n\n"
        "See `docs/AI_Evidence_Log.pdf` for the formatted, citation-linked document.\n\n"
        f"- Public records after cleaning: **{len(records)}**\n"
        f"- Classified records: **{sum(1 for r in records if r.get('classification_status') == 'classified')}**\n"
        f"- Golden labels: **{len(golden)}**\n"
        f"- Corrections: **{len(corrections)}**\n\n"
        "MVP validation: the revised submission documents report three small usability checks with UC customers using real home-service concerns. "
        "Users were able to try the assistant and gave early feedback; booking conversion was not measured.\n\n"
        "Limitations: public reviews are biased toward vocal users; counts are sample descriptions, not prevalence. "
        "No private Urban Company data was used. The golden labels were prepared from real evidence but not independently audited. "
        "The survey has 9 responses and no separate customer interviews, so findings are directional.\n",
        encoding="utf-8",
    )
    print("Generated:", DOCS / "NL_UrbanCompany.pdf", DOCS / "AI_Evidence_Log.pdf", SEED_JSON_PATH, SEED_CSV_PATH)


if __name__ == "__main__":
    main()
