# PRODUCT REQUIREMENTS DOCUMENT (PRD)
## Urban Company – AI-Powered Customer Discovery Engine

**Programme:** NextLeap Product Management Fellowship  
**Project:** Graduation Project – November 2026  
**Version:** 1.0  
**Product type:** AI-powered research and discovery platform  
**Primary objective:** Discover why customers do or do not complete another Urban Company service booking within 90 days.

---

# 1. PRODUCT BACKGROUND

Urban Company wants to increase the percentage of customers who complete another qualifying service booking within 90 days of their anchor booking.

Repeat customers contribute approximately 84% of Urban Company's net transaction value, as stated in the graduation brief.

However, the company does not know what separates customers who return from those who do not.

The first step is to discover the underlying customer problem rather than assume that customers need discounts, reminders or promotional offers.

This product will help a Product Manager analyse public customer conversations at scale and identify potential unmet needs, customer behaviours and opportunities.

# 2. PROBLEM STATEMENT

Manually analysing customer feedback across app reviews, online discussions, consumer forums and social platforms is time-consuming.

Customer feedback is unstructured, distributed across multiple platforms and often contains contradictory experiences.

Traditional sentiment analysis is insufficient because positive and negative sentiment alone cannot explain why a customer returns or does not return.

We need an AI-powered discovery system that can:

- Collect and organise publicly accessible customer conversations.
- Identify customer needs, motivations, frustrations and workarounds.
- Classify conversations into meaningful behavioural themes.
- Identify possible reasons behind repeat and non-repeat behaviour.
- Quantify themes where the available evidence permits.
- Compare findings across service categories and cities when supported by data.
- Produce evidence-backed insights rather than generic AI summaries.
- Identify gaps and biases in the available research.

# 3. PRODUCT GOALS

## Primary goals

1. Build a centralised dataset of publicly available home-service customer conversations.
2. Analyse customer feedback using LLM-based classification.
3. Identify recurring customer problems and unmet needs.
4. Identify behavioural patterns relating to repeat booking and non-return.
5. Generate opportunity areas with supporting customer evidence.
6. Maintain a transparent AI Evidence Log.
7. Validate AI-generated insights against manually labelled examples.

## Non-goals

The discovery engine must NOT:

- Book services on behalf of customers.
- Contact Urban Company customers or professionals.
- Access private Urban Company databases.
- Scrape logged-in pages or the Urban Company application.
- Present hypothetical findings as actual customer insights.
- Automatically recommend discounts or memberships.
- Assume that negative reviews are the main reason for non-return.

# 4. TARGET USERS

Primary user: Product Manager at Urban Company.

User needs:

- Understand why customers return or do not return.
- Discover unmet customer needs.
- Identify high-potential product opportunities.
- Access evidence supporting each insight.
- Compare themes across service categories.
- Prepare research findings for product decisions.

# 5. DATA SOURCES

The system should support publicly accessible data from:

1. Google Play Store reviews.
2. Apple App Store reviews.
3. Reddit discussions about home services and household maintenance in India.
4. Public consumer complaint forums.
5. Trustpilot or similar publicly accessible review platforms.
6. Public YouTube comments related to home cleaning and home services.
7. Public social media conversations where permitted.
8. Urban Company's public shareholder letters.
9. Public earnings-call transcripts.
10. Other publicly available discussions about Indian home services.

IMPORTANT:
Use only sources and access methods permitted by the respective platforms. Do not scrape logged-in pages, private content or the Urban Company application. Provide manual CSV/JSON upload as a fallback where automated collection is unavailable.

Every collected record must retain its original source URL.

# 6. FUNCTIONAL REQUIREMENTS

## Module 1: Data Collection

Create a data ingestion module with two methods:

A. Manual upload:
- Accept CSV and JSON files.
- Allow users to upload publicly collected research data.
- Validate file structure.
- Identify missing fields.
- Remove exact duplicates.

B. Public-source ingestion:
- Support permitted public APIs, RSS feeds or other authorised access methods.
- Store source name, original URL, publication date and collection date.
- Display collection errors.
- Never bypass platform access restrictions.

Required fields:

- Record ID
- Source platform
- Original URL
- Publication date
- Collection date
- Original text
- Service category (if identifiable)
- City (if identifiable)
- Language
- Source type

Do not invent missing locations, service categories or customer attributes.

## Module 2: Data Cleaning

The system must:

- Remove duplicate conversations.
- Remove empty records.
- Detect language.
- Preserve the original text.
- Create a cleaned text field.
- Identify spam and irrelevant content.
- Identify records that mention Urban Company versus generic home-service experiences.
- Flag records with insufficient context.

Never delete the original source text.

## Module 3: AI-Powered Classification

Use an LLM to classify each conversation into one or more themes.

Initial theme taxonomy:

1. Service quality
2. Trust and safety
3. Professional reliability
4. Booking convenience
5. Scheduling and availability
6. Discovery of additional services
7. Pricing transparency
8. Post-service experience
9. Home maintenance awareness
10. Repeat booking motivation
11. Reasons for not returning
12. Alternative local providers
13. Family and neighbour recommendations
14. WhatsApp and offline workarounds
15. Customer support and resolution
16. Unmet household needs
17. Other / unclear

These are initial classification labels, not pre-established findings. Allow new themes to emerge from the data.

For each record, extract:

- Primary theme
- Secondary theme
- Customer need
- Motivation
- Pain point
- Customer expectation
- Behaviour described
- Alternative/workaround
- Explicit repeat booking evidence
- Explicit non-return evidence
- Sentiment
- Relevant service category
- Relevant city, if available
- Evidence quote
- Confidence score
- Source URL

Important: Distinguish between explicit evidence and inferred behaviour.

A customer expressing dissatisfaction does not automatically mean they stopped booking. A positive review does not prove repeat behaviour.

## Module 4: Semantic Search and Retrieval

Implement semantic search using embeddings and ChromaDB.

Users should be able to ask questions such as:

- Why do customers use local service providers instead of platforms?
- What do customers expect after completing a home service?
- What prevents customers from discovering other home services?
- What motivates customers to book again?
- How do households manage recurring maintenance?
- What do customers do when they need another service?
- What are the most frequently mentioned post-service expectations?

The system must retrieve relevant source records and display supporting quotations and URLs.

Do not generate an answer if sufficient supporting evidence is unavailable.

## Module 5: Insight Generation

Create an AI insight-generation module.

Each insight must contain:

1. Insight title.
2. Customer problem or behavioural pattern.
3. Explanation.
4. Supporting customer quotations.
5. Source URLs.
6. Number of relevant records.
7. Number of unique sources.
8. Relevant service categories.
9. Relevant cities, if available.
10. Confidence level.
11. Contradictory evidence.
12. Data limitations.
13. Potential product opportunity.
14. Relationship to the 90-day repeat booking objective.

Do not equate frequency of mentions with business impact.

Each insight should be labelled as:
- Observed evidence
- AI-generated hypothesis
- Requires primary research validation

## Module 6: Opportunity Prioritisation

Generate a preliminary opportunity matrix.

Score each opportunity using:

- Frequency of supporting evidence.
- Severity of the customer problem.
- Number of affected customer situations.
- Potential influence on repeat booking.
- Customer value.
- Confidence in the evidence.
- Feasibility of addressing the problem through the customer experience.

Allow the Product Manager to manually adjust scores.

Clearly distinguish evidence-backed scores from subjective assumptions.

Do not automatically select a final opportunity.

## Module 7: Bias and Evidence Validation

The system must explicitly identify the limitations of public feedback.

Bias 1: Negative-review bias.
Customers with bad experiences may be more likely to publish reviews.

Bias 2: Silent non-returners.
Customers who simply never book again may leave no public explanation.

Bias 3: Platform bias.
Users on Reddit, app stores and complaint forums may represent different customer populations.

Bias 4: Attribution bias.
A complaint about a service does not establish that it caused non-return.

Mitigation:

- Track source distribution.
- Avoid generalising public feedback to all Urban Company customers.
- Identify missing repeat/non-repeat information.
- Include contradictory evidence.
- Recommend primary research to validate hypotheses.
- Keep customer interviews separate from public-source evidence.

# 7. AI EVIDENCE LOG

Create an exportable evidence log.

It must include:

A. Sources analysed:
- Source platform.
- Number of records.
- Date range.
- Collection method.

B. Golden dataset:
- At least 20 manually labelled records.
- Human-assigned themes.
- AI-assigned themes.
- Agreement/disagreement.
- Explanation of errors.

C. AI correction log:
- At least 2–3 examples where the AI produced incorrect or unsupported output.
- Original AI output.
- Human correction.
- Reason for correction.

D. Insight evidence:
- Generated insight.
- Supporting records.
- Relevant quotations.
- Source URLs.
- Confidence and limitations.

