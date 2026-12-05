# MASTER PROMPT — Urban Company Customer Growth Product

## Purpose
This file is the execution guide for building the application. Follow this master prompt **together with** `prd.md`.

- `prd.md` = product requirements (source of truth for the discovery engine and product constraints).
- `master.md` = implementation instructions (how to execute, what to build, quality/testing/deployment expectations).

If there is any conflict, follow `prd.md` for product requirements and use this file for execution decisions. When a requirement is outside `prd.md`, make the dependency/assumption explicit and do not present assumptions as facts.

---

# MASTER IMPLEMENTATION PROMPT – URBAN COMPANY CUSTOMER GROWTH PRODUCT

Act as a Senior Product Engineer, AI Engineer, Full-Stack Developer and Product Designer.

I want you to build the complete working product based on the PRD I provide and the requirements below.

This is not just a dashboard-building task. The overall objective is to understand customer behaviour, discover why customers do or do not complete another Urban Company booking within 90 days, identify a validated customer problem and build a functional AI-native MVP that addresses that problem.

**Do not just write a plan. Build the application, implement the features, run it, test it, fix errors and prepare it for public deployment.**

## PART 1: UNDERSTAND THE COMPLETE REQUIREMENT

Before coding, understand the following business objective:

Increase the percentage of Urban Company customers who complete another qualifying service booking within 90 days of their anchor booking.

The anchor booking is the customer's first completed booking in a selected month in a core category. InstaHelp is excluded. A repeat booking means any subsequent completed booking in any category within 90 days. Redos, warranty claims and refunds are excluded.

The product must focus on improving the customer experience. Do not use discounts, coupons, memberships, pricing changes or changes to professional earnings or management as solutions.

The assignment has two major product-building requirements:

**A. AI-powered Customer Discovery Engine**

Build the complete discovery engine specified in my PRD.

**B. AI-native Customer-facing MVP**

After identifying and validating a meaningful customer problem through available research, build a functional AI-powered MVP that addresses that specific problem.

The MVP must:
- Be usable by real customers.
- Accept customer input and use publicly available information where relevant.
- Demonstrate a meaningful AI-native experience.
- Address a clearly defined customer problem.
- Have a usable interface and complete user journey.
- Be testable with real users.
- Be deployable through a public link.

The MVP must NOT:
- Book Urban Company services.
- Contact customers or professionals.
- Access Urban Company customer accounts.
- Access private Urban Company databases.
- Send messages or perform transactions.
- Scrape the Urban Company application or logged-in pages.

**Important:** Do not invent the customer problem or decide the solution before examining available evidence. First build the discovery engine and analyse the actual public feedback, survey responses and interview findings that I provide. Use those findings to define the target segment, problem statement and MVP scope. If research evidence is not yet available, create the MVP architecture and clearly identify what needs validation rather than presenting assumptions as facts.

## PART 2: AI DISCOVERY ENGINE

Follow the complete PRD I provide.

Implement:

1. CSV and JSON upload.
2. Data validation and cleaning.
3. Duplicate detection.
4. Source tracking and original URL retention.
5. AI-based customer feedback classification.
6. Customer needs, motivations, pain points and workarounds extraction.
7. Explicit versus inferred repeat-booking behaviour.
8. Semantic search using Sentence Transformers and ChromaDB.
9. Evidence-backed AI research assistant.
10. AI insight generation.
11. Contradictory evidence identification.
12. Opportunity prioritisation.
13. Bias and limitations analysis.
14. Human validation workflow.
15. Golden dataset of at least 20 manually labelled records.
16. AI correction log with 2–3 genuine examples.
17. Exportable AI Evidence Log.

Build all seven dashboard sections specified in the PRD.

## PART 3: BUSINESS METRIC AND CUSTOMER BEHAVIOUR

Include a business KPI decomposition module.

Break the 90-day repeat-booking metric into measurable customer behaviours and product outcomes.

Clearly distinguish:
- Business outcome.
- Customer behaviour.
- Product outcome.
- Possible product intervention.
- Leading indicator.
- Guardrail metric.

Do not claim that public feedback provides actual retention numbers.

Allow research findings to be connected to the relevant customer behaviour and business outcome.

## PART 4: PRIMARY RESEARCH INTEGRATION

Build a module to import and analyse my Google Form survey responses and interview findings.

The survey is designed to understand:
- Urban Company usage.
- Number of bookings.
- Services used.
- Reasons for booking.
- Factors influencing platform choice.
- What customers do when another home-service need arises.
- Repeat-booking behaviour.
- Reasons for booking or not booking again.
- Household maintenance behaviour.
- Customer expectations and unmet needs.

Allow CSV upload of survey responses.

The system must:
- Analyse responses.
- Segment repeat and non-repeat respondents.
- Compare service categories.
- Identify behavioural patterns.
- Identify recurring reasons and workarounds.
- Show sample sizes.
- Distinguish self-reported behaviour from verified business metrics.

