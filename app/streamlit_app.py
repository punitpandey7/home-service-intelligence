from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# Ensure project root is importable when running `streamlit run app/streamlit_app.py`
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.cleaning import clean_records
from src.classification import classify_records
from src.ingestion import ingest_uploaded_file
from src.storage import clear_records, export_records, init_db, load_records, load_records_df, upsert_records
from src.metadata import normalize_meta_value
from src.utils import utc_now_iso
from src.vector_store import index_records, keyword_search, semantic_search
from src.insights import generate_theme_insights, llm_enrich_insight
from src.evidence_log import load_golden_labels, save_golden_labels, upsert_golden_label, load_corrections, add_correction, evaluate_golden, build_evidence_log_payload


st.set_page_config(
    page_title="Home Service Intelligence",
    page_icon="ðŸ“Š",
    layout="wide",
)


def _init_state() -> None:
    st.session_state.setdefault("last_ingestion_report", None)
    st.session_state.setdefault("last_cleaning_report", None)
    st.session_state.setdefault("last_classification_report", None)
    st.session_state.setdefault("last_upload_name", None)


SEED_JSON_PATH = ROOT / "data/seed/records_classified.json"
SEED_CSV_PATH = ROOT / "data/seed/records_classified.csv"


def _seed_public_sample_if_empty() -> None:
    """Load the committed public sample on first run.

    Streamlit Community Cloud storage is ephemeral. Without a seed, a redeploy
    can leave evaluators on an empty app. The seed keeps the public demo
    reproducible while still allowing uploads to replace/extend it.
    """
    if load_records():
        return
    try:
        if SEED_JSON_PATH.exists():
            seed_records = json.loads(SEED_JSON_PATH.read_text(encoding="utf-8"))
        elif SEED_CSV_PATH.exists():
            seed_records = pd.read_csv(SEED_CSV_PATH).to_dict(orient="records")
        else:
            return
        cleaned, _ = clean_records(seed_records)
        if cleaned:
            upsert_records(cleaned)
            export_records(load_records())
            st.session_state["demo_seeded"] = True
    except Exception as exc:  # keep the app usable even if the optional seed is malformed
        st.session_state["demo_seed_error"] = str(exc)[:300]


def _load_df() -> pd.DataFrame:
    df = load_records_df()
    if df.empty:
        return df
    for col in ["source_platform", "service_category", "city", "language", "source_type"]:
        if col in df.columns:
            df[col] = df[col].apply(normalize_meta_value)
    for col in ["primary_theme", "sentiment", "classification_status"]:
        if col in df.columns:
            df[col] = df[col].fillna("").astype(str)
    return df


def _is_classified(df: pd.DataFrame) -> pd.Series:
    if df.empty or "classification_status" not in df.columns:
        return pd.Series([False] * len(df), index=df.index if not df.empty else None)
    return df["classification_status"].fillna("").astype(str).eq("classified")


def _sidebar_upload() -> None:
    st.sidebar.header("Data Ingestion")
    st.sidebar.caption("Upload public feedback data (CSV/JSON). Original text is preserved; duplicates/empty rows are flagged.")

    uploaded = st.sidebar.file_uploader(
        "Upload CSV or JSON",
        type=["csv", "json"],
        accept_multiple_files=True,
        help="Required text column: original_text/text/comment/body. Other PRD fields are added if missing.",
    )
    default_source = st.sidebar.text_input("Default source platform (if missing)", value="uploaded_file")

    col_a, col_b = st.sidebar.columns(2)
    process = col_a.button("Ingest & Clean", type="primary", use_container_width=True)
    clear = col_b.button("Clear stored data", use_container_width=True)

    if clear:
        clear_records()
        st.session_state["last_ingestion_report"] = None
        st.session_state["last_cleaning_report"] = None
        st.session_state["last_classification_report"] = None
        st.sidebar.success("Stored records cleared.")
        st.rerun()

    if process:
        if not uploaded:
            st.sidebar.error("Please select at least one CSV/JSON file.")
            return

        all_records = []
        ingestion_issues = []
        for f in uploaded:
            data = f.getvalue()
            res = ingest_uploaded_file(f.name, data, default_source_platform=default_source.strip() or "uploaded_file")
            ingestion_issues.extend([{"file": f.name, "level": i.level, "message": i.message} for i in res.issues])
            all_records.extend(res.records)

        st.session_state["last_ingestion_report"] = {
            "files": [f.name for f in uploaded],
            "raw_count": len(all_records),
            "issues": ingestion_issues,
            "ingested_at": utc_now_iso(),
        }

        cleaned, report = clean_records(all_records)
        st.session_state["last_cleaning_report"] = report
        st.session_state["last_upload_name"] = ", ".join([f.name for f in uploaded])

        if cleaned:
            upsert_records(cleaned)
            export_records(load_records())
            st.sidebar.success(f"Ingested {len(all_records)} row(s), stored {report['output_count']} cleaned record(s).")
        else:
            st.sidebar.warning("No valid records were stored after cleaning. Check issues below.")
        st.rerun()

    if st.session_state.get("last_ingestion_report"):
        with st.sidebar.expander("Last ingestion report", expanded=False):
            rep = st.session_state["last_ingestion_report"]
            st.write(f"Files: {', '.join(rep.get('files', []))}")
            st.write(f"Raw rows loaded: {rep.get('raw_count', 0)}")
            issues = rep.get("issues", [])
            if issues:
                st.dataframe(pd.DataFrame(issues), use_container_width=True, hide_index=True)
            else:
                st.write("No issues.")

    if st.session_state.get("last_cleaning_report"):
        with st.sidebar.expander("Last cleaning report", expanded=False):
            st.json(st.session_state["last_cleaning_report"])

    if st.session_state.get("last_classification_report"):
        with st.sidebar.expander("Last classification report", expanded=False):
            st.json(st.session_state["last_classification_report"])


def _render_data_health(df: pd.DataFrame) -> None:
    if df.empty:
        st.info("No data loaded yet. Upload CSV/JSON files to begin.")
        return
    c1, c2, c3, c4, c5 = st.columns(5)
    classified = int(_is_classified(df).sum()) if not df.empty else 0
    c1.metric("Total records", f"{len(df):,}")
    c2.metric("Unique sources", f"{df['source_platform'].nunique() if 'source_platform' in df.columns else 0:,}")
    c3.metric("With URL", f"{(df.get('original_url', pd.Series(dtype=str)).fillna('').astype(str).str.startswith('http')).sum():,}")
    c4.metric("Urban Company mentions", f"{int(df.get('mentions_urban_company', pd.Series([False]*len(df))).fillna(False).astype(bool).sum()):,}")
    c5.metric("AI-classified", f"{classified:,}")
    theme_count = int(df.get("primary_theme", pd.Series(dtype=str)).fillna("").replace("", pd.NA).dropna().nunique())
    date_col = "publication_date" if "publication_date" in df.columns else ("collection_date" if "collection_date" in df.columns else "")
    date_values = [str(v) for v in df.get(date_col, pd.Series(dtype=str)).fillna("").astype(str).tolist() if str(v).strip()] if date_col else []
    date_text = f"{min(date_values)} to {max(date_values)}" if date_values else "not available"
    st.caption(f"Identified themes: {theme_count} · Date range: {date_text}")


