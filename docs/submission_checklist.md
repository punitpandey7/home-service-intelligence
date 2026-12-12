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
- [ ] Real Google Form survey responses uploaded (10-15+).
- [ ] Interview notes synthesised with source labels.
- [ ] Final target segment and problem selected from evidence.
- [ ] At least 20 manual golden-dataset labels (25 assistant-prepared candidates exist in `data/golden/golden_labels_candidates.*`; pending human review/confirmation).
- [ ] 2-3 genuine AI correction examples (3 assistant-prepared candidates exist in `data/golden/correction_candidates.json`; pending human review/confirmation).
- [ ] Contradictory evidence reviewed and documented.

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
- [ ] Pending placeholders replaced with real evidence.
- [ ] Hyperlinks to discovery engine, MVP, Evidence Log and research included.
- [ ] Deck verified: at most 10 slides, message-led titles, at least 14 pt text, accessible colours, under 40 MB.
- [ ] No personal names and no NextLeap/graduation branding.

## Security and Privacy
- [x] `.env` is gitignored and not committed.
- [x] No Urban Company account access, private data, bookings, payments or customer contact.
- [x] No discounts, coupons, memberships, pricing changes or professional-earnings changes used as solutions.
- [ ] Final public links re-checked after the last deployment.
