# Presentation Summary (Maximum 10 Slides)

Status: draft with real public-data numbers filled in where available. Replace every `[pending]` item with real evidence before presenting. Do not invent findings, quotes, testimonials, usage numbers, or test results.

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

## Slide 5 — User research
**Message-led title:** Primary research needs to confirm the real “what next?” moment

- `[pending]` Real Google Form survey results (10–15+ responses).
- `[pending]` Interview notes/synthesis.
- Report sample size, method, exact questions, and contradictory evidence.
- Do not include synthetic responses as real research.

## Slide 6 — Target segment and problem (provisional)
**Message-led title:** After a service issue, customers need a clear and trustworthy next step

- Provisional segment: urban households who had a home service and faced an unresolved issue or uncertainty afterward.
- Provisional problem: people don’t know whether to wait, self-check, escalate, or book again — and support friction makes this worse.
- Evidence basis: support/resolution, reliability, pricing, and cancellation complaints in public data; explicit/inferred non-return signals are present but small.
- `[pending]` Final segment/problem selection after survey + interviews.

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
- AI/agent: tool-selection accuracy (when tools used), evidence-grounding/support rate, unsupported-claim rate.
- Business (needs private data): 90-day repeat qualifying booking rate.
- Welfare guardrails: confusion rate, unsafe/unnecessary advice rate, trust score.

## Slide 10 — Risks, mitigations, and next steps
**Message-led title:** The biggest risks are weak evidence, wrong advice, and false confidence

- Risks: biased public data, missing city/category, AI hallucination/overclaim, Groq rate limits, low adoption.
- Mitigations: source links + original text, confidence labels, abstention, human review (20+ labels), correction log, small-batch retries.
- Next steps: finish 47 classifications, upload real survey, confirm labels/corrections, run 3 user tests, finalize segment/problem and deck.
