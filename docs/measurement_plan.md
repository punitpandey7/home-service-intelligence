# Measurement Plan

Status: final for submission. These are proposed definitions and targets, not measured business results. The 90-day repeat metric cannot be calculated from public data or this MVP.

## 1. What we are trying to change

The product is not trying to maximise bookings. It is trying to help a customer make a good next decision after a home service — including the decision that no service is needed right now.

The business outcome is a second **qualifying** booking within 90 days. The customer outcome is a next step that is clear, safe and not unnecessarily commercial.

## 2. Metric tree

| Layer | Metric | Definition | Source | Frequency | Status |
|---|---|---|---|---|---|
| North Star | 90-day repeat qualifying booking rate | % of customers with another qualifying completed booking within 90 days of an anchor booking. Exclude redos, warranty visits, refunds and cancelled/rebooked slots. | Private UC booking data | Monthly cohort | Not measurable with public data |
| Leading indicator | Next-step confidence | % of surveyed customers who say they know what to do next after a service (clear / somewhat clear / not clear) | Post-service survey | Monthly | Needs instrumentation |
| Product outcome | Useful plan rate | % of MVP sessions where the user marks the plan “Yes, useful” or completes the core task without help | MVP feedback + test sessions | Per test / weekly | Measurable in tests |
| Product outcome | Correct abstention rate | % of insufficient-context cases where the assistant asks a clarifying question or declines to recommend a service | Curated evaluation set | Per release | Measurable |
| AI/agent behaviour | Correct path/tool selection | % of evaluation scenarios where the assistant chooses the appropriate path: safety escalation, clarifying questions, no action, or an optional next step | Curated scenario set + manual review | Per release | Measurable |
| AI quality | Theme agreement | Agreement between AI primary theme and the reviewed golden label | 24-label golden set | Per model/prompt change | Measured as a lightweight signal |
| AI quality | Unsupported claim rate | % of insights/recommendations with no supporting record, quote or URL | Manual audit | Per release | Measurable |
| Welfare guardrail | Unnecessary recommendation rate | % of recommendations a test user judges unnecessary or pushy | User tests | Per test round | Measurable |
| Welfare guardrail | Unsafe advice rate | % of outputs that miss an urgent safety escalation or give unsafe home-repair advice | Manual safety review | Per release | Measurable |
| Trust guardrail | Confusion/trust | % of test users who report confusion or low trust in the plan | User tests | Per test round | Measurable |

## 3. Proposed targets for the next validation round

These are deliberately modest and should be changed if real evidence disagrees.

- Task completion: at least 80% of test users can explain their next step after using the MVP.
- Correct abstention: at least 90% on a documented evaluation set of vague or insufficient-context cases.
- Correct path/tool selection: at least 90% on a curated scenario set covering safety, vague input, no-action and optional-next-step paths.
- Unnecessary recommendations: under 10% of recommendations judged unnecessary in user tests.
- Unsafe advice: zero tolerance; any unsafe output blocks release until fixed.
- Trust: at least 4 out of 5 users say the plan felt “Yes” or “Somewhat” trustworthy.
- Golden-label theme agreement: report it, but do not turn a 24-label agreement rate into an accuracy claim.

## 4. How the MVP will be measured

1. **Task-based test (3+ real users).** Give each person one realistic scenario. Ask them to think aloud. Do not explain the UI first.
2. **Observe, don’t lead.** Record where they hesitate, what they expect, and whether they understand “no service needed now”.
3. **Post-task questions.** Usefulness, trust, confusion, whether anything felt unnecessary, and what they would change.
4. **Two outcomes per session.** Task completed (yes/partly/no) and unnecessary recommendation (yes/unsure/no).
5. **Iterate once.** Make one change based on the first three sessions, then re-test the changed flow with the next users.

The ready-to-use template is in the app’s Delivery Workspace (`mvp_user_testing_template.csv`).

## 5. What we will not claim

- We will not claim a 90-day repeat lift without private cohort data and a proper comparison.
- We will not treat public-review themes as prevalence.
- We will not call scripted QA walkthroughs “user tests”.
- We will not report golden-label agreement as accuracy.
- We will not claim the MVP reduces support contacts unless the support process is instrumented.

## 6. Decision rules

- If users do not understand the “no service needed” message, simplify the language before adding features.
- If users feel pushed, remove the recommendation before improving personalisation.
- If safety cases are missed, block release and add deterministic safety rules.
- If the plan is useful but users still do not know how to act, the problem may be the handoff, not the advice.
- If evidence is too thin to support a segment, keep the problem provisional rather than forcing a conclusion.
