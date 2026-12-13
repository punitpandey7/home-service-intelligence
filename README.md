# Home Service Intelligence

A simple question sits behind this project: **after a home service is completed, what should the customer do next?**

Sometimes the answer is another booking. Often it is not. This project looks at that post-service moment using public customer feedback, a small survey and a working prototype. The goal is not to push another booking; it is to help the customer make a clear, sensible next decision.

## Review the submission

| Deliverable | Direct link |
|---|---|
| **Discovery Engine — live app** | https://home-service-intelligence-uudbkzwapptfkrahfbtvvps.streamlit.app/ |
| **Home Care Plan Assistant — live MVP** | https://home-service-intelligence-ehmdyfrmbwncutuyougjeb.streamlit.app/ |
| **AI Evidence Log — PDF** | https://github.com/punitpandey7/home-service-intelligence/blob/main/docs/AI_Evidence_Log.pdf |
| **Submission deck — 10-slide PDF** | https://github.com/punitpandey7/home-service-intelligence/blob/main/docs/NL_UrbanCompany.pdf |

## What was built

### 1. Discovery Engine

A research workspace for public customer feedback. It cleans and deduplicates records, classifies themes, retrieves supporting quotes and keeps every source URL visible. It also includes semantic search, evidence-backed insights, an opportunity matrix, the KPI tree and the research/validation notes.

The current public sample contains **189 collected posts, 170 usable records and 170/170 classified records**.

### 2. Home Care Plan Assistant

A separate customer-facing MVP for the “what next?” moment. A customer shares the last service, what is happening now and how they prefer to handle home care. The assistant returns a short plan, asks clarifying questions when the situation is unclear, and can say **“no new service needed right now.”**

It does not book services, take payments, contact professionals or connect to Urban Company accounts. If the AI call is unavailable, a rule-based fallback keeps the core flow usable.

## What the evidence says

- Public feedback most often mentions **service quality, professional reliability, pricing clarity and customer support**.
- The survey has **9 responses**. Convenience matters, but people also mention “no need right now”, quicker local help and uncertainty about the next step.
- Three small MVP usability checks are documented in the submission. Users tried real household concerns and valued issue-specific, non-pushy guidance.
- The next improvement is to make guidance more specific to the issue and clearer about when waiting or doing nothing is reasonable.

One survey respondent put the trade-off plainly: **“The salon booking went really well, so I booked it again. For small repairs the local person is quicker.”** That is the kind of nuance this project tries to preserve: a good experience can bring someone back, but it does not remove the alternatives they already trust.

These are early signals from a limited sample, not market-wide conclusions or proof of improved repeat booking.

## Run locally

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Add `GROQ_API_KEY` to `.env` for AI features. Then run the two apps separately:

```powershell
python -m streamlit run app/streamlit_app.py
python -m streamlit run app/mvp_app.py
```

The discovery app automatically loads the committed public sample from `data/seed/` when its local database is empty.

## Checks

```powershell
python -m pytest -q
python scripts/smoke_test_apps.py
```

Current result: **5 automated tests passed** and the Streamlit smoke test passed all **11 discovery pages + 4 deterministic MVP cases**.

## Project map

```text
app/           # Discovery Engine and the separate MVP
src/           # Ingestion, cleaning, classification, search and evidence logic
scripts/       # Reproducible batch classification, artifact generation and smoke tests
data/seed/     # Public demo dataset
data/golden/   # Final golden labels and correction log
docs/          # Submission PDFs, research synthesis and validation notes
tests/         # Automated tests
```

## Boundaries and limitations

- Public/permitted data only; no private bookings, transactions or customer-contact data.
- Public reviews over-represent people with strong experiences. Counts describe this sample, not all Urban Company customers.
- The survey is small and directional. The three usability checks are early qualitative feedback, not a conversion study.
- The 90-day repeat metric is defined, but measuring it requires appropriate private booking data.
- Golden labels were reviewed internally and are not an independent accuracy audit.
- Missing city and service-category metadata is left unknown rather than invented.
