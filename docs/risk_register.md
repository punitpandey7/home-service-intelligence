# Risk Register — Final MVP and Segment

Status: final for submission. Owner column uses roles, not personal names.

| # | Risk | Why it matters | Likelihood | Impact | Mitigation | Trigger / monitoring signal | Owner |
|---|---|---|---|---|---|---|---|
| 1 | Public-review sample is biased toward vocal and unhappy users | Themes may overstate complaint prevalence and miss silent customers | High | High | Label every insight as sample-based; keep source links; run primary research; never claim prevalence | A theme is treated as market-wide without survey/interview support | Research lead |
| 2 | AI hallucinated or unsupported insight | Misleads product decisions and damages trust | Medium | High | Quote + URL required; evidence log; confidence labels; correction log; abstention | Unsupported-claim rate above target | AI/product lead |
| 3 | AI over-claims repeat/non-return behaviour | A complaint is not proof that a customer churned | Medium | High | Separate explicit vs inferred signals; review low-confidence labels; never report churn rate | Inferred non-return label used as fact | Research lead |
| 4 | Unsafe or wrong home-repair advice | Could cause injury or property damage | Low | Very high | Safety escalation language; avoid technical repair instructions; advise qualified help; manual safety review | Any unsafe output in review or test | Product + safety reviewer |
| 5 | Unnecessary or pushy recommendations | Harms customer welfare and trust; contradicts the product promise | Medium | High | “Nothing now” path; need-check; user-judged unnecessary-recommendation metric; no promotions | Unnecessary-recommendation rate above 10% | Product lead |
| 6 | Weak demand for a separate assistant | Users may prefer search, WhatsApp or a local provider | Medium | High | Test the problem before adding features; keep MVP narrow; measure would-use-again | Users complete the task but would not use it again | Product lead |
| 7 | Missing city/service-category metadata | Segment and category conclusions may be wrong | High | Medium | Keep “unknown”; do not infer; prioritise a category only after primary evidence | A city/category claim appears without source metadata | Data lead |
| 8 | Survey sample too small (n=9) | Findings are directional, not representative | High | Medium | State the limitation; collect 6+ more responses and interviews; avoid percentages as population estimates | Fewer than 15 responses at final review | Research lead |
| 9 | Small external usability sample | Three usability checks provide early feedback but cannot establish demand or booking impact | Medium | High | Keep the three-test scope explicit; collect a larger task-based sample before product decisions; measure conversion only with appropriate data | Any claim that three tests prove adoption or repeat booking | Product lead |
| 10 | Groq rate limits / provider dependency | Classification or plan generation can fail during a demo | Medium | Medium | Rule-based fallback in MVP; checkpointed batch classification; retry logic; no reliance on live LLM for core evidence display | 429 errors or fallback mode in a demo | Engineering lead |
| 11 | Streamlit Cloud storage is ephemeral | App may show “No data loaded” after a redeploy | Medium | Medium | Commit a public seed dataset; auto-seed on first run; keep upload/export path | Empty app on a fresh deployment | Engineering lead |
| 12 | Privacy leakage through free-text input | Users may enter sensitive personal information | Low | High | Clear privacy note; no persistent storage of MVP input beyond session; no UC account connection; PII guidance | Any reported PII exposure or accidental storage | Engineering lead |
| 13 | Golden labels are not independently audited | Agreement rate could be mistaken for accuracy | Medium | Medium | Call it a lightweight review signal; keep disagreements visible; invite independent review | Agreement rate presented as accuracy | Research lead |
| 14 | Pricing/discount creep | A promotion would undermine the non-promotional product promise | Low | High | Explicitly exclude discounts, coupons, memberships and pricing advice; review copy and prompts | Any pricing or promotion suggestion in output | Product lead |

## Review cadence

- Before each demo: re-check live links, seed data and fallback behaviour.
- After each model/prompt change: re-run the golden-label review and inspect corrections.
- After every 3 user tests: review confusion, trust and unnecessary recommendations; make at most one major change.
- At the end of the validation round: decide whether to continue, narrow or stop the MVP. A useful “no” is a valid outcome.