def page_overview(df: pd.DataFrame) -> None:
    st.title("Executive Overview")
    st.caption("Public evidence, cleaned and AI-classified. Every output keeps its source text and URL for review.")

    _render_data_health(df)
    if df.empty:
        st.markdown(
            """
**Current capabilities:**
- Upload public feedback datasets (`.csv` / `.json`) and validate schema.
- Deduplicate/clean records while preserving original text.
- Run AI classification to extract themes, needs, motivations, pain points, workarounds, and repeat/non-return evidence signals.
- Store records with source URL traceability and export processed data.

Use the sidebar to upload your first dataset.
"""
        )
        return

    st.divider()
    left, right = st.columns(2)

    with left:
        st.subheader("Source distribution")
        if "source_platform" in df.columns:
            src = df["source_platform"].fillna("").replace("", "unknown").value_counts().reset_index()
            src.columns = ["source_platform", "count"]
            st.plotly_chart(px.bar(src, x="source_platform", y="count"), use_container_width=True)

    with right:
        st.subheader("Service category distribution")
        if "service_category" in df.columns:
            cat = df["service_category"].fillna("").replace("", "unknown").value_counts().reset_index()
            cat.columns = ["service_category", "count"]
            st.plotly_chart(px.bar(cat, x="service_category", y="count"), use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("City distribution (if available)")
        if "city" in df.columns:
            city = df["city"].fillna("").replace("", "unknown").value_counts().reset_index()
            city.columns = ["city", "count"]
            st.dataframe(city, use_container_width=True, hide_index=True)
    with c2:
        st.subheader("Data quality snapshot")
        flags = {
            "Rows with missing URL": int((df.get("original_url", pd.Series(dtype=str)).fillna("").astype(str).str.strip() == "").sum()),
            "Rows flagged spam": int(df.get("is_spam", pd.Series(dtype=bool)).fillna(False).astype(bool).sum()),
            "Rows flagged irrelevant": int(df.get("is_irrelevant", pd.Series(dtype=bool)).fillna(False).astype(bool).sum()),
            "Rows with insufficient context": int(df.get("has_insufficient_context", pd.Series(dtype=bool)).fillna(False).astype(bool).sum()),
        }
        st.dataframe(pd.DataFrame([{"metric": k, "value": v} for k, v in flags.items()]), use_container_width=True, hide_index=True)

    if _is_classified(df).any():
        st.subheader("Top themes (AI-classified)")
        themed = df[_is_classified(df)].copy()
        top = themed["primary_theme"].fillna("").replace("", "Other / unclear").value_counts().reset_index()
        top.columns = ["primary_theme", "count"]
        st.plotly_chart(px.bar(top.head(12), x="primary_theme", y="count"), use_container_width=True)


def page_feedback_explorer(df: pd.DataFrame) -> None:
    st.title("Customer Feedback Explorer")
    st.caption("Search and filter ingested records. Original source URLs are retained for traceability.")

    if df.empty:
        st.info("No records available. Upload data from the sidebar.")
        return

    work = df.copy()
    f1, f2, f3, f4, f5 = st.columns(5)
    source_opts = sorted([s for s in work.get("source_platform", pd.Series(dtype=str)).fillna("").astype(str).unique() if s])
    cat_opts = sorted([s for s in work.get("service_category", pd.Series(dtype=str)).fillna("").astype(str).unique() if s])
    city_opts = sorted([s for s in work.get("city", pd.Series(dtype=str)).fillna("").astype(str).unique() if s])
    theme_opts = sorted([s for s in work.get("primary_theme", pd.Series(dtype=str)).fillna("").astype(str).unique() if s])
    sent_opts = sorted([s for s in work.get("sentiment", pd.Series(dtype=str)).fillna("").astype(str).unique() if s])

    sel_sources = f1.multiselect("Source", source_opts)
    sel_cats = f2.multiselect("Category", cat_opts)
    sel_cities = f3.multiselect("City", city_opts)
    sel_themes = f4.multiselect("Theme", theme_opts)
    sel_sent = f5.multiselect("Sentiment", sent_opts)

    q = st.text_input("Search text (original/cleaned text)", placeholder="e.g. refund, late, AC cleaning, trust...")
    if sel_sources:
        work = work[work["source_platform"].isin(sel_sources)]
    if sel_cats:
        work = work[work["service_category"].isin(sel_cats)]
    if sel_cities:
        work = work[work["city"].isin(sel_cities)]
    if sel_themes and "primary_theme" in work.columns:
        work = work[work["primary_theme"].isin(sel_themes)]
    if sel_sent and "sentiment" in work.columns:
        work = work[work["sentiment"].isin(sel_sent)]
    if q.strip():
        ql = q.lower().strip()
        mask = pd.Series(False, index=work.index)
        for c in [c for c in ["cleaned_text", "original_text", "customer_need", "pain_point"] if c in work.columns]:
            mask = mask | work[c].fillna("").astype(str).str.lower().str.contains(ql, na=False)
        work = work[mask]

    st.write(f"Showing {len(work):,} of {len(df):,} records")
    display_cols = [c for c in [
        "record_id", "source_platform", "service_category", "city", "primary_theme", "sentiment",
        "classification_status", "original_url", "cleaned_text",
    ] if c in work.columns]
    st.dataframe(work[display_cols], use_container_width=True, hide_index=True)

    st.subheader("Record detail")
    if "record_id" in work.columns and not work.empty:
        rid = st.selectbox("Select record", options=work["record_id"].astype(str).head(500).tolist())
        row = work[work["record_id"].astype(str) == str(rid)]
        if not row.empty:
            rec = row.iloc[0].to_dict()
            d1, d2 = st.columns([2, 1])
            with d1:
                st.markdown("**Original text (preserved)**")
                st.write(rec.get("original_text", ""))
                st.markdown("**Cleaned text**")
                st.write(rec.get("cleaned_text", ""))
                if rec.get("evidence_quote"):
                    st.markdown("**Evidence quote (AI-extracted)**")
                    st.info(rec.get("evidence_quote", ""))
            with d2:
                meta_keys = [
                    "record_id", "source_platform", "source_type", "original_url", "publication_date", "service_category", "city", "language",
                    "primary_theme", "secondary_theme", "themes", "sentiment", "confidence_score", "classification_status", "classification_model",
                    "customer_need", "motivation", "pain_point", "customer_expectation", "behaviour_described", "alternative_workaround",
                    "explicit_repeat_booking_evidence", "explicit_non_return_evidence", "repeat_non_return_signal", "quality_flags"
                ]
                st.json({k: rec.get(k) for k in meta_keys if k in rec})

    c1, c2 = st.columns(2)
    with c1:
        st.download_button("Download filtered records (JSON)", data=json.dumps(work.to_dict(orient="records"), ensure_ascii=False, indent=2), file_name="filtered_records.json", mime="application/json", use_container_width=True)
    with c2:
        st.download_button("Download filtered records (CSV)", data=work.to_csv(index=False).encode("utf-8-sig"), file_name="filtered_records.csv", mime="text/csv", use_container_width=True)


def page_theme_analysis(df: pd.DataFrame) -> None:
    st.title("Theme Analysis")
    st.caption("AI-classified themes, needs, pain points and repeat/non-return signals. Treat patterns as hypotheses, not causes.")

    if df.empty:
        st.info("Upload data first.")
        return

    unclassified = df[~_is_classified(df)] if "classification_status" in df.columns else df
    c1, c2, c3 = st.columns([1, 1, 2])
    with c1:
        batch_size = st.number_input("Records to classify (batch)", min_value=1, max_value=200, value=min(20, max(1, len(unclassified))))
    with c2:
        only_unclassified = st.checkbox("Only unclassified", value=True)
    with c3:
        st.write("")

    run = st.button("Run AI Classification (Groq)", type="primary")
    if run:
        target = df.copy()
        mask = ~_is_classified(target) if only_unclassified else pd.Series([True] * len(target), index=target.index)
        todo = target[mask].head(int(batch_size)).to_dict(orient="records")
        if not todo:
            st.warning("No records selected for classification.")
        else:
            prog = st.progress(0.0)
            status = st.empty()

            def cb(i, total):
                prog.progress(i / total)
                status.write(f"Classifying {i}/{total}...")

            results = classify_records(todo, progress_callback=cb)
            # merge back
            by_id = {r.get("record_id"): r for r in results}
            all_records = load_records()
            merged = []
            updated = 0
            for r in all_records:
                rid = r.get("record_id")
                if rid in by_id:
                    merged.append(by_id[rid])
                    updated += 1
                else:
                    merged.append(r)
            upsert_records(merged)
            export_records(load_records())

            ok = sum(1 for r in results if r.get("classification_status") == "classified")
            err = sum(1 for r in results if r.get("classification_status") == "error")
            skipped = sum(1 for r in results if r.get("classification_status") == "skipped")
            first_error = next(
                (str(r.get("classification_error", "")) for r in results if r.get("classification_status") == "error"),
                "",
            )
            st.session_state["last_classification_report"] = {
                "attempted": len(results),
                "classified": ok,
                "errors": err,
                "skipped": skipped,
                "model": results[0].get("classification_model", "") if results else "",
                "ran_at": utc_now_iso(),
                "first_error": first_error[:300],
                "notes": "AI output is hypothesis/supporting extraction and requires human validation. "
                         "Errors are usually provider rate limits; retry later with a smaller batch.",
            }
            status.write(f"Done. Classified: {ok}, Errors: {err}, Skipped: {skipped}. Updated records: {updated}.")
            st.rerun()

    df = _load_df()  # refresh
    classified_df = df[_is_classified(df)].copy() if not df.empty else df
    if classified_df.empty:
        st.warning("No classified records yet. Click **Run AI Classification (Groq)** after setting `GROQ_API_KEY` in `.env`.")
        st.markdown("**What the classifier extracts per record:** primary/secondary theme, need, motivation, pain point, expectation, behaviour, workaround, explicit/inferred repeat & non-return evidence, sentiment, evidence quote, confidence.")
        return

    st.success(f"{len(classified_df):,} classified record(s) available.")
    left, right = st.columns(2)
    with left:
        st.subheader("Theme frequency")
        t = classified_df["primary_theme"].fillna("").replace("", "Other / unclear").value_counts().reset_index()
        t.columns = ["primary_theme", "count"]
        st.plotly_chart(px.bar(t, x="primary_theme", y="count"), use_container_width=True)
    with right:
        st.subheader("Sentiment distribution")
        s = classified_df.get("sentiment", pd.Series(["unknown"] * len(classified_df))).fillna("").replace("", "unknown").value_counts().reset_index()
        s.columns = ["sentiment", "count"]
        st.plotly_chart(px.pie(s, names="sentiment", values="count"), use_container_width=True)

    st.subheader("Theme by service category")
    if "service_category" in classified_df.columns:
        cross = (
            classified_df.assign(service_category=classified_df["service_category"].fillna("").replace("", "unknown"))
            .groupby(["service_category", "primary_theme"], dropna=False).size().reset_index(name="count")
        )
        if not cross.empty:
            st.plotly_chart(px.bar(cross, x="service_category", y="count", color="primary_theme", barmode="stack"), use_container_width=True)

    st.subheader("City-wise themes (only where city is available)")
    if "city" in classified_df.columns:
        known_city = classified_df[classified_df["city"].fillna("").astype(str).str.strip() != ""].copy()
        if known_city.empty:
            st.info("City is missing for these public records. No city comparison is shown rather than inventing one.")
        elif len(known_city) < 5:
            st.info(f"Only {len(known_city)} classified record(s) include a city. That is too few for a comparison; treat city as unknown.")
        else:
            city_cross = (
                known_city.groupby(["city", "primary_theme"], dropna=False).size().reset_index(name="count")
            )
            st.plotly_chart(px.bar(city_cross, x="city", y="count", color="primary_theme", barmode="stack"), use_container_width=True)
            st.caption("Only records with an explicit city are included. Missing city is not treated as a category.")
    else:
        st.info("No city field is available in this dataset.")

    st.subheader("Needs / pain points / workarounds (evidence-backed table)")
    cols = [c for c in ["record_id", "source_platform", "primary_theme", "customer_need", "pain_point", "alternative_workaround", "evidence_quote", "original_url", "confidence_score"] if c in classified_df.columns]
    st.dataframe(classified_df[cols], use_container_width=True, hide_index=True)
    st.caption("Batch mode extracts the core fields needed for discovery. A blank motivation, expectation or workaround means the text did not support a safe extraction; it is left blank rather than inferred.")

    st.subheader("Repeat / non-return signals (explicit vs inferred)")
    if "repeat_non_return_signal" in classified_df.columns:
        sig = classified_df["repeat_non_return_signal"].fillna("unclear").replace("", "unclear").value_counts().reset_index()
        sig.columns = ["signal", "count"]
        st.plotly_chart(px.bar(sig, x="signal", y="count"), use_container_width=True)
        st.caption("Note: dissatisfaction does not automatically mean non-return; positive feedback does not prove repeat booking.")


def page_insight_explorer(df: pd.DataFrame) -> None:
    st.title("AI Insight Explorer")
    st.caption("Evidence-backed insight generation from classified records. Insights are hypotheses/patterns, not confirmed causes.")

    if df.empty:
        st.info("Upload data first.")
        return
    if not _is_classified(df).any():
        st.warning("No classified records yet. Run AI Classification first (Theme Analysis page).")
        return

    max_insights = st.slider("Max insights", 3, 12, 6)
    use_llm = st.checkbox("Enrich explanations with LLM (optional, uses Groq)", value=False)
    if st.button("Generate insights", type="primary"):
        insights = generate_theme_insights(load_records(), max_insights=max_insights)
        if use_llm:
            enriched = []
            for ins in insights:
                enriched.append(llm_enrich_insight(ins, load_records()))
            insights = enriched
        st.session_state["insights"] = insights
        st.success(f"Generated {len(insights)} insight(s).")

    insights = st.session_state.get("insights", [])
    if not insights:
        st.info("Click **Generate insights** to create evidence-backed insight cards.")
        return

    for ins in insights:
        with st.container(border=True):
            st.subheader(ins.get("title", "Insight"))
            st.write(ins.get("explanation", ""))
            a, b, c, d = st.columns(4)
            a.metric("Records", ins.get("record_count", 0))
            b.metric("Unique sources", ins.get("unique_source_count", 0))
            c.metric("Confidence", ins.get("confidence_level", "unknown"))
            d.write(f"Label: **{ins.get('evidence_label','')}**")
            st.caption("Human validation status: **Pending** — this is a generated hypothesis. A reviewer must check the supporting quotes and URLs before it is treated as a finding.")
            st.write("**Customer problem/pattern:**", ins.get("customer_problem_or_pattern", ""))
            st.write("**Potential opportunity:**", ins.get("potential_product_opportunity", ""))
            st.write("**90-day repeat relevance:**", ins.get("relationship_to_90_day_repeat", ""))
            st.write("**Contradictory evidence / caveat:**", ins.get("contradictory_evidence", ""))
            st.write("**Limitations:**", ins.get("data_limitations", ""))
            st.write("**Supporting quotes:**")
            for q in ins.get("supporting_quotes", []):
                st.markdown(f"- \"{q.get('quote','')}\"  \n  Source: {q.get('url','')}")
            st.caption(f"Categories: {', '.join(ins.get('service_categories', [])) or 'unknown'} | Cities: {', '.join(ins.get('cities', [])) or 'unknown'}")

    st.download_button("Download insights (JSON)", data=json.dumps(insights, ensure_ascii=False, indent=2), file_name="insights.json", mime="application/json")


def page_semantic_search(df: pd.DataFrame) -> None:
    st.title("Semantic Research Assistant")
    st.caption("Semantic search over ingested records with evidence-backed results and an abstention path when the evidence is thin.")

    if df.empty:
        st.info("Upload data first.")
        return

    c1, c2 = st.columns([1, 1])
    with c1:
        if st.button("Build / Refresh Search Index", type="primary"):
            with st.spinner("Indexing records (embedding + ChromaDB)..."):
                report = index_records(load_records())
            st.session_state["last_index_report"] = report
            if report.get("status") == "ok":
                st.success(f"Indexed {report.get('indexed', 0)} record(s).")
            else:
                st.warning(f"Index status: {report.get('status')}. {report.get('error','')}")

    if st.session_state.get("last_index_report"):
        with st.expander("Last index report"):
            st.json(st.session_state["last_index_report"])

    st.markdown("**Example questions**")
    examples = [
        "Why do customers use local service providers instead of platforms?",
        "What do customers expect after completing a home service?",
        "What prevents customers from discovering other home services?",
        "What motivates customers to book again?",
        "What do customers do when they need another service?",
    ]
    ex = st.selectbox("Pick an example (or type your own below)", [""] + examples)
    query = st.text_area("Ask a research question", value=ex or "", placeholder="Type a question about customer behaviour...")
    n_results = st.slider("Number of evidence records to retrieve", 3, 10, 5)

    if st.button("Search evidence"):
        q = (query or "").strip()
        if not q:
            st.error("Please enter a question.")
            return
        with st.spinner("Searching..."):
            res = semantic_search(q, n_results=n_results)
        used_fallback = False
        if res.get("status") != "ok":
            # fallback to keyword search so feature still works without embeddings
            res = keyword_search(load_records(), q, n_results=n_results)
            used_fallback = True
            if res.get("status") != "ok_fallback":
                st.error(res.get("error") or "Search failed.")
                return

        matches = res.get("matches", [])
        if not matches:
            st.warning("Insufficient supporting evidence found for this question in the current dataset. The system is abstaining from generating a confident answer.")
            st.caption("Try uploading more relevant public feedback or rephrasing the question.")
            return

        if used_fallback:
            st.info("Semantic embedding index unavailable; showing keyword-based evidence matches (fallback). For full semantic search, install embedding deps and build the index.")
        else:
            st.success(f"Found {len(matches)} relevant evidence record(s).")

        # Evidence-backed response (grounded): optional LLM summary using ONLY retrieved evidence
        st.subheader("Evidence-backed findings (from retrieved records)")
        st.caption("This view uses retrieved records only. It does not invent facts beyond the records shown.")
        themes = []
        for m in matches:
            meta = m.get("metadata", {}) or {}
            t = meta.get("primary_theme") or ""
            if t:
                themes.append(t)
        if themes:
            top_theme = pd.Series(themes).value_counts().index[0]
            st.write(f"Most common theme among retrieved evidence: **{top_theme}** (based on retrieved records only).")

        if st.checkbox("Generate grounded AI answer from retrieved evidence (Groq)", value=False):
            try:
                from src.classification import _get_client, _model_name  # reuse configured client
                client, err = _get_client()
                if err:
                    st.warning(err)
                else:
                    evidence = []
                    for i, m in enumerate(matches, start=1):
                        meta = m.get("metadata", {}) or {}
                        evidence.append({
                            "evidence_id": i,
                            "record_id": meta.get("record_id",""),
                            "url": meta.get("original_url",""),
                            "source_platform": meta.get("source_platform",""),
                            "theme": meta.get("primary_theme",""),
                            "quote_or_text": (m.get("document") or "")[:500],
                        })
                    prompt = {
                        "question": q,
                        "rules": [
                            "Use ONLY the evidence provided.",
                            "Do not fabricate quotes, URLs, stats, or causes.",
                            "If evidence is insufficient, say so clearly.",
                            "Cite evidence IDs and URLs.",
                            "Distinguish observed evidence vs hypothesis."
                        ],
                        "evidence": evidence
                    }
                    resp = client.chat.completions.create(
                        model=_model_name(),
                        temperature=0.1,
                        messages=[
                            {"role":"system","content":"You are an evidence-grounded research assistant. Return concise markdown. No fabrication."},
                            {"role":"user","content":json.dumps(prompt, ensure_ascii=False)}
                        ],
                    )
                    answer = resp.choices[0].message.content or ""
                    st.markdown("**Grounded answer (AI, evidence-cited):**")
                    st.write(answer)
            except Exception as e:
                st.error(f"Could not generate grounded answer: {e}")

        for i, m in enumerate(matches, start=1):
            meta = m.get("metadata", {}) or {}
            with st.container(border=True):
                st.markdown(f"**Evidence {i}** â€” Record `{meta.get('record_id','')}`")
                cols = st.columns(4)
                cols[0].write(f"Source: {meta.get('source_platform','')}")
                cols[1].write(f"Category: {meta.get('service_category','')}")
                cols[2].write(f"City: {meta.get('city','')}")
                cols[3].write(f"Theme: {meta.get('primary_theme','')}")
                st.write(meta.get("original_url", ""))
                # show the stored document snippet
                doc = (m.get("document") or "").strip()
                if doc:
                    st.markdown("Supporting quotation/text (from record):")
                    st.write(doc[:800] + ("..." if len(doc) > 800 else ""))
                if m.get("distance") is not None:
                    st.caption(f"Vector distance: {m.get('distance'):.4f} (lower = closer)")
                if m.get("keyword_score") is not None:
                    st.caption(f"Keyword match score: {m.get('keyword_score')}")


def page_opportunity_prioritisation(df: pd.DataFrame) -> None:
    st.title("Opportunity Prioritisation")
    st.caption("Preliminary evidence-linked opportunity scoring. Scores are decision support, not proof of business impact.")

    insights = st.session_state.get("insights", [])
    if not insights:
        st.info("Generate insights first on the AI Insight Explorer page. You can still create a manual opportunity below.")
        if st.button("Generate baseline insights now"):
            st.session_state["insights"] = generate_theme_insights(load_records(), max_insights=6)
            st.rerun()
        return

    rows = []
    for ins in insights:
        # simple heuristic defaults (transparent)
        freq = min(5, max(1, int(ins.get("record_count", 1))))
        sources = min(5, max(1, int(ins.get("unique_source_count", 1))))
        confidence = {"low": 2, "medium": 3, "high": 4}.get(str(ins.get("confidence_level", "low")).lower(), 2)
        rows.append({
            "opportunity": ins.get("title", ""),
            "theme": ins.get("theme", ""),
            "frequency_evidence": freq,
            "severity": 3,
            "affected_situations": min(5, max(1, int(ins.get("record_count", 1)))),
            "repeat_booking_influence": 3,
            "customer_value": 3,
            "evidence_confidence": confidence,
            "feasibility": 3,
            "evidence_label": ins.get("evidence_label", ""),
            "record_count": ins.get("record_count", 0),
            "source_count": ins.get("unique_source_count", 0),
        })
    score_df = pd.DataFrame(rows)
    st.markdown("**Adjust scores manually (1-5).** Heuristic defaults are prefilled from evidence counts; they are not business impact measurements.")
    edited = st.data_editor(
        score_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "frequency_evidence": st.column_config.NumberColumn(min_value=1, max_value=5, step=1),
            "severity": st.column_config.NumberColumn(min_value=1, max_value=5, step=1),
            "affected_situations": st.column_config.NumberColumn(min_value=1, max_value=5, step=1),
            "repeat_booking_influence": st.column_config.NumberColumn(min_value=1, max_value=5, step=1),
            "customer_value": st.column_config.NumberColumn(min_value=1, max_value=5, step=1),
            "evidence_confidence": st.column_config.NumberColumn(min_value=1, max_value=5, step=1),
            "feasibility": st.column_config.NumberColumn(min_value=1, max_value=5, step=1),
        },
    )
    if not edited.empty:
        calc = edited.copy()
        calc["impact_score"] = calc[["frequency_evidence","severity","affected_situations","repeat_booking_influence","customer_value","evidence_confidence"]].mean(axis=1).round(2)
        calc["priority_score"] = (calc["impact_score"] * 0.7 + calc["feasibility"] * 0.3).round(2)
        st.subheader("Prioritisation matrix")
        st.plotly_chart(px.scatter(calc, x="feasibility", y="impact_score", size="record_count", color="theme", hover_name="opportunity", text="theme"), use_container_width=True)
        st.subheader("Ranked opportunities")
        st.dataframe(calc.sort_values(["priority_score","impact_score"], ascending=False), use_container_width=True, hide_index=True)
        st.caption("Note: frequency of mentions != business impact. Do not automatically select a final opportunity.")
        st.download_button("Download opportunity scores (CSV)", data=calc.to_csv(index=False).encode("utf-8-sig"), file_name="opportunity_scores.csv", mime="text/csv")


