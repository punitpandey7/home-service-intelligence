# Presentation Summary (Maximum 10 Slides)

Status: **final revised 10-slide deck** at `docs/NL_UrbanCompany.pdf`. Public data, 9 survey responses and three small MVP usability checks are included. The documents distinguish observed evidence from limitations and do not claim booking-conversion impact.

## Slide 1 — Title

**Message-led title:** The service ends. The next decision begins.

- Scope: a public-feedback discovery engine + a separate customer-facing Home Care Plan Assistant MVP.
- Discovery app: https://home-service-intelligence-uudbkzwapptfkrahfbtvvps.streamlit.app/
- MVP: https://home-service-intelligence-ehmdyfrmbwncutuyougjeb.streamlit.app/
- Evidence log: https://github.com/punitpandey7/home-service-intelligence/blob/main/docs/AI_Evidence_Log.pdf
- No personal names or personal-brand content in the deck.

## Slide 2 — Business metric decomposition

**Message-led title:** A second qualifying booking in 90 days — but only when it is the right next step.

- North Star: % of customers completing another qualifying service booking within 90 days of an anchor booking.
- Leading indicator: after an anchor service, the customer identifies a real next need and feels confident about what to do next — including “nothing now”.
- Product outcome: a useful next-step plan that does not create an unnecessary service push.
- Guardrails: unsupported-claim rate, unnecessary-recommendation rate, confusion/trust, privacy.

## Slide 3 — AI Discovery Engine

**Message-led title:** From 189 public posts to traceable evidence in five moves.

- Pipeline: collect → clean/dedupe → classify → search/synthesise → audit.
- Public dataset: **189 collected, 170 usable after dedupe, 170/170 classified**.
- Source mix: Google Play 101, Apple App Store 50, Trustpilot 10, Reddit 7, MouthShut 1, ConsumerComplaints 1.
- Every record keeps original text and source URL; AI output is a hypothesis, not truth.
- The discovery test link is on the slide and on the cover.

## Slide 4 — Discovery findings (public evidence)

**Message-led title:** Complaints cluster around service quality, price clarity, reliability and support.

- Themes in the 170 classified records: Service quality 59, Professional reliability 26, Pricing transparency 21, Customer support and resolution 20, Other/unclear 11, Scheduling/availability 11, Booking convenience 6, Discovery of additional services 5, Trust and safety 5, Reasons for not returning 4, Post-service experience 1, Family/neighbour recommendations 1.
- Sentiment: negative 84, positive 70, mixed 9, neutral 6, unknown 1.
- Signals seen in public text: cancellations/no-shows, extra/unclear charges, hard-to-reach support/chatbot loops, refund/slot issues, some explicit “won’t return/uninstall” statements (10 explicit non-return; 29 inferred).
- Limitation: app-store/public reviews are biased toward vocal users; no private retention data; city is missing for all records and category for 153/170.

## Slide 5 — User research (survey)

**Message-led title:** Nine survey responses point to convenience — and a real gap after the service.

- Survey: 9 responses (8 used UC in the last 6 months), 2026-11-24 to 2026-12-09. Small/directional sample.
- 90-day repeat: Yes 3, No 4, Not sure 2. After service: booked UC again 3, used local provider 2, no need 2, managed myself 1, postponed 1.
- Reasons: convenience/good service for repeats; “no need”, “local person quicker for small repairs”, and price/quality concerns for non-repeat.
- Genuine anonymised quotes: “The salon booking went really well, so I booked it again. For small repairs the local person is quicker.” and “Only tried it the first time out of necessity. Might use again in the future but we already have househelp.”
- Asked for: proactive service calendar, easy rebooking of the same trusted professional + quick slots, post-service handling.
- Limitation: only 9 responses; no interviews completed yet.

## Slide 6 — Target segment and problem (provisional selection)

**Message-led title:** The moment to design for: “I just had a service — what now?”

- Segment: urban households who completed a UC home service in the last 3–6 months and hit a “what next?” moment.
- Problem: when there is no need, they should not be pushed; when there is a small issue/uncertainty, support friction and unclear next steps create frustration and lower confidence.
- Journey: book → service delivered → immediate check → “what next?” → act/wait/escalate → repeat or not.
- Evidence: public support/reliability/pricing complaints + survey asks for post-service handling/proactive planning + “no need/local quicker” as real non-repeat reasons.
- Status: provisional selection; validate with more survey responses/interviews and MVP tests.

## Slide 7 — Solution and MVP

**Message-led title:** A calm plan assistant that can say: “nothing needed right now”.

- MVP: Home Care Plan Assistant (separate app).
- Input: last service, issue/context, preference.
- Output: 2–4 next steps with reason/priority; safety note; “no new service needed now” when appropriate; clarifying questions/abstention when unsure.
- No booking, no payments, no contacting professionals, no private UC data, no promotions/pricing tricks.

## Slide 8 — MVP user testing

**Message-led title:** Three UC customers tested the assistant with real home-service concerns.

- Participants: one survey participant, one neighbour and one residential-society member.
- Task: describe a real household concern and use the assistant to decide what to do next.
- Result: all three were able to use the MVP; examples included unusual AC noise and kitchen water leakage.
- Feedback: suggestions were useful when they matched the issue; users valued the ability to say that no service was needed.
- Next improvement: make guidance more issue-specific, explain when waiting/no action is reasonable, and leave booking decisions with the customer.
- Limit: three small usability checks; no booking conversion was measured.

## Slide 9 — Success metrics

**Message-led title:** Measure the quality of the next step, not just the number of bookings.

- Product: % users who get a clear next-step plan; % correct abstentions; unnecessary recommendation rate.
- AI/agent: evidence-support and unsupported-claim rates; correct path/tool selection and abstention on a curated scenario set; correction rate from the golden set.
- Business (needs private data): 90-day repeat qualifying booking rate.
- Welfare guardrails: confusion rate, unsafe/unnecessary advice rate, trust score.
- Golden-label agreement: theme 75% (18/24), sentiment 92% (22/24). A lightweight review signal, not an accuracy study.

## Slide 10 — Risks, mitigations, and next steps

**Message-led title:** The honest risks are weak evidence, wrong advice and false confidence.

- Risks: biased public sample, missing city/category, AI hallucination/overclaim, Groq rate limits, low adoption.
- Mitigations: source links + original text, confidence labels, abstention, human review (24 labels), 3 correction examples, checkpointed batch classification.
- Next steps: make guidance more issue-specific, expand the survey/interview sample, and evaluate booking outcomes only with appropriate private data and a larger study.
- Closing line: “The goal is not to push a booking. It is to help someone make a good next decision.”
