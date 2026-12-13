# Architecture

The project has two deliberately separate products:

1. **AI Discovery Engine** — a research workspace for public customer feedback.
2. **Home Care Plan Assistant** — a customer-facing AI-native MVP.

They share a repository and some utility modules, but they deploy independently and serve different users.

## 1. AI Discovery Engine

### Purpose

Turn messy public feedback into traceable evidence about why customers do or do not complete another home-service booking within 90 days.

### Runtime

- UI: Streamlit (`app/streamlit_app.py`)
- Data handling: pandas
- Storage: SQLite (`data/processed/app.db`)
- AI classification and synthesis: Groq (`openai/gpt-oss-120b` by default)
- Semantic search: Sentence Transformers embeddings + ChromaDB
- Charts: Plotly

### Data flow

```text
Public CSV/JSON upload OR committed public seed
        ↓
Ingestion + schema validation (src/ingestion.py)
        ↓
Cleaning, relevance checks, exact/near dedupe (src/cleaning.py)
        ↓
SQLite records store + raw_json preservation (src/storage.py)
        ↓
AI classification: theme, need, pain, sentiment, evidence quote,
repeat/non-return signal, confidence (src/classification.py)
        ↓
Semantic index for natural-language retrieval (src/vector_store.py)
        ↓
Deterministic evidence grouping + optional AI synthesis (src/insights.py)
        ↓
Opportunity matrix + pages + exportable evidence log (app, src/evidence_log.py)
```

### Key design choices

- **Original text is never overwritten.** The cleaned text is a separate field.
- **Every record keeps its public source URL.** A claim without a URL is a bug.
- **AI labels are hypotheses.** They are displayed with a status and confidence, not as facts.
- **Abstention is allowed.** “Other / unclear” and insufficient context are valid outputs.
- **City and category are not invented.** Missing metadata stays missing.
- **The demo can self-seed.** Streamlit Community Cloud storage is ephemeral, so a committed public sample (`data/seed/records_classified.json`) is loaded on first run when the database is empty.
- **The app works without an LLM key.** Non-AI pages, search, filters and evidence traceability remain available; AI-dependent buttons explain why they are unavailable.

### Pages

- Executive Overview
- Customer Feedback Explorer
- Theme Analysis
- AI Insight Explorer
- Semantic Research Assistant
- Opportunity Prioritisation
- AI Evidence Log
- Business KPI Decomposition
- Primary Research Integration
- Problem Definition Workspace
- Delivery Workspace

## 2. Home Care Plan Assistant (MVP)

### Purpose

Help a customer decide what to do next after a home service, including deciding that no service is needed right now.

### Runtime

- UI: Streamlit (`app/mvp_app.py`)
- AI: Groq chat completion with a strongly constrained JSON schema
- Fallback: deterministic rule-based planner when the API key is missing or the call fails
- Storage: session-only feedback; no customer account, booking or payment integration

### Flow

```text
Customer context (last service, rough date, household, current concern, preference)
        ↓
Input validation + privacy reminder
        ↓
LLM plan with structured fields (title, why, action, priority, needs_validation)
        ↓
Deterministic safety checks / fallback if needed
        ↓
Structured plan OR clarifying questions OR “nothing needed now”
        ↓
Session-level feedback capture
```

### Guardrails

- No booking, payment, professional contact or account connection.
- No discounts, coupons, memberships or pricing advice.
- No technical repair instructions for risky electrical/water/gas issues; escalate to qualified help.
- The assistant can abstain and ask clarifying questions.
- The UI explicitly says the prototype does not store details permanently.

## 3. Deployment

Both apps are deployed separately on Streamlit Community Cloud:

- Discovery: https://home-service-intelligence-uudbkzwapptfkrahfbtvvps.streamlit.app/
- MVP: https://home-service-intelligence-ehmdyfrmbwncutuyougjeb.streamlit.app/

The repository is public. `GROQ_API_KEY` is supplied through Streamlit secrets/environment variables and is never committed. `.env` is gitignored.

## 4. Failure modes and fallbacks

| Failure | Behaviour |
|---|---|
| Groq key missing | Discovery app keeps non-AI features; MVP uses rule-based plan |
| Groq rate limit / API error | Classification can be retried; batch script checkpoints after each batch; MVP falls back to rules |
| Empty Streamlit storage after redeploy | Discovery app auto-seeds from the committed public sample |
| Missing city/category | Displayed as unknown; never inferred |
| Insufficient record context | Labeled unclear / insufficient context; excluded from strong claims |
| Unsafe MVP input | Safety-first plan and escalation language |

## 5. Privacy boundary

The system uses public reviews and voluntary survey responses. It does not access Urban Company accounts, bookings, payments, customer contact details or private support conversations. The MVP does not ask for sensitive personal information and tells users not to enter it.
