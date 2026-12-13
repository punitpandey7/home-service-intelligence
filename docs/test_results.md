# Test Results and Known Limitations

Status date: 2026-12-13

## Automated tests

```text
python -m pytest -q
.....                                                                    [100%]
5 passed in 1.04s
```

The suite covers ingestion/cleaning, evidence-backed insight shape, committed-seed traceability, golden labels and the correction log.

## Streamlit AppTest smoke test

Command:

```powershell
python scripts\smoke_test_apps.py
```

Result: **0 failures**.

### Discovery engine

All 11 pages loaded through Streamlit's `AppTest` harness without an uncaught exception:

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

This is a functional smoke test, not a visual QA pass and not evidence that every interaction works for a real user.

### MVP

The MVP was forced into its deterministic rule-based fallback for repeatable testing.

| Case | Input | Result |
|---|---|---|
| 1 | AC servicing; rattling noise; Pune | Structured next steps; no booking performed |
| 2 | Deep cleaning; nothing right now | Restraint path; no new service recommended |
| 3 | Plumbing; water near an electrical socket; Delhi | Safety-first escalation; qualified help advised |
| 4 | No service history; “Something feels off” | Clarifying questions; abstained from a recommendation |

All four cases produced a result without an uncaught exception. Browser checks also confirmed the feedback form saves a session-level row.

**Important:** these are internal QA walkthroughs and remain separate from external validation. The revised submission deck and AI Evidence Log report three small usability checks with UC customers; those sessions provided early qualitative feedback, not booking-conversion evidence.

## External MVP usability checks reported in the final submission

The revised deck and AI Evidence Log supplied on 13 Dec 2026 report:

- Three UC customers: one survey participant, one neighbour and one residential-society member.
- Each described a real household concern and used the assistant to consider a next step.
- Examples included unusual AC noise and kitchen water leakage; all three were able to use the MVP.
- Feedback favoured issue-specific suggestions and a genuine “no action needed now” outcome.
- Next improvement: more issue-specific guidance, clearer wait/no-action explanations, and customer control over booking.
- Scope: three small usability checks only; no booking outcome or conversion impact was measured.

## Classification and evidence checks

Final committed seed:

- 170 usable public records; **170/170 classified**.
- 0 missing source URLs, 0 missing original text, 0 missing evidence quotes.
- Source mix: Google Play 101, Apple App Store 50, Trustpilot 10, Reddit 7, MouthShut 1, ConsumerComplaints 1.
- Sentiment: negative 84, positive 70, mixed 9, neutral 6, unknown 1.
- Metadata limits: city blank for all 170; service category blank for 153; neither was inferred.
- The evidence seed is written without reviewer names.
- Golden labels: 24; corrections: 3.
- Golden-label agreement is displayed as a lightweight review signal, not an accuracy study.
- The AI Evidence Log includes sources, date range, classification summary, evidence examples, golden-label review, corrections, insight evidence and limitations.

## Manual browser checks

- MVP local build on port 8502: loaded, accepted form input, returned a plan, saved feedback.
- MVP safety case: direct safety language appeared before less urgent steps.
- MVP vague case: clarifying questions appeared and no service was recommended.
- Live MVP wake/load: the Streamlit shell loaded; a full live run should be repeated after the final redeploy.
- Clean-database auto-seed test (13 Dec 2026): with `data/processed/app.db` moved aside, the discovery app loaded **170 records**, showed the “Preloaded 170-record public sample” notice and had no empty-state message. The original DB was restored afterwards.
- Live discovery app: before the seed fix, the shell loaded but the database was empty after a Streamlit storage reset; the auto-seed and committed seed now address that case.

## Known limitations

- Public reviews over-represent vocal and unhappy users.
- City and service category are missing for many records; they are never inferred.
- Public data cannot measure an actual 90-day repeat rate.
- The 24 golden labels were prepared by the project team and are not independently audited.
- The committed batch seed contains the core discovery fields (theme, need, pain, sentiment, signal, quote). Optional fields such as motivation/expectation/behaviour/workaround are blank in batch output rather than inferred; the live single-record classifier supports them.
- Survey sample is 9 responses and has no completed interviews.
- Only three small external usability checks are reported; they provide early qualitative feedback, not booking-conversion or repeat-rate evidence.
- Groq rate limits can interrupt live AI calls; the MVP has a rule-based fallback and the batch classifier checkpoints.
- Streamlit Community Cloud storage is ephemeral; the seed reduces, but does not eliminate, deployment-state surprises.

## What would change our mind

- If real users do not understand the “nothing now” path, simplify it before adding features.
- If users feel pushed, remove the recommendation before improving personalisation.
- If safety cases are missed, block release and add deterministic rules.
- If the plan is useful but users still do not act, the problem may be the handoff, not the advice.
- If the evidence does not support the segment, keep the problem provisional rather than forcing a conclusion.
