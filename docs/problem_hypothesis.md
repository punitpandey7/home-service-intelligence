# Problem / Segment (Evidence-led, provisional final selection)

Status: **Provisional final selection, supported by current evidence and subject to future validation.**  
Selected from public evidence + 9 survey responses. Not statistically proven.

## Evidence used

- Public dataset: **189 collected**, **170 usable** after cleaning/dedupe.
- Classification: **170/170 usable records classified** with Groq (`openai/gpt-oss-120b`).
- Source mix: Google Play 101, Apple App Store 50, Trustpilot 10, Reddit 7, MouthShut 1, ConsumerComplaints 1.
- Sentiment in the classified sample: negative 84, positive 70, mixed 9, neutral 6, unknown 1.
- Primary themes: Service quality 59, Professional reliability 26, Pricing transparency 21, Customer support and resolution 20, Other / unclear 11, Scheduling and availability 11, Booking convenience 6, Discovery of additional services 5, Trust and safety 5, Reasons for not returning 4, Post-service experience 1, Family and neighbour recommendations 1.
- Repeat/non-return signal: none 123, inferred non-return 29, explicit non-return 10, inferred repeat 5, explicit repeat 3. This is **not** an actual 90-day repeat rate; public feedback cannot measure that.
- Metadata gaps: city is missing for all 170 public records; service category is missing for 153. Neither was inferred.
- Golden labels: **24** prepared from real records; **3** genuine correction examples.
- Primary survey: **9 responses** (2026-11-24 to 2026-12-09), 8 had used UC in the last 6 months. Small and directional.

## What the evidence suggests

### Public feedback (observed)

- Friction clusters around service quality, professional reliability, pricing transparency and support/resolution.
- Some users explicitly describe cancellations, no-shows, extra charges, refund/slot problems, hard-to-reach support or a decision not to return.
- Many reviews are too vague to infer cause; city/category metadata is mostly absent.
- Positive reviews exist too (70 of 170 in the sample), so this is not a uniformly negative dataset.

### Survey (observed, n=9)

- Convenience is the main reason people choose UC (6/9), but repeat is mixed: booked again within 90 days Yes 3, No 4, Not sure 2.
- Non-repeat is not only dissatisfaction: common reasons include “no need since then”, “already have househelp”, and “local person quicker for small repairs”.
- Users who needed another service sometimes used a local provider (2/9) or managed themselves (1/9).
- Asked what would make it easier: “Proactive service calendar”, “Easy rebooking of the same trusted professional and quick slots for small jobs”, “Post service handling”, and quality/price worth it vs local.

## Selected target segment (provisional)

**Urban Indian households who have completed an Urban Company home service in the last 3–6 months and are at a “what next?” moment** — either a small follow-up issue after service, uncertainty about whether another service is needed, or a routine maintenance need where local options feel quicker.

## Selected problem statement (provisional)

After a home service, customers often do not have a clear, trustworthy next step. If the service went well but there is no new need, they naturally do not return; if something feels off (small issue, unclear charge, follow-up needed), support friction and uncertainty make it hard to decide whether to wait, self-check, escalate, or book again. The result is missed repeat intent and avoidable frustration — not because users always need another booking, but because the next step is unclear.

## Why this is the right narrow problem for the MVP

- Fits survey evidence: mixed repeat, “no need” is real, and users asked for post-service handling / proactive planning / easy next steps.
- Fits public evidence: support/resolution and trust breakdowns appear repeatedly; some explicit non-return signals after poor handling.
- Safe scope: a decision-support MVP can help without pushing unnecessary bookings.
- It is deliberately smaller than “increase bookings”: the product must be allowed to say “nothing now”.

## MVP direction (chosen)

**Home Care Plan Assistant** — a separate customer-facing web MVP that:

- collects minimal context (last service, issue, preference),
- gives a calm structured next-step plan,
- clearly says “no service needed now” when appropriate,
- asks clarifying questions / abstains when context is insufficient,
- never books, pays, contacts professionals, or uses private UC data.

## Assumptions to validate next

- Which category should be the first wedge (cleaning vs AC/appliance repair)?
- Does a post-service next-step plan improve confidence more than a simple reminder?
- Do users trust the assistant when it says “no service needed now”?
- Does better post-service clarity reduce unnecessary booking attempts/support contacts?
- Is the real barrier clarity, trust, price, or availability? The evidence does not isolate one cause.

## Validation status and next-stage plan

- Three small MVP usability checks are documented in the revised submission deck and AI Evidence Log. Users tried real home-service concerns and gave early feedback; booking conversion was not measured.
- The survey remains 9 responses with no separate customer interviews, so findings are directional.
- Next-stage work: expand the task-based usability sample, collect more survey/interview evidence, and refine guidance based on observed issues.
- Keep the segment/problem selection provisional if new evidence disagrees; do not infer repeat-booking impact without appropriate booking data.