def page_evidence_log(df: pd.DataFrame) -> None:
    st.title("AI Evidence Log")
    st.caption("Validation and audit trail: sources, golden labels, AI-vs-human comparison, insight evidence, correction log, limitations and export.")
    if df.empty:
        st.info("No data loaded yet.")
        return

    st.subheader("A. Sources analyzed")
    work = df.copy()
    work["_source"] = work.get("source_platform", "").fillna("").replace("", "unknown")
    work["_date"] = work.get("publication_date", pd.Series([""] * len(work))).fillna("").astype(str)
    summary = (
        work.groupby("_source", dropna=False)
        .agg(
            record_count=("record_id", "count"),
            earliest_publication=("_date", lambda s: min([x for x in s if x] or [""])),
            latest_publication=("_date", lambda s: max([x for x in s if x] or [""])),
        )
        .reset_index()
        .rename(columns={"_source": "source_platform"})
        .sort_values("record_count", ascending=False)
    )
    st.dataframe(summary, use_container_width=True, hide_index=True)
    st.caption(
        "Collection method: public app-store review pages, public review/community sites and public posts, collected manually or through public endpoints. "
        "Original text and source URL are retained per record. No private Urban Company account, booking, payment or customer-contact data was used."
    )

    st.subheader("B. Golden dataset (manual labels) — target >= 20")
    golden = load_golden_labels()
    st.write(f"Labeled records: **{len(golden)}** / 20 minimum")
    if _is_classified(df).any():
        classified = df[_is_classified(df)].copy()
        options = classified["record_id"].astype(str).head(500).tolist()
        rid = st.selectbox("Select classified record to label", options=options)
        rec = classified[classified["record_id"].astype(str) == str(rid)].iloc[0].to_dict()
        st.markdown("**Original text**")
        st.write(rec.get("original_text", ""))
        st.markdown(f"**AI theme:** {rec.get('primary_theme','')}  |  **AI sentiment:** {rec.get('sentiment','')}")
        with st.form("golden_label_form"):
            human_theme = st.text_input("Human primary theme", value=str(rec.get("primary_theme", "")))
            human_sentiment = st.selectbox("Human sentiment", ["positive","negative","neutral","mixed","unknown"], index=["positive","negative","neutral","mixed","unknown"].index(str(rec.get("sentiment","unknown")) if str(rec.get("sentiment","unknown")) in ["positive","negative","neutral","mixed","unknown"] else "unknown"))
            notes = st.text_area("Human notes / why different", value="")
            save = st.form_submit_button("Save label")
            if save:
                upsert_golden_label({
                    "record_id": str(rec.get("record_id")),
                    "original_url": rec.get("original_url", ""),
                    "human_primary_theme": human_theme,
                    "ai_primary_theme": rec.get("primary_theme", ""),
                    "human_sentiment": human_sentiment,
                    "ai_sentiment": rec.get("sentiment", ""),
                    "notes": notes,
                    "labeled_at": utc_now_iso(),
                    "evidence_quote": rec.get("evidence_quote", ""),
                })
                st.success("Saved golden label.")
                st.rerun()
    else:
        st.info("Classify records first to create AI-vs-human labels.")

    if golden:
        st.dataframe(pd.DataFrame(golden), use_container_width=True, hide_index=True)

    st.subheader("C. AI vs Human evaluation")
    if golden:
        eval_result = evaluate_golden(load_records(), golden)
        c1,c2,c3 = st.columns(3)
        c1.metric("Evaluated labels", eval_result.get("evaluated", 0))
        c2.metric("Theme agreement", f"{(eval_result.get('theme_agreement_rate') or 0)*100:.1f}%" if eval_result.get("theme_agreement_rate") is not None else "n/a")
        c3.metric("Sentiment agreement", f"{(eval_result.get('sentiment_agreement_rate') or 0)*100:.1f}%" if eval_result.get("sentiment_agreement_rate") is not None else "n/a")
        st.dataframe(pd.DataFrame(eval_result.get("rows", [])), use_container_width=True, hide_index=True)
    else:
        st.info("No golden labels yet.")

    st.subheader("D. Insight evidence")
    insights = st.session_state.get("insights", [])
    if not insights:
        st.info("Generate insights on the AI Insight Explorer page to populate this section. Each insight keeps its supporting quotes, URLs, confidence and limitations.")
    else:
        for ins in insights[:10]:
            with st.container(border=True):
                st.markdown(f"**{ins.get('title', 'Insight')}**")
                st.write(ins.get("explanation", ""))
                st.write(
                    f"Confidence: **{ins.get('confidence_level', 'unknown')}** · "
                    f"Label: **{ins.get('evidence_label', '')}** · "
                    f"Records: **{ins.get('record_count', 0)}** · "
                    f"Sources: **{ins.get('unique_source_count', 0)}**"
                )
                st.write("Limitations:", ins.get("data_limitations", ""))
                quotes = ins.get("supporting_quotes", []) or []
                if quotes:
                    st.dataframe(pd.DataFrame(quotes), use_container_width=True, hide_index=True)

    st.subheader("E. AI correction log (2-3 genuine examples)")
    corrections = load_corrections()
    with st.form("correction_form"):
        corr_id = st.text_input("Record ID (optional)", value="")
        original_ai = st.text_area("Original AI output (what was wrong)", height=80)
        human_correction = st.text_area("Human correction", height=80)
        reason = st.text_area("Reason for correction", height=80)
        add = st.form_submit_button("Add correction example")
        if add:
            if original_ai.strip() and human_correction.strip():
                add_correction({"record_id": corr_id, "original_ai_output": original_ai, "human_correction": human_correction, "reason": reason, "created_at": utc_now_iso()})
                st.success("Correction saved.")
                st.rerun()
            else:
                st.error("Please fill original AI output and human correction.")
    st.write(f"Correction examples: **{len(corrections)}** (target 2-3)")
    if corrections:
        st.dataframe(pd.DataFrame(corrections), use_container_width=True, hide_index=True)

    st.subheader("F. Research limitations / bias")
    st.markdown("""
- **Negative-review bias:** vocal dissatisfied users may be overrepresented.
- **Silent non-returners:** users who simply don't come back may leave no public trace.
- **Platform bias:** app stores/Reddit/forums represent different populations.
- **Attribution bias:** complaints do not prove churn causation.
- **No private retention data:** public feedback cannot provide actual 90-day repeat rates.
- **Missing metadata:** city and service category are blank for many records and are not inferred.
- **Validation limits:** the golden labels are a lightweight internal review, not an independent audit. Three small MVP usability checks are documented in the final submission; they provide early feedback, not booking-conversion evidence.
""")

    st.subheader("Export AI Evidence Log")
    payload = build_evidence_log_payload(load_records(), load_golden_labels(), load_corrections(), insights)
    c1, c2 = st.columns(2)
    with c1:
        st.download_button("Download AI Evidence Log (JSON)", data=json.dumps(payload, ensure_ascii=False, indent=2), file_name="ai_evidence_log.json", mime="application/json", use_container_width=True)
    with c2:
        st.download_button("Download records (CSV)", data=df.to_csv(index=False).encode("utf-8-sig"), file_name="records_export.csv", mime="text/csv", use_container_width=True)


