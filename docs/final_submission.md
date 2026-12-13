# Final Submission Pack

## Links to submit

- **AI Discovery Engine:** https://home-service-intelligence-uudbkzwapptfkrahfbtvvps.streamlit.app/
- **AI-native MVP (Home Care Plan Assistant):** https://home-service-intelligence-ehmdyfrmbwncutuyougjeb.streamlit.app/
- **AI Evidence Log (public PDF):** https://github.com/punitpandey7/home-service-intelligence/blob/main/docs/AI_Evidence_Log.pdf
- **10-slide deck (public PDF):** https://github.com/punitpandey7/home-service-intelligence/blob/main/docs/NL_UrbanCompany.pdf
- **Repository:** https://github.com/punitpandey7/home-service-intelligence

If the submission form requires a Google Drive/Docs link for the evidence log, upload `docs/AI_Evidence_Log.pdf` and set sharing to **Anyone with the link — Viewer**. The GitHub link above is already publicly viewable.

## What each link shows

| Link | What the reviewer should see |
|---|---|
| Discovery engine | Executive overview, public evidence counts, classification, semantic search, insights, opportunity matrix, AI Evidence Log, research integration, problem workspace, delivery workspace |
| MVP | A structured home-care next-step plan; “no service needed now” path; clarifying questions; no booking/payments |
| AI Evidence Log | Sources, date range, 24 golden labels, AI-vs-human review, insight evidence, 3 corrections, limitations |
| Deck | 10 slides: metric tree, engine workflow, findings, survey, segment/problem, MVP, validation status, metrics, risks/next steps |

## Honest status

- Public records: 189 collected, 170 usable, 170 classified.
- Survey: 9 responses. Directional only.
- Golden labels: 24; 3 corrections. Internally prepared, not independently audited.
- MVP: internal QA passed, and the revised submission documents report **three small usability checks with UC customers**. Users tried real home-service concerns; booking conversion was not measured.
- No private Urban Company data, bookings, transactions or customer contact used.

## Verification completed

- `python -m pytest -q` -> **5 passed**.
- `python scripts\smoke_test_apps.py` -> **0 failures** (11 discovery pages + 4 deterministic MVP cases).
- Deck PDF: 10 pages, text-based, meaningful text >= 14 pt.
- Evidence log PDF: text-based, public source links included.

## Before pressing submit

1. Open both app links in a private/incognito window and confirm they load.
2. Confirm the discovery app shows records (the committed seed should auto-load).
3. Confirm the MVP produces a plan and the “nothing now” path still works.
4. Open the evidence-log link in a private window and confirm the PDF is viewable.
5. Open the deck link in a private window and confirm it has exactly 10 slides.
6. Submit the two app links, the evidence-log link and the deck.