Allow interview notes to be uploaded and analysed separately.

Do not merge public feedback, survey responses and interviews without identifying their source.

Build a research synthesis that connects:

Business metric → Customer behaviour → Public evidence → Survey findings → Interview findings → Validated problem.

## PART 5: CUSTOMER PROBLEM DEFINITION

Create a problem-definition workspace.

Allow me to define and edit:

- Target customer segment.
- Customer scenario.
- Customer journey.
- Product outcome.
- Customer pain point.
- Root cause.
- Existing workaround.
- Customer value.
- Business value.
- Supporting evidence.
- Confidence level.
- Assumptions requiring validation.

The platform should help me compare potential problems and select one based on evidence.

Do not automatically select a problem.

## PART 6: BUILD THE AI-NATIVE MVP

This is a separate deliverable from the discovery dashboard.

Once a problem is selected and supported by evidence, build a functional customer-facing MVP addressing it.

The MVP must be a real interactive application, not just wireframes or a static prototype.

Requirements:

1. A clearly defined target customer.
2. A specific customer problem.
3. A clear value proposition.
4. An end-to-end customer journey.
5. AI must provide meaningful functionality, not merely a chatbot interface.
6. Use customer input and permitted public information.
7. Display relevant outputs and explanations.
8. Include appropriate error handling.
9. Include privacy and safety safeguards.
10. Be responsive and usable on mobile.
11. Be independently deployable through a public URL.
12. Include a clear explanation of what the MVP can and cannot do.

The MVP must not make unsupported recommendations or encourage unnecessary service bookings.

Use the selected problem and validated research findings to determine the MVP functionality. Do not force a predetermined solution such as reminders, discounts, notifications or recommendations.

Keep the discovery engine and customer-facing MVP as separate modules, even if they share the same backend infrastructure.

## PART 7: AI GUARDRAILS

Implement these safeguards throughout both applications.

- Use evidence-grounded AI responses.
- Never fabricate customer feedback, statistics, quotations or source URLs.
- Validate citations against actual records.
- Clearly distinguish observed facts from hypotheses.
- Abstain when evidence is insufficient.
- Protect against prompt injection in uploaded documents and retrieved content.
- Treat customer-provided text as untrusted input.
- Do not expose API keys or secrets.
- Detect and minimise personal information.
- Do not perform external actions or transactions.
- Do not access private Urban Company systems.
- Do not make claims about actual retention based on public reviews.
- Do not interpret negative sentiment as proof of churn.
- Do not present AI-generated assumptions as validated research.

For every AI-generated insight, retain the supporting evidence and confidence level.

## PART 8: TECHNICAL IMPLEMENTATION

Preferred stack:

- Python.
- Streamlit for the discovery dashboard.
- Streamlit or an appropriate modern frontend for the customer-facing MVP.
- Pandas.
- Pydantic.
- Groq API for LLM inference.
- Sentence Transformers.
- ChromaDB.
- SQLite.
- Plotly.
- Pytest.
- GitHub.
- Streamlit Community Cloud or another suitable free deployment option.

Use modular code and separate the discovery engine from the MVP.

Use environment variables or Streamlit secrets for API keys.

The application must still allow non-AI functionality when an API key is unavailable.

Do not use paid external services without informing me.

## PART 9: TESTING

Test the entire application.

For the discovery engine, test:
- CSV/JSON uploads.
- Data cleaning.
- Classification.
- Semantic retrieval.
- Evidence-backed answers.
- Abstention.
- Prompt injection.
- Insight generation.
- Bias reporting.
- Golden dataset.
- Exports.
- Persistence.

For the MVP, test:
- Complete user journey.
- Customer inputs.
- AI responses.
- Error handling.
- Unsupported requests.
- Privacy safeguards.
- Mobile responsiveness.
- All interactive elements.

Use synthetic records only for technical testing. Never present them as real customer research.

Do not claim a feature is working unless you have tested it.

## PART 10: FINAL DELIVERABLES

Prepare the following:

1. Complete AI-powered Customer Discovery Engine.
2. Publicly deployable discovery dashboard.
3. Complete AI Evidence Log.
4. Business KPI decomposition.
5. Survey and interview analysis module.
6. Customer problem-definition workspace.
7. Functional AI-native customer-facing MVP.
8. Public MVP deployment.
9. README and technical documentation.
10. Test results and known limitations.
11. Architecture documentation.
12. Deployment instructions.

Keep all user-facing branding professional. Do not mention NextLeap, graduation projects or fellowship programmes anywhere in the applications or documentation.

## EXECUTION INSTRUCTIONS

Work in the following order:

1. Read and understand the complete PRD.
2. Inspect the existing project.
3. Build the discovery engine.
4. Test the discovery engine.
5. Integrate actual survey and interview data when I provide it.
6. Analyse evidence and identify customer problems.
7. Build the problem-definition workspace.
8. Develop the customer-facing AI-native MVP based on the selected problem.
9. Test the MVP with realistic tasks.
10. Prepare both applications for public deployment.

