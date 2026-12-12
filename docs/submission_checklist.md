# Submission Checklist

Status date: 2026-12-12

Do not mark pending items complete without real evidence. This checklist covers deliverables and public accessibility.

## Deployed Applications
- [x] Discovery engine deployed publicly on Streamlit Community Cloud.
- [x] Customer-facing MVP deployed separately on Streamlit Community Cloud.
- [x] Public URLs added to README.
- [ ] Public URLs added to the final submission document/deck.
- [x] Discovery engine and MVP are separate apps.
- [x] MVP is not a generic chatbot; it produces a structured plan and abstains when context is insufficient.

## Core Product Artifacts
- [x] PRD-aligned discovery engine: ingestion, cleaning, storage, classification, semantic search, insights, opportunity scoring.
- [x] Evidence traceability: original text and public source URL retained per record.
- [x] AI Evidence Log with labels, AI-vs-human evaluation, correction log and exports.
- [x] Business KPI decomposition with North Star, leading indicator, product outcome and guardrails.
- [x] Primary Research Integration page for survey CSV and interview notes.
- [x] Problem Definition Workspace.
- [x] Delivery Workspace with MVP user-testing template, success metrics, risk register, presentation outline and this checklist.

## Research Evidence
- [x] Public feedback dataset collected from permitted public sources (189 collected; 170 usable after dedupe).
- [x] Known limitations and source bias documented.
- [ ] Classification completed for all usable records (current: 123/170 classified; 47 pending due to Groq daily token limit).
- [x] Survey responses collected and synthesized (9 responses in `docs/survey_responses.csv` + `docs/survey_synthesis.md`; below 10-15 target, directional only).
- [ ] Interview notes synthesised with source labels (4 respondents open to follow-up; no interviews completed yet).
- [x] Provisional target segment and problem selected from evidence (`docs/problem_hypothesis.md`; pending more validation).
- [x] 24 manual golden-dataset labels created (`data/golden/golden_labels.json`, evidence-based review).
- [x] 3 genuine AI correction examples created (`data/golden/corrections.json`).
- [x] Contradictory evidence reviewed and documented (e.g., "no need" / local-provider preference / satisfied repeaters vs non-return complaints).

## MVP Validation
- [ ] At least 3 real users tested.
- [ ] User-test observations recorded in the exported template.
- [ ] Usefulness, trust and unnecessary-recommendation feedback recorded.
- [ ] Iteration changes documented.
- [ ] No fabricated test results or testimonials.

## Metrics and Risks
- [x] Success metric definitions include AI-agent and customer-welfare guardrails.
- [x] Risk register covers hallucination, wrong tool/action, unnecessary recommendations, low adoption and privacy.
- [ ] Risk register updated for the final selected MVP and segment.
- [ ] Measurement plan and frequency finalised.

## Presentation
- [x] Draft maximum-10-slide outline created (`docs/presentation_summary.md`).
- [ ] Pending placeholders replaced with real evidence where still marked.
- [ ] Hyperlinks to discovery engine, MVP, Evidence Log and research included.
- [ ] Deck verified: at most 10 slides, message-led titles, at least 14 pt text, accessible colours, under 40 MB.
- [ ] No personal names and no NextLeap/graduation branding.

## Security and Privacy
- [x] `.env` is gitignored and not committed.
- [x] No Urban Company account access, private data, bookings, payments or customer contact.
- [x] No discounts, coupons, memberships, pricing changes or professional-earnings changes used as solutions.
- [ ] Final public links re-checked after the last deployment.
