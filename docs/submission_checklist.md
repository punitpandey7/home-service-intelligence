# Submission Checklist

Status date: 2026-12-13

This checklist records the completed submission artifacts and the limitations that remain explicit in the final documents.

## Deployed applications

- [x] Discovery engine deployed publicly on Streamlit Community Cloud.
- [x] Customer-facing MVP deployed separately on Streamlit Community Cloud.
- [x] Public URLs added to README, deck and in-app workspace.
- [x] Discovery engine and MVP are separate apps.
- [x] MVP is not a generic chatbot: it returns a structured plan, asks clarifying questions or abstains.
- [x] Discovery app auto-seeds a committed public sample when Streamlit storage is empty.
- [x] Re-checked both live URLs after the final redeploy (13 Dec 2026): discovery loaded **170 records / 170 AI-classified**; MVP loaded its form and plan flow.

## Core product artifacts

- [x] PRD-aligned discovery engine: ingestion, cleaning, storage, classification, semantic search, insights and opportunity scoring.
- [x] Evidence traceability: original text and public source URL retained per record.
- [x] AI Evidence Log with sources, golden labels, AI-vs-human review, insight evidence, correction log, limitations and export.
- [x] Business KPI decomposition with North Star, leading indicator, product outcome and guardrails.
- [x] Primary Research Integration page for survey CSV and interview notes.
- [x] Problem Definition Workspace with the current provisional selection shown read-only.
- [x] Delivery Workspace with MVP test template, success metrics, risk register, presentation summary and this checklist.
- [x] Architecture notes and fallback behaviour documented.

## Research evidence

- [x] Public feedback dataset collected from permitted public sources: 189 collected; 170 usable after cleaning/dedupe.
- [x] Known limitations and source bias documented.
- [x] Classification completed for all 170 usable records (see `data/processed/records_classified.json`).
- [x] Committed public seed created for the demo (`data/seed/records_classified.json` and `.csv`).
- [x] Survey responses collected and synthesised: 9 responses; directional only, below the 10-15 target.
- [x] Survey scope stated accurately: 9 responses, directional findings, no separate customer interviews.
- [x] Golden labels: 24 labels prepared from real records with review notes.
- [x] Correction log: 3 genuine AI corrections with reason.
- [x] AI-vs-human agreement calculated and displayed, with a clear warning that it is not an accuracy study.
- [x] Problem/segment documented as provisional, with assumptions requiring validation.
- [x] Survey synthesis and limitations documented.
- [x] Internal QA walkthroughs documented separately from user research.
- [x] Three small MVP usability checks with UC customers are documented in the revised deck and AI Evidence Log.
- [x] User feedback and next improvement are recorded: more issue-specific guidance, clearer wait/no-action guidance, and customer control over booking.
- [x] Testing limitation is explicit: three usability checks do not measure booking conversion.

## Submission files

- [x] Revised 10-slide deck at `docs/NL_UrbanCompany.pdf` (message-led titles, links, real evidence, limitations visible).
- [x] AI Evidence Log at `docs/AI_Evidence_Log.pdf` (formatted, citation-linked, one document).
- [x] Deck and evidence log are committed to the public repository.
- [x] Automated tests pass (`5 passed`); Streamlit smoke test passes 11 discovery pages + 4 deterministic MVP cases with `0 failures`.
- [x] Deck PDF is text-based, exactly 10 slides, all extracted text is at least 14 pt, and the file is below 40 MB.
- [x] Submission filename follows the brief convention: `NL_UrbanCompany.pdf`.
- [ ] Upload the deck/evidence log to the submission form (if the form requires a separate upload).
- [ ] Share the evidence log with “anyone with the link” access (GitHub public URL is available; Google Drive/Docs is an alternative if required by the form).
- [ ] Submit both live app URLs and the evidence-log link before the deadline.

## Safety and compliance

- [x] Public/permitted data only; no logged-in scraping or private UC access.
- [x] No bookings, transactions, payments, professional contact or customer contact in the MVP.
- [x] No discounts, coupons, memberships, pricing changes or professional-earnings changes as solutions.
- [x] No fabricated quotes, URLs, statistics, survey responses, testimonials or user tests.
- [x] AI outputs are labelled as observed evidence, hypothesis or requiring validation.
- [x] The system can abstain when evidence is insufficient.
- [x] `.env` and API keys are not committed.
- [x] No personal names, NextLeap/graduation branding or personal-brand content in the submission deck.

## Limitations stated in the submission

1. **Public-feedback bias.** Counts describe a public sample, not the customer base or market prevalence.
2. **Small primary-research sample.** The survey has 9 responses and no separate customer interviews; findings are directional.
3. **Early MVP usability evidence.** Three small usability checks are documented; they do not establish booking conversion or repeat-booking impact.
4. **No private retention data.** The 90-day repeat rate is defined and decomposed, but not measured.
5. **Golden labels are not independently audited.** They are a lightweight internal review signal, not a full accuracy study.

## Final link check

- Discovery engine: https://home-service-intelligence-uudbkzwapptfkrahfbtvvps.streamlit.app/
- MVP: https://home-service-intelligence-ehmdyfrmbwncutuyougjeb.streamlit.app/
- AI Evidence Log: https://github.com/punitpandey7/home-service-intelligence/blob/main/docs/AI_Evidence_Log.pdf
- Deck: https://github.com/punitpandey7/home-service-intelligence/blob/main/docs/NL_UrbanCompany.pdf