def page_kpi_decomposition(df: pd.DataFrame) -> None:
    st.title("Business KPI Decomposition")
    st.caption("Connect the 90-day repeat-booking business outcome to measurable customer behaviours. Public feedback does not provide actual retention numbers.")
    st.markdown("""**Business outcome:** Increase % of customers completing another qualifying service booking within 90 days of anchor booking.
**Anchor:** first completed booking in selected month in core category (InstaHelp excluded). **Repeat:** any subsequent completed booking in any category within 90 days. Redos/warranty/refunds excluded.""")
    decomp = pd.DataFrame([
        {"level":"Business outcome","item":"% customers with another qualifying booking within 90 days of anchor booking","metric_type":"North Star / business outcome","data_source":"Private business data (required)","can_measure_in_mvp":"No (private data)"},
        {"level":"Customer behaviour","item":"Customer identifies next home-service need and considers UC","metric_type":"Leading indicator","data_source":"Survey/interview + product events","can_measure_in_mvp":"Partially (proxy)"},
        {"level":"Customer behaviour","item":"Customer returns to app/platform within 90 days","metric_type":"Leading indicator","data_source":"Product analytics","can_measure_in_mvp":"No (private data)"},
        {"level":"Product outcome","item":"User gets a useful maintenance/next-step plan","metric_type":"Product outcome metric","data_source":"MVP usage + feedback","can_measure_in_mvp":"Yes"},
        {"level":"Possible intervention","item":"Evidence-led post-service guidance / next-need discovery (non-promotional)","metric_type":"Experiment","data_source":"MVP + research","can_measure_in_mvp":"Prototype only"},
        {"level":"Guardrail","item":"Unnecessary recommendation rate / user-reported annoyance","metric_type":"Guardrail","data_source":"MVP feedback/testing","can_measure_in_mvp":"Yes (small sample)"},
    ])
    st.dataframe(decomp, use_container_width=True, hide_index=True)
    st.info("Do not claim public feedback provides actual retention numbers. Use this as a hypothesis map to be validated with product analytics and primary research.")

