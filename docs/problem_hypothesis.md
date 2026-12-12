# Problem / Segment (Evidence-led, provisional final selection)

Status: **Provisional final selection (pending more validation).**  
Selected based on available public evidence + 9 survey responses. Do not treat as statistically proven.

## Evidence used
- Public dataset: 189 collected records; **170 usable** after dedupe/validation.
- Classified so far: **123/170** (47 pending Groq daily token-limit reset).
- Source mix (usable): Google Play 101, Apple App Store 50, Trustpilot 10, Reddit 7, MouthShut 1, ConsumerComplaints 1.
- Classified sentiment (current): negative 57, positive 53, mixed 4, neutral 3, unknown 3.
- Top themes (current): Service quality 60, Pricing transparency 16, Professional reliability 12, Customer support and resolution 12, Scheduling/availability 6.
- Repeat/non-return signal (public, limited): explicit non-return 5, inferred non-return 8, explicit repeat 1, inferred repeat 2, none 103, unclear 1. (Public feedback cannot measure actual 90-day repeat rate.)
- Primary survey: **9 responses** (2026-11-24 to 2026-12-09), 8 had used UC in last 6 months. Small/directional sample.

## What the evidence suggests

### Public feedback (observed)
- Friction clusters around support/resolution, reliability (late/no-show/cancel), pricing transparency/extra charges, and booking/availability issues.
- Some users explicitly say they won’t return / uninstall after bad resolution or cancellation experiences.
- Many reviews are too vague to infer cause; city/category metadata is mostly missing.

### Survey (observed, n=9)
- Convenience is the main reason people choose UC (6/9), but repeat is mixed: booked again within 90 days Yes 3, No 4, Not sure 2.
- Non-repeat is not only dissatisfaction: common reasons include “no need since then”, “already have househelp”, and “local person quicker for small repairs”.
- Users who needed another service sometimes used a local provider (2/9) or managed themselves (1/9).
- Asked what would make it easier: “Proactive service calendar”, “Easy rebooking of the same trusted professional and quick slots for small jobs”, “Post service handling”, and quality/price worth it vs local.

## Selected target segment (provisional)
**Urban Indian households who have completed an Urban Company home service in the last 3–6 months and are at a “what next?” moment** — either a small follow-up issue after service, uncertainty about whether another service is needed, or a routine maintenance need where local options feel quicker.

## Selected problem statement (provisional)
After a home service, customers often don’t have a clear, trustworthy next step. If the service went well but there’s no new need, they naturally don’t return; if something feels off (small issue, unclear charge, follow-up needed), support friction and uncertainty make it hard to decide whether to wait, self-check, escalate, or book again. The result is missed repeat intent and avoidable frustration — not because users always need another booking, but because the next step is unclear.

## Why this is the right narrow problem for the MVP
- Fits survey evidence: mixed repeat, “no need” is real, and users asked for post-service handling / proactive planning / easy next steps.
- Fits public evidence: support/resolution and trust breakdowns appear repeatedly; some explicit non-return signals after poor handling.
- Safe scope: a decision-support MVP can help without pushing unnecessary bookings.

## MVP direction (chosen)
**Home Care Plan Assistant** — a separate customer-facing web MVP that:
- collects minimal context (last service, issue, preference),
- gives a calm structured next-step plan,
- clearly says “no service needed now” when appropriate,
- asks clarifying questions / abstains when context is insufficient,
- never books, pays, contacts professionals, or uses private UC data.

## Assumptions to validate next
- Which category should be the first wedge (cleaning vs AC/appliance repair)?
- Does “post-service next-step plan” improve confidence more than a simple reminder?
- Do users trust the assistant when it says “no service needed now”?
- Does better post-service clarity reduce unnecessary booking attempts/support contacts?

## Validation plan (still required)
- Run 3 real MVP user tests with the template in Delivery Workspace.
- Collect 6+ more survey responses (to reach 15+) and/or 2–3 short interviews.
- Confirm/refine this problem with the new evidence.