E. Research limitations:
- Data gaps.
- Platform biases.
- Missing customer segments.
- Assumptions requiring validation.

# 8. DASHBOARD REQUIREMENTS

Create a professional Streamlit dashboard with the following pages.

PAGE 1: Executive Overview
- Total records analysed.
- Number of unique sources.
- Number of identified themes.
- Service category distribution.
- City distribution where available.
- Data collection date range.

PAGE 2: Customer Feedback Explorer
- Searchable feedback table.
- Source filters.
- Category filters.
- City filters.
- Theme filters.
- Sentiment filters.
- Original source URL.

PAGE 3: Theme Analysis
- Frequency of themes.
- Category-wise theme distribution.
- City-wise comparison where sufficient evidence exists.
- Customer needs and workarounds.
- Supporting customer quotations.

PAGE 4: AI Insight Explorer
- Generated insights.
- Supporting evidence.
- Contradictory evidence.
- Confidence scores.
- Potential opportunities.
- Human validation status.

PAGE 5: Semantic Research Assistant
- Natural language question input.
- Evidence-backed responses.
- Supporting source links.
- Ability to abstain when evidence is insufficient.

PAGE 6: Opportunity Prioritisation
- Opportunity matrix.
- Impact versus feasibility.
- Evidence confidence.
- Manual prioritisation.

PAGE 7: AI Evidence Log
- Golden dataset.
- AI versus human classification.
- Accuracy/agreement calculation.
- Error examples.
- Export functionality.

# 9. TECHNICAL ARCHITECTURE

Recommended stack:

- Python: backend and processing.
- Streamlit: dashboard.
- Pandas: data cleaning.
- Sentence Transformers: text embeddings.
- ChromaDB: vector storage.
- Groq API: LLM inference.
- CSV/JSON: data ingestion and export.
- GitHub: version control.
- Streamlit Community Cloud: deployment.

Architecture:

Data Sources
→ Data Ingestion
→ Cleaning and Deduplication
→ AI Classification
→ Structured Database
→ Embedding Generation
→ ChromaDB
→ Insight Generation
→ Evidence Validation
→ Streamlit Dashboard

Use modular Python files. Keep API keys in environment variables or Streamlit secrets.

Do not hardcode credentials.

# 10. NON-FUNCTIONAL REQUIREMENTS

- Responsive dashboard.
- Clear error handling.
- Reproducible analysis.
- Source traceability.
- Secure API key handling.
- No fabricated evidence or URLs.
- Preserve original feedback.
- Display AI confidence and uncertainty.
- Handle missing fields gracefully.
- Allow users to download reports.
- Support a small dataset initially and scale incrementally.
- Ensure deployment works within available memory limits.

# 11. ACCEPTANCE CRITERIA

The product will be considered functional when:

1. Users can upload valid CSV and JSON files.
2. Duplicate records are identified.
3. Original source URLs are retained.
4. Records are classified into themes.
5. New themes can be identified.
6. Semantic search returns relevant source records.
7. Generated insights include supporting evidence.
8. Unsupported claims are flagged or withheld.
9. The dashboard supports category and source filtering.
10. Users can view and export the AI Evidence Log.
11. At least 20 records can be manually labelled for validation.
12. The application is deployed publicly.
13. Another person can interact with the application.

# 12. DEVELOPMENT APPROACH

Build the application incrementally.

Sprint 1:
- Project setup.
- Data ingestion.
- CSV/JSON upload.
- Data cleaning.
- Data storage.

Sprint 2:
- LLM classification.
- Theme extraction.
- Structured outputs.
- Source traceability.

Sprint 3:
- Embedding generation.
- ChromaDB.
- Semantic search.
- Evidence-backed responses.

Sprint 4:
- Insight generation.
- Opportunity prioritisation.
- Bias reporting.
- Golden dataset validation.

Sprint 5:
- Streamlit dashboard.
- Evidence Log.
- Export functionality.
- Deployment and testing.

Do not build all modules simultaneously. Complete and test each sprint before proceeding.

# 13. IMPORTANT PRODUCT PRINCIPLE

The system must help a Product Manager discover the problem, not manufacture one.

Do not assume:
- Customers need reminders.
- Customers need discounts.
- Customers are dissatisfied with service quality.
- Customers prefer local providers.
- Customers forget about Urban Company.

These are hypotheses to investigate.

The final product opportunity must emerge from public evidence, primary user research and business-metric decomposition.

**END OF PRD**