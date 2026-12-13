# Home Service Intelligence

An evidence-led research workspace for understanding why customers do or do not complete another Urban Company booking within 90 days, plus a separate AI-native customer MVP built on the provisional problem.

> Public data only. No private Urban Company account, booking, payment or customer-contact data is used. Research outputs are labelled as evidence, hypothesis or requiring validation. The MVP is a prototype and does not book services.

## Live apps

- **AI Discovery Engine:** https://home-service-intelligence-uudbkzwapptfkrahfbtvvps.streamlit.app/
- **Home Care Plan Assistant (MVP):** https://home-service-intelligence-ehmdyfrmbwncutuyougjeb.streamlit.app/
- **AI Evidence Log:** https://github.com/punitpandey7/home-service-intelligence/blob/main/docs/AI_Evidence_Log.pdf
- **Submission deck:** https://github.com/punitpandey7/home-service-intelligence/blob/main/docs/submission_deck.pdf

The two apps are deployed separately. The MVP is not a generic chatbot: it returns a structured next-step plan, can ask clarifying questions and can say that no service is needed right now.

## What is inside

### 1. AI Discovery Engine (`app/streamlit_app.py`)

A research workspace that:

- ingests public CSV/JSON feedback;
- cleans, validates and deduplicates records while preserving the original text;
- classifies records with Groq into themes, customer needs, pain points, sentiment, repeat/non-return signals and evidence quotes;
- supports semantic search with Sentence Transformers + ChromaDB, with keyword fallback;
- groups evidence into insights and a transparent opportunity matrix;
- keeps source URLs visible and exports an AI Evidence Log.

The dashboard includes Executive Overview, Customer Feedback Explorer, Theme Analysis, AI Insight Explorer, Semantic Research Assistant, Opportunity Prioritisation, AI Evidence Log, Business KPI Decomposition, Primary Research, Problem Definition and Delivery Workspace pages.

### 2. Home Care Plan Assistant (`app/mvp_app.py`)

A separate customer-facing prototype for the "what next?" moment after a home service.

- Input: last service, rough date, household context, current concern and handling preference.
- Output: a short structured plan, a reason for each step, a safety note when relevant, or "no new service needed now".
- Abstains or asks clarifying questions when the context is too thin.
- No booking, payments, professional contact, discounts, coupons, memberships or pricing advice.
- Has a rule-based fallback when the LLM is unavailable.

## Current evidence status

- Public records collected: **189**.
- Usable records after cleaning/dedupe: **170**.
- AI-classified records: **170/170** (batch classification with checkpoints and retries).
- Public source mix: Google Play, Apple App Store, Trustpilot, Reddit, MouthShut and ConsumerComplaints.
- Golden labels: **24**, prepared from real public records with review notes.
- Genuine AI corrections: **3**.
- Survey responses: **9** (24 Nov - 9 Dec 2026). Small and directional, not representative.
- External MVP validation: **three small usability checks with UC customers** are reported in the revised submission deck and evidence log. Users tried real home-service concerns and gave early feedback; booking conversion was not measured. Internal QA walkthroughs remain documented separately.

The committed seed in `data/seed/records_classified.json` keeps the public demo populated even when Streamlit Community Cloud resets its ephemeral storage.

## Submission artifacts

- `docs/submission_deck.pdf` - final 10-slide deck.
- `docs/AI_Evidence_Log.pdf` - formatted, citation-linked evidence log.
- `docs/AI_Evidence_Log.md` - plain-text pointer and status.
- `docs/presentation_summary.md` - slide-by-slide summary.
- `docs/survey_synthesis.md` - survey findings and limitations.
- `docs/problem_hypothesis.md` - provisional segment/problem selection.
- `docs/mvp_validation.md` - internal QA notes + real-user test protocol.
- `docs/measurement_plan.md` - metric tree, targets and decision rules.
- `docs/risk_register.md` - final risk register.
- `docs/architecture.md` - architecture, data flow, fallbacks and privacy boundary.
- `docs/test_results.md` - automated/app smoke tests and known limitations.
- `docs/final_submission.md` - link pack and pre-submit checks.
- `data/golden/golden_labels.json` and `data/golden/corrections.json`.

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Set `GROQ_API_KEY` in `.env` for AI features. `GROQ_MODEL` defaults to `openai/gpt-oss-120b`. The discovery app keeps non-AI features available without a key; the MVP falls back to a rule-based plan.

## Run locally

```powershell
python -m streamlit run app/streamlit_app.py
python -m streamlit run app/mvp_app.py
```

## Tests

```powershell
python -m pytest -q
```

Current result: **5 passed**. The tests cover ingestion/cleaning, evidence-backed insight shape and the committed evidence artifacts. They do not call the Groq API. The Streamlit smoke test (`python scripts/smoke_test_apps.py`) also passes 11 discovery pages and 4 deterministic MVP cases with **0 failures**.

## Regenerate the seed, deck and evidence log

```powershell
$env:PYTHONPATH = "D:\Urban Company"
python scripts\generate_submission_artifacts.py
```

This writes the public seed JSON/CSV and renders the deck/evidence log with headless Chrome. Chrome is used only as the PDF renderer; the app does not depend on it at runtime.

To re-run the batch classifier (resumable, checkpointed):

```powershell
$env:PYTHONPATH = "D:\Urban Company"
python scripts\classify_records_batch.py --batch-size 5 --delay 30
```

## Deploy on Streamlit Community Cloud

- Push the repo to GitHub (`main`). Do not commit `.env`.
- Discovery app main file: `app/streamlit_app.py`.
- MVP main file: `app/mvp_app.py` (separate app).
- Add the secret:
  ```toml
  GROQ_API_KEY = "..."
  GROQ_MODEL = "openai/gpt-oss-120b"
  ```
- The discovery app auto-seeds `data/seed/records_classified.json` if its database is empty.

## Repo layout

```text
app/                  # Streamlit apps (discovery + separate MVP)
src/                  # ingestion, cleaning, classification, search, insights, evidence log
scripts/              # batch classifier + artifact generator
data/raw/             # raw public data (local; not committed)
data/processed/       # processed outputs/DB/chroma (local; not committed)
data/seed/            # committed public demo seed
data/golden/          # golden labels + correction log
docs/                 # research, submission and validation documents
tests/                # automated tests
prd.md                # product requirements
master.md             # implementation guide
```

## Known limitations

- Public reviews over-represent vocal and unhappy users; counts describe the sample, not the customer base.
- City and service-category metadata is missing for many public records and is never invented.
- Public feedback cannot measure an actual 90-day repeat rate.
- The 24 golden labels are a lightweight internal review signal, not an independent audit or an accuracy study.
- The survey has 9 responses and no separate customer interviews; findings are directional. The three MVP usability checks are early qualitative feedback, not evidence of improved repeat booking.
- A production rollout would need private cohort data, support instrumentation and a proper experiment design.
