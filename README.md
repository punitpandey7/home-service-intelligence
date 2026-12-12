# Home Service Intelligence

An evidence-led research and product workspace for understanding why customers do or do not complete another home-service booking within 90 days, and for prototyping a customer-facing AI-native MVP based on validated findings.

## Live apps
- Discovery engine: https://home-service-intelligence-uudbkzwapptfkrahfbtvvps.streamlit.app/
- Customer-facing MVP: https://home-service-intelligence-ehmdyfrmbwncutuyougjeb.streamlit.app/

Both apps are prototypes. Research outputs require validation; the MVP does not book services or access private data.

This repository contains two connected but distinct products:

1. **AI-powered Customer Discovery Engine** (`app/streamlit_app.py`) — ingests public customer feedback, cleans/classifies it, supports semantic search, and generates evidence-backed insights.
2. **AI-native Customer MVP** (`app/mvp_app.py`) — a separate customer-facing prototype (Home Care Plan Assistant) that generates a structured, non-promotional home-care plan from user input. It is a prototype pending validation with real research/users.

## Key principles
- Evidence over assumptions: insights must be traceable to source records and URLs.
- No fabricated data, quotes, or statistics.
- Public/permitted data only (no logged-in scraping, no private Urban Company data/app access).
- AI outputs are labeled as observed evidence, hypothesis, or requiring validation.
- Non-AI functionality remains available when an LLM API key is not configured.

## Setup

### 1. Create a virtual environment (recommended)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. Install dependencies
```powershell
pip install -r requirements.txt
```

### 3. Configure environment
Copy `.env.example` to `.env` and set values:
```powershell
Copy-Item .env.example .env
```

Required for AI features:
- `GROQ_API_KEY` — Groq API key for LLM classification/grounded answers.
- `GROQ_MODEL` — default is `openai/gpt-oss-120b` (use a model available to your key).

The apps still run with limited non-AI/rule-based fallback when no key is set.

## Run

### Discovery engine dashboard
```powershell
streamlit run app/streamlit_app.py
```

### Customer MVP (separate app)
```powershell
streamlit run app/mvp_app.py
```

## Current capabilities
- CSV/JSON upload, schema validation, dedupe/cleaning, original text preservation, SQLite storage.
- AI classification (Groq) into PRD themes/fields with explicit vs inferred repeat/non-return evidence.
- Semantic search (Sentence Transformers + ChromaDB) with evidence-backed retrieval and keyword fallback.
- Insight generation + opportunity prioritisation matrix.
- AI Evidence Log: golden dataset labeling, AI-vs-human agreement, correction log, export.
- KPI decomposition, survey/interview intake, problem definition workspace, delivery/testing/metrics/risk templates.
- MVP prototype with guardrails (no booking/transactions, no unnecessary recommendations).

## Data & safety notes
- Use only publicly accessible and permitted sources.
- Do not upload private customer data or secrets.
- Original source text is preserved during processing.
- The system abstains when evidence is insufficient.

## Deploy (Streamlit Community Cloud)
- Push repo to GitHub (`main` branch). Do **not** commit `.env`.
- App file path (discovery engine): `app/streamlit_app.py`
- For MVP, deploy as a separate Streamlit app with main file: `app/mvp_app.py`
- Add Secrets in Streamlit Cloud:
```toml
GROQ_API_KEY = "..."
GROQ_MODEL = "openai/gpt-oss-120b"
```

## Repo layout
```text
app/                  # Streamlit apps (discovery engine + MVP)
src/                  # Core modules (ingestion, cleaning, classification, search, insights, evidence log)
data/raw/             # Uploaded/raw datasets (not committed)
data/processed/       # Processed outputs/DB/chroma (not committed)
data/golden/          # Golden labels/corrections
docs/                 # Notes/docs
tests/                # Automated tests
prd.md                # Product requirements
master.md             # Implementation guide
```