def _render_survey_table(sdf: pd.DataFrame, label: str = "") -> None:
    if label:
        st.caption(label)
    st.write(f"Loaded {len(sdf)} response(s), {len(sdf.columns)} column(s).")
    st.dataframe(sdf.head(50), use_container_width=True)
    cols = st.multiselect(
        "Select columns to summarize",
        options=list(sdf.columns),
        default=list(sdf.columns)[: min(5, len(sdf.columns))],
        key=f"survey_cols_{label or 'upload'}",
    )
    for c in cols:
        vc = sdf[c].fillna("(blank)").astype(str).value_counts().head(10).reset_index()
        vc.columns = [c, "count"]
        st.write(f"Column: {c}")
        st.dataframe(vc, use_container_width=True, hide_index=True)


def page_survey_interview(df: pd.DataFrame) -> None:
    st.title("Primary Research Integration")
    st.caption("Survey + interview evidence, kept separate from public feedback. Small samples are directional, not representative.")
    st.subheader("Survey responses (CSV)")
    survey_file = st.file_uploader("Upload survey CSV (optional — a 9-response sample is preloaded)", type=["csv"], key="survey_csv")
    preloaded = ROOT / "docs/survey_responses.csv"
    if survey_file is not None:
        try:
            _render_survey_table(pd.read_csv(survey_file), "Uploaded survey")
        except Exception as e:
            st.error(f"Could not read survey CSV: {e}")
    elif preloaded.exists():
        try:
            _render_survey_table(pd.read_csv(preloaded), "Preloaded public sample (9 responses, 2026-11-24 to 2026-12-09)")
        except Exception as e:
            st.error(f"Could not read preloaded survey CSV: {e}")
    synthesis = ROOT / "docs/survey_synthesis.md"
    if synthesis.exists():
        with st.expander("Preloaded survey synthesis (read-only)"):
            st.markdown(synthesis.read_text(encoding="utf-8"))
    st.divider()
    st.subheader("Interview notes")
    st.caption("No interview transcripts have been completed yet. Four survey respondents said they were open to a follow-up; do not invent notes.")
    notes = st.text_area("Paste interview notes (keep source anonymous)", height=160, placeholder="Only paste real, consented notes. Do not fabricate.")
    if st.button("Save interview note (local session)"):
        if not notes.strip():
            st.error("Please paste a real note first.")
        else:
            notes_list = st.session_state.get("interview_notes", [])
            notes_list.append({"saved_at": utc_now_iso(), "note": notes})
            st.session_state["interview_notes"] = notes_list
            st.success("Saved in session.")
    if st.session_state.get("interview_notes"):
        st.dataframe(pd.DataFrame(st.session_state["interview_notes"]), use_container_width=True, hide_index=True)

