# Presentation Summary (Maximum 10 Slides)

Status: updated draft for submission. Public data + 9 survey responses included. Replace remaining `[pending]` items with real evidence before presenting. Do not invent findings, quotes, testimonials, usage numbers, or test results.

## Slide 1 — Title
**Message-led title:** Public customer signals can guide a safer home-care next-step experience

- Scope: a public-feedback discovery engine + a separate customer-facing home-care plan assistant MVP.
- Discovery app: https://home-service-intelligence-uudbkzwapptfkrahfbtvvps.streamlit.app/
- MVP: https://home-service-intelligence-ehmdyfrmbwncutuyougjeb.streamlit.app/
- No personal names in the deck.

## Slide 2 — Business metric decomposition
**Message-led title:** The real outcome is a second qualifying booking within 90 days

- North Star: % of customers completing another qualifying service booking within 90 days of an anchor booking.
- Leading indicator: after an anchor service, the customer identifies a real next need and feels confident about the next step.
- Product outcome: useful next-step plan completed; no unnecessary recommendation.
- Guardrails: unsupported recommendation rate, unnecessary recommendation rate, trust/confusion, privacy.

## Slide 3 — AI Discovery Engine
**Message-led title:** The engine turns messy public feedback into traceable evidence

- Pipeline: ingest → clean/dedupe → AI classify → embed/search → insights → evidence log/export.
- Public dataset (current): 189 collected, 170 usable after dedupe; 123/170 classified so far (47 pending Groq daily token-limit reset).
- Every record keeps original text and source URL; AI output is hypothesis, not truth.

## Slide 4 — Discovery findings (public evidence)
**Message-led title:** Public complaints cluster around service quality, pricing, reliability, and support gaps

- Top themes (current classified set, n=123): Service quality 60, Pricing transparency 16, Professional reliability 12, Customer support and resolution 12, Scheduling/availability 6.
- Signals seen in public text: cancellations/no-shows, extra/unclear charges, hard-to-reach support/chatbot loops, refund/slot issues, some explicit “won’t return/uninstall” statements (small count).
- Limitation: app-store/public reviews are biased toward vocal users; no private retention data; city/category mostly missing.

## Slide 5 — User research (survey)
**Message-led title:** Convenience brings users in, but the next step after service is often unclear

- Survey: 9 responses (8 used UC in last 6 months), 2026-11-24 to 2026-12-09. Small/directional sample.
- 90-day repeat: Yes 3, No 4, Not sure 2. After service: booked UC again 3, used local provider 2, no need 2, managed myself 1, postponed 1.
- Reasons: convenience/good service for repeats; “no need”, “local person quicker for small repairs”, and price/quality concerns for non-repeat.
- Asked for: proactive service calendar, easy rebooking of same trusted professional + quick slots, post-service handling.
- Limitation: only 9 responses; no interviews completed yet.

## Slide 6 — Target segment and problem (provisional selection)
**Message-led title:** After a service, customers need a clear next step — not a push to book

- Segment: urban households who completed a UC home service in the last 3–6 months and hit a “what next?” moment.
- Problem: when there’s no need, they shouldn’t be pushed; when there’s a small issue/uncertainty, support friction and unclear next steps create frustration and lower confidence.
- Evidence: public support/reliability/pricing complaints + survey asks for post-service handling/proactive planning + “no need/local quicker” as real non-repeat reasons.
- Status: provisional selection; validate with more survey responses/interviews and MVP tests.

## Slide 7 — Solution and MVP
**Message-led title:** A calm plan assistant helps customers decide without pushing a booking

- MVP: Home Care Plan Assistant (separate app).
- Input: last service, issue/context, preference.
- Output: simple next-step plan, why it matters, safety note, “no service needed now” when appropriate, clarifying question/abstention when unsure.
- No booking, no payments, no contacting professionals, no private UC data, no promotions/pricing tricks.

## Slide 8 — MVP testing
**Message-led title:** Real user tests should prove usefulness, clarity, and restraint

- `[pending]` 3 real user tests (use Delivery Workspace template).
- Measure: task completion, usefulness, trust, confusion, unnecessary recommendation, would-use-again.
- Record actual observations and iterations; no fabricated results.

## Slide 9 — Success metrics
**Message-led title:** Success means the right next step, not more bookings

- Product: % users who get a clear next-step plan; % correct abstentions; unnecessary recommendation rate.
- AI/agent: evidence-grounding/support rate, unsupported-claim rate, correction rate from golden set.
- Business (needs private data): 90-day repeat qualifying booking rate.
- Welfare guardrails: confusion rate, unsafe/unnecessary advice rate, trust score.

## Slide 10 — Risks, mitigations, and next steps
**Message-led title:** The biggest risks are weak evidence, wrong advice, and false confidence

- Risks: biased public data, missing city/category, AI hallucination/overclaim, Groq rate limits, low adoption.
- Mitigations: source links + original text, confidence labels, abstention, human review (24 labels), 3 correction examples, small-batch retries.
- Next steps: finish 47 classifications, collect 6+ more survey responses / interviews, run 3 real user tests, re-check live URLs, finalize deck.
