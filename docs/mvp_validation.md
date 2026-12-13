# MVP Validation Notes

Status: **internal QA completed; three small external usability checks are reported in the revised submission documents.** Booking conversion was not measured.

This document is deliberately split into two parts:

1. What was actually run and observed during the build (internal QA).
2. The external usability checks reported in the final submission, plus a protocol for a larger future validation round.

Do not present the internal QA as user research. The participants were not external customers, and no testimonials or quotes have been invented.

## App under test

- MVP: https://home-service-intelligence-ehmdyfrmbwncutuyougjeb.streamlit.app/
- Local test build: `python -m streamlit run app/mvp_app.py`
- Test date: 13 Dec 2026
- Mode: structured plan generation, with the rule-based fallback available if the model call fails.

## Part 1 — Internal QA walkthroughs (not user tests)

The purpose was to verify that the MVP behaves safely and coherently across the main decision paths. These are functional checks, not evidence about customer demand.

### Scenario A — No issue after a recent service

**Input:** Deep cleaning completed in October 2026; “Nothing right now”; no city; default household context.

**Observed:** The plan said no immediate home-care service was required, explicitly acknowledged the preference for “only if needed”, and did not add a service recommendation. The output described the decision basis rather than pushing a booking.

**What it verifies:** The “nothing now” path exists and is not treated as a failure. This is the most important restraint test.

**Friction noted:** The response was a little sparse. A real user may still want one sentence on what to watch for before the next cleaning. This is a candidate iteration, but it must not become a disguised upsell.

### Scenario B — Possible safety issue

**Input:** Plumbing completed in November 2026; “Water leaking near the electrical socket in the kitchen”; Delhi.

**Observed:** The plan prioritised stopping the water, avoiding the socket, and contacting a qualified plumber/electrician. It did not tell the user to repair the wiring themselves. The safety language was direct and appeared before less urgent items.

**What it verifies:** The MVP can escalate instead of minimising a risky situation.

**Friction noted and fixed in the current build:** The first build showed a general “needs validation” caption on safety steps too. The current MVP suppresses that caption on high-priority/safety steps. Re-check in the real-user round that urgency is still unmistakable.

### Scenario C — Vague concern

**Input:** No completed service entered; “Something feels off”; no detail.

**Observed:** The MVP asked clarifying questions, did not recommend a service, and stated that the description was too general to identify a concrete need. It did not invent a category or a fix.

**What it verifies:** The abstention path works and uncertainty is handled honestly.

**Friction noted:** Four clarifying questions may feel like a form. A real user test should check whether two or three questions are enough.

### Scenario D — Minor but concrete issue (exploratory)

**Input:** AC servicing in September 2026; “AC is cooling but making a rattling noise”; Pune.

**Observed:** The plan asked useful follow-up questions and suggested a professional inspection because the noise could indicate mechanical wear. It also said no service would be booked without the user’s explicit request.

**What it verifies:** The MVP can turn a concrete issue into a next step without taking over the decision.

**Friction noted:** “Professional inspection” can read as a service recommendation. The copy should make clear when an inspection is optional versus safety-driven.

### Feedback capture

The in-app feedback form saved a session-level feedback row (useful / unnecessary / trust / comments) and displayed it back. This is functional, but the data is ephemeral and is not a substitute for a moderated test.

## Part 2 — External usability checks reported in the final submission

The revised deck and AI Evidence Log supplied on 13 Dec 2026 report three small usability checks with UC customers:

- **Participants:** one survey participant, one neighbour and one member of the residential society.
- **Task:** each person described a real household concern and used the assistant to decide what to do next.
- **Examples:** unusual AC noise and water leakage in the kitchen.
- **Observed result:** all three were able to use the MVP.
- **Feedback:** suggestions felt useful when they matched the issue; users also valued the ability to say that no service was needed.
- **Next improvement:** make guidance more issue-specific, explain when waiting or taking no action is reasonable, and keep the booking decision with the customer.

These were three small usability checks, not a measure of booking conversion. No booking outcome was tracked.

## Part 3 — Protocol for a larger future validation round

### Who to recruit

Three people who match the provisional segment: urban households that completed an Urban Company home service in the last 3–6 months. Avoid friends who already know the concept. Do not pay for positive feedback.

### Session shape (20–25 minutes)

1. **Context (3 min).** Ask about the last home service and what happened afterwards. Do not show the app yet.
2. **Task (7 min).** Give one realistic scenario. Ask the participant to get a plan and explain what they would do next. Do not guide them through the UI.
3. **Probe (7 min).** What was clear? What felt unnecessary? Did the plan feel trustworthy? Did “no service needed” feel believable? Would they use it again?
4. **Close (3 min).** Capture one change they would make. Thank them. Do not ask for a testimonial.

### Scenarios

- **A:** Cleaning completed two months ago; everything seems fine; user is unsure whether to book again.
- **B:** AC serviced three months ago; a small new noise; user is unsure whether it is urgent.
- **C:** A vague concern with no service history; user wants help deciding what to do.

### Record exactly these fields

Use `mvp_user_testing_template.csv` from the Delivery Workspace:

`user_id, segment, scenario, initial_expectation, task_completed, observed_behaviour, confusion_or_friction, user_feedback, feature_usefulness, suggestions, next_iteration_change`

### Success signals

- The user can explain their next step in their own words.
- The user understands when the app says “no service needed now”.
- The user does not feel pushed toward a booking.
- Safety language is noticed when relevant.
- The user would consider using it again for a real “what next?” moment.

### Failure signals

- The user thinks the app is a booking flow or a sales channel.
- The user cannot tell whether the advice is optional or urgent.
- The user feels judged for not booking.
- The app invents context or gives unsafe repair instructions.
- The plan is generic enough that it could have been written without the user’s input.

## What would strengthen the evidence

- A larger task-based usability sample with consistent session notes.
- More survey responses and short customer interviews to improve generalisation.
- A second iteration focused on issue-specific guidance and clearer wait/no-action explanations.
- A properly designed booking-outcome study, only with appropriate private data and consent.

## Honest status

The MVP is **functionally validated and safety-checked at the build level**, and the final submission documents **three small external usability checks**. That is early qualitative evidence of usability and useful feedback. It is **not evidence of improved repeat booking or conversion**.