def page_problem_definition(df: pd.DataFrame) -> None:
    st.title("Problem Definition Workspace")
    st.caption("Define and compare candidate problems based on evidence. Do not auto-select.")
    hypothesis_path = ROOT / "docs/problem_hypothesis.md"
    if hypothesis_path.exists():
        with st.expander("Current provisional selection (read-only)", expanded=False):
            st.markdown(hypothesis_path.read_text(encoding="utf-8"))
    template = {"target_customer_segment":"","customer_scenario":"","customer_journey":"","product_outcome":"","customer_pain_point":"","root_cause_hypothesis":"","existing_workaround":"","customer_value":"","business_value":"","supporting_evidence":"","confidence_level":"low/medium/high","assumptions_requiring_validation":"","evidence_label":"Requires primary research validation"}
    problems = st.session_state.get("problem_candidates", [])
    with st.form("problem_form"):
        values = {}
        for k,v in template.items():
            values[k] = st.text_area(k.replace('_',' ').title(), value=v, height=68)
        submitted = st.form_submit_button("Add candidate problem")
        if submitted:
            values["created_at"] = utc_now_iso()
            problems.append(values)
            st.session_state["problem_candidates"] = problems
            st.success("Added candidate problem.")
    if problems:
        st.dataframe(pd.DataFrame(problems), use_container_width=True, hide_index=True)
        st.download_button("Download problem candidates (JSON)", data=json.dumps(problems, ensure_ascii=False, indent=2), file_name="problem_candidates.json", mime="application/json")
    else:
        st.info("No problem candidates yet. Add candidates after reviewing evidence.")

