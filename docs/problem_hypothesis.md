# Provisional Problem / Segment (Evidence-led draft)

Status: **Provisional — pending survey/interview validation.**  
Do not treat this as a final decision. It is based on public evidence only.

## Evidence used (current)
- Public dataset: 189 collected records; **170 usable** after dedupe/validation.
- Classified so far: **123/170** (47 pending due to Groq daily token limit at time of run).
- Source mix (usable): Google Play 101, Apple App Store 50, Trustpilot 10, Reddit 7, MouthShut 1, ConsumerComplaints 1.
- Classified sentiment (current): negative 57, positive 53, mixed 4, neutral 3, unknown 3.
- Top classified themes (current): Service quality 60, Pricing transparency 16, Professional reliability 12, Customer support and resolution 12, Scheduling and availability 6, Other/unclear 5, Booking convenience 4.
- Repeat/non-return signal (current, evidence-limited): explicit non-return 5, inferred non-return 8, explicit repeat 1, inferred repeat 2, none 103, unclear 1. Public feedback cannot measure actual 90-day repeat rate.

## What the public evidence suggests (observed)
- Customers publicly report friction after something goes wrong: hard-to-reach support, chatbot-only help, delayed refunds, cancellations/no-shows, unclear charges, and no clear resolution path.
- Some reviews explicitly say they will not return / uninstalled / advise others not to book (small but concrete evidence).
- Many reviews are generic (“good service” / “bad experience”) and lack context; city/category metadata is mostly missing.

## Provisional target segment (narrow)
Urban households in India who booked a home service (cleaning/repair/maintenance category to be confirmed) and experienced an unresolved issue or uncertainty after the visit (quality issue, missed appointment, unclear charge, or no follow-up).

## Provisional problem statement
After a home service, customers who face an issue or uncertainty do not have a clear, trustworthy way to decide the next step (wait, self-check, ask for help, or escalate). This can increase frustration and reduce confidence in booking again.  
*This is a hypothesis from public feedback; it does not prove churn causation.*

## Why this fits the MVP
The current MVP (Home Care Plan Assistant) can help at this decision moment by:
- collecting minimal context,
- giving a calm, structured next-step plan,
- stating when no new service is needed,
- asking clarifying questions / abstaining when context is insufficient,
- avoiding booking, transactions, promotions, or made-up facts.

## Assumptions to validate (required)
- Do customers actually face a “what next?” decision after service, or is the main issue only support responsiveness?
- Which category has the strongest repeat-decision moment (cleaning vs AC/appliance vs other)?
- Would a plan/triage assistant increase confidence or reduce unnecessary rebooking?
- What would make users trust the recommendation (evidence, clarity, safety guidance, human follow-up)?

## Validation plan
- Upload real survey responses (10-15+) and code them against these themes.
- Run 3 real MVP user tests using the Delivery Workspace template.
- Update or replace this hypothesis based on primary evidence.