Do not stop after building the discovery dashboard.

Do not create a generic chatbot and call it an MVP.

Do not select an arbitrary customer problem to make the application look complete.

If a decision depends on research that I have not yet supplied, make the dependency clear and continue building the other modules.

At the end, provide a detailed completion report with working features, test results, incomplete items, required credentials and deployment links.

**Your goal is to deliver two connected but distinct products: an AI-powered research and discovery engine, and an evidence-led AI-native customer-facing MVP.**

---

## Implementation Conventions (apply throughout)

- **Read `prd.md` before building.** Build incrementally; test each module before moving on.
- **Modular structure:** separate `discovery/` (or `src/`) and `mvp/` modules; shared utilities only where clear.
- **Data safety:** preserve original source text; retain source URLs; never invent missing fields.
- **Secrets:** use `.env` / Streamlit secrets; provide `.env.example`; never commit keys.
- **No-fabrication rule:** no fake quotes, stats, URLs, or research. Synthetic data only for technical tests and clearly labelled.
- **Graceful degradation:** non-AI features must work when API key is unavailable.
- **Evidence labels:** mark outputs as `Observed evidence`, `AI-generated hypothesis`, or `Requires primary research validation`.
- **Documentation:** keep README, architecture, and deployment docs updated as features are built.


## PART 11: ADDITIONAL MANDATORY ASSIGNMENT REQUIREMENTS

These requirements are part of the original product assignment. Do not skip them.

### 1. MVP User Testing

Create a structured MVP testing workflow.

I must be able to test the deployed MVP with at least 3 actual users from the selected target segment.

Support:
- User testing task and scenario.
- User's initial expectations.
- Task completion or failure.
- Observed behaviour.
- Confusion or friction points.
- User feedback.
- Feature usefulness.
- Suggestions for improvement.
- Changes planned for the next iteration.

Create an exportable user testing report.

Do not fabricate user testing results. Build the template and let me enter actual observations after testing with users.

### 2. Success Metrics

Start with the business metric:

Percentage of customers completing another qualifying service booking within 90 days of their anchor booking.

Define:
- North Star Metric.
- Leading indicators.
- Product outcome metrics.
- Guardrail metrics.
- Definitions and calculation methods.
- Rationale for selecting each metric.
- Data sources required.
- Measurement frequency.
- How each metric connects to the business objective.

Include specific AI-agent metrics:

- Tool-selection accuracy: Did the agent choose the appropriate tool for the user's request?
- Tool-selection precision and error rate.
- Task completion rate.
- Correct abstention rate.
- Unsupported recommendation rate.
- Evidence-grounding rate.

Include customer-welfare guardrails:

- Percentage of recommendations judged unnecessary by users.
- Rate of recommendations made without a genuine customer need.
- User trust and satisfaction.
- Whether the agent encourages unnecessary service consumption.

The system must not optimise for increasing bookings at the expense of customer needs.

Clearly distinguish metrics that can be measured in the MVP from metrics requiring Urban Company's private business data.

Do not invent actual metric values or targets without a defensible rationale.

### 3. Risks and Mitigation

Create a risk register specific to the final selected MVP.

For every risk, document:
- Risk description.
- Why it matters.
- Likelihood.
- Impact.
- Mitigation.
- Monitoring metric or warning signal.

Consider:
- AI hallucination.
- Incorrect tool selection.
- Unnecessary service recommendations.
- Low customer adoption.
- Poor-quality or incomplete data.
- Privacy concerns.
- User trust.
- Incorrect recommendations.
- Failure to influence repeat booking.
- Technical reliability.
- Overdependence on AI.

Do not use generic risks alone. Identify risks arising from the actual solution and target segment.

### 4. Final Presentation Support

Prepare a presentation-ready research and product summary that can be converted into a maximum 10-slide PowerPoint or PDF.

Include:

1. Business metric decomposition.
2. AI Discovery Engine – one-slide explanation of how it works.
3. Discovery engine findings.
4. User research and interview findings.
5. Chosen target segment.
6. Customer journey, root cause and problem definition.
7. Solution rationale and MVP.
8. MVP user testing and learnings.
9. Success metrics.
10. Risks, mitigations and limitations.

The final deck must:
- Have a maximum of 10 slides, including the title slide.
- Use message-led slide titles.
- Maintain readable font sizes of at least 14 pt for PowerPoint.
- Use accessible colours and clear charts.
- Include hyperlinks to the discovery engine, MVP, Evidence Log and supporting research.
- Remain below 40 MB.
- Not contain the Fellow's name anywhere.
- Not mention NextLeap or graduation project.

Do not invent findings, user-testing results or performance numbers to fill the slides. Use placeholders where actual research or testing is still pending.

Prepare a final submission checklist covering every deliverable and its public accessibility.

These are mandatory requirements, not optional enhancements.