def page_delivery_workspace(df: pd.DataFrame) -> None:
    st.title("Delivery Workspace (Testing, Metrics, Risks)")
    st.caption("Mandatory assignment artifacts: MVP test template, success metrics, risk register, submission checklist. No fabricated results.")

    st.subheader("MVP User Testing Template (exportable)")
    template_path = ROOT / "docs/mvp_user_testing_template.csv"
    if template_path.exists():
        test_rows = pd.read_csv(template_path)
    else:
        test_rows = pd.DataFrame([{"user_id":"U1","segment":"","scenario":"","initial_expectation":"","task_completed":"","observed_behaviour":"","confusion_or_friction":"","user_feedback":"","feature_usefulness":"","suggestions":"","next_iteration_change":""}])
    edited = st.data_editor(test_rows, num_rows="dynamic", use_container_width=True, key="mvp_test_rows")
    st.download_button("Download test template (CSV)", data=edited.to_csv(index=False).encode('utf-8-sig'), file_name="mvp_user_testing_template.csv", mime="text/csv")
    st.caption("These are blank protocol rows. Only fill them with real, consented test notes. Internal QA walkthroughs are documented separately in docs/mvp_validation.md and are not counted as user tests.")

    st.subheader("Success Metrics (definitions)")
    metrics = pd.DataFrame([
        {"metric":"90-day repeat booking rate","type":"North Star/Business outcome","definition":"% of customers with another qualifying completed booking within 90 days of anchor booking (excl. redos/warranty/refunds)","data_source":"Private UC business data","can_measure_in_mvp":"No"},
        {"metric":"Tool-selection accuracy","type":"AI-agent metric","definition":"% of requests where agent chose appropriate tool/action","data_source":"MVP logs/manual eval","can_measure_in_mvp":"Yes"},
        {"metric":"Task completion rate","type":"AI-agent/product metric","definition":"% of test users completing core MVP task","data_source":"MVP testing","can_measure_in_mvp":"Yes"},
        {"metric":"Correct abstention rate","type":"AI-agent metric","definition":"% of insufficient-evidence cases where system abstained instead of guessing","data_source":"Evaluation set","can_measure_in_mvp":"Yes"},
        {"metric":"Unsupported recommendation rate","type":"Guardrail","definition":"% of recommendations without evidence/need","data_source":"Manual audit","can_measure_in_mvp":"Yes"},
        {"metric":"Unnecessary recommendation rate (user-judged)","type":"Customer-welfare guardrail","definition":"% of recommendations users judged unnecessary","data_source":"User testing","can_measure_in_mvp":"Yes"},
    ])
    st.dataframe(metrics, use_container_width=True, hide_index=True)

    st.subheader("Risk Register (template)")
    risks = pd.DataFrame([
        {"risk":"AI hallucinated insight/quote","why_it_matters":"Misleads product decisions","likelihood":"Medium","impact":"High","mitigation":"Evidence grounding + citation validation + abstention","monitoring_signal":"Unsupported-claim rate"},
        {"risk":"Incorrect tool/action selection","why_it_matters":"Wrong output or poor UX","likelihood":"Medium","impact":"Medium","mitigation":"Constrained tools + tests + logs","monitoring_signal":"Tool-selection accuracy"},
        {"risk":"Unnecessary recommendations","why_it_matters":"Harms trust and welfare","likelihood":"Medium","impact":"High","mitigation":"Need-check + guardrails + user feedback","monitoring_signal":"Unnecessary recommendation rate"},
        {"risk":"Low adoption","why_it_matters":"No product impact","likelihood":"Medium","impact":"Medium","mitigation":"Validate problem with real users; simplify MVP","monitoring_signal":"Task completion/return use"},
        {"risk":"Privacy leakage in uploads","why_it_matters":"Trust/legal risk","likelihood":"Low","impact":"High","mitigation":"PII detection/redaction guidance; no private DB access","monitoring_signal":"PII incidents"},
    ])
    st.data_editor(risks, num_rows="dynamic", use_container_width=True, key="risk_rows")
    risk_doc = ROOT / "docs/risk_register.md"
    if risk_doc.exists():
        with st.expander("Open the full final risk register (markdown)"):
            st.markdown(risk_doc.read_text(encoding="utf-8"))
    st.caption("The editable table is a working register; the markdown file is the final narrative version with triggers and owners.")

    st.subheader("Presentation Summary (maximum 10 slides)")
    slides = pd.DataFrame([
        {"slide": "1. Title", "message_led_title": "The service ends. The next decision begins.", "content_status": "Final", "notes": "Title, one-line scope, links to both apps and the AI Evidence Log. No personal names."},
        {"slide": "2. Business metric decomposition", "message_led_title": "The outcome is a second qualifying booking within 90 days, not app engagement", "content_status": "Defined", "notes": "North Star, leading indicator, product outcome, guardrail."},
        {"slide": "3. AI Discovery Engine", "message_led_title": "From 189 public posts to traceable evidence in five moves", "content_status": "Built and seeded", "notes": "Ingest → clean → classify → embed/search → evidence-backed insights → evidence log."},
        {"slide": "4. Discovery findings", "message_led_title": "Public complaints cluster around service quality, price clarity, reliability and support", "content_status": "Final sample finding", "notes": "Use actual counts and source links from the Evidence Log; do not generalize to all customers."},
        {"slide": "5. User research", "message_led_title": "Convenience drives use, but the next step after service is often unclear", "content_status": "Survey synthesized (9 responses)", "notes": "Use docs/survey_synthesis.md; small sample, directional only. No separate customer interviews."},
        {"slide": "6. Target segment and problem", "message_led_title": "After a service, customers need a clear next step - not a push to book", "content_status": "Provisional selection", "notes": "See docs/problem_hypothesis.md; three small usability checks are documented and a larger validation round would strengthen the selection."},
        {"slide": "7. Solution and MVP", "message_led_title": "A non-promotional plan assistant helps customers decide the next home-care step", "content_status": "Prototype built", "notes": "No booking/payments; abstains when context is insufficient; explains why."},
        {"slide": "8. MVP testing", "message_led_title": "Three UC customers tested the assistant with real home-service concerns", "content_status": "Three small usability checks documented", "notes": "Users tried real concerns and gave early feedback. No booking conversion was measured; next improvement is more issue-specific guidance."},
        {"slide": "9. Success metrics", "message_led_title": "Measure task completion and correct abstention alongside welfare guardrails", "content_status": "Defined", "notes": "Include tool-selection accuracy, unsupported recommendation rate, unnecessary recommendation rate."},
        {"slide": "10. Risks and limitations", "message_led_title": "Evidence gaps and provider/rate-limit risks are explicit, monitored and bounded", "content_status": "Defined", "notes": "Sampling bias, silent non-returners, AI hallucination, privacy, low adoption."},
    ])
    st.dataframe(slides, use_container_width=True, hide_index=True)
    st.caption("The final revised deck is docs/NL_UrbanCompany.pdf. It includes the three small MVP usability checks, the 9-response survey scope and the remaining limitations without claiming booking-conversion impact.")

    st.subheader("Submission Checklist")
    checklist = pd.DataFrame([
        {"deliverable": "Public discovery engine", "requirement": "Deployable and publicly accessible", "status": "Deployed; auto-seeds public sample", "location": "Streamlit discovery app URL"},
        {"deliverable": "Public customer-facing MVP", "requirement": "Separate app, not a generic chatbot", "status": "Deployed", "location": "Streamlit MVP URL"},
        {"deliverable": "Evidence log export", "requirement": "Traceable sources and evidence payload", "status": "Export + formatted PDF", "location": "AI Evidence Log page + docs/AI_Evidence_Log.pdf"},
        {"deliverable": "Public feedback dataset", "requirement": "Public/permitted data only", "status": "170 usable; committed seed", "location": "data/seed/records_classified.json (CSV also available)"},
        {"deliverable": "Classification", "requirement": "All usable records classified", "status": "Completed", "location": "data/processed/records_classified.json + evidence log"},
        {"deliverable": "Survey responses", "requirement": "10-15+ real responses", "status": "Partial (9 responses; directional)", "location": "docs/survey_responses.csv + docs/survey_synthesis.md"},
        {"deliverable": "Golden dataset", "requirement": "At least 20 manual labels", "status": "Done (24 labels)", "location": "data/golden/golden_labels.json + AI Evidence Log"},
        {"deliverable": "Correction log", "requirement": "2-3 genuine corrections", "status": "Done (3 corrections)", "location": "data/golden/corrections.json + AI Evidence Log"},
        {"deliverable": "MVP user testing", "requirement": "At least 3 real users, no fabricated results", "status": "Done (3 small usability checks; no conversion claim)", "location": "Revised deck + AI Evidence Log + docs/mvp_validation.md"},
        {"deliverable": "Presentation summary", "requirement": "Maximum 10 slides with message-led titles", "status": "Final 10-slide PDF generated", "location": "docs/NL_UrbanCompany.pdf"},
        {"deliverable": "Secrets hygiene", "requirement": ".env and keys not committed", "status": "Confirmed", "location": "Git tracked files"},
        {"deliverable": "No private UC data", "requirement": "No account access, bookings or private analytics", "status": "Confirmed by design", "location": "Both apps"},
    ])
    st.dataframe(checklist, use_container_width=True, hide_index=True)
    st.caption("Status reflects the final revised artifacts on 13 Dec 2026. Limitations remain explicit; no booking-conversion impact is claimed.")

def main() -> None:
    _init_state()
    init_db()
    _seed_public_sample_if_empty()

    st.sidebar.title("Home Service Intelligence")
    st.sidebar.caption("Discovery engine — public evidence with traceable sources")
    if st.session_state.get("demo_seeded"):
        st.sidebar.info("Preloaded 170-record public sample. Upload your own data to replace or extend it.")
    _sidebar_upload()

    page = st.sidebar.radio(
        "Navigate",
        [
            "Executive Overview",
            "Customer Feedback Explorer",
            "Theme Analysis",
            "AI Insight Explorer",
            "Semantic Research Assistant",
            "Opportunity Prioritisation",
            "AI Evidence Log",
            "Business KPI Decomposition",
            "Primary Research Integration",
            "Problem Definition Workspace",
            "Delivery Workspace",
        ],
    )

    df = _load_df()
    if not df.empty and _is_classified(df).any() and not st.session_state.get("insights"):
        try:
            st.session_state["insights"] = generate_theme_insights(load_records(), max_insights=6)
        except Exception:
            pass
    if page == "Executive Overview":
        page_overview(df)
    elif page == "Customer Feedback Explorer":
        page_feedback_explorer(df)
    elif page == "Theme Analysis":
        page_theme_analysis(df)
    elif page == "AI Insight Explorer":
        page_insight_explorer(df)
    elif page == "Semantic Research Assistant":
        page_semantic_search(df)
    elif page == "Opportunity Prioritisation":
        page_opportunity_prioritisation(df)
    elif page == "AI Evidence Log":
        page_evidence_log(df)
    elif page == "Business KPI Decomposition":
        page_kpi_decomposition(df)
    elif page == "Primary Research Integration":
        page_survey_interview(df)
    elif page == "Problem Definition Workspace":
        page_problem_definition(df)
    elif page == "Delivery Workspace":
        page_delivery_workspace(df)

    st.sidebar.divider()
    st.sidebar.caption("Note: Public/permitted data only. No fabricated evidence. AI outputs require validation.")


if __name__ == "__main__":
    main()






