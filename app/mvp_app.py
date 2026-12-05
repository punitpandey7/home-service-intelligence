from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.utils import utc_now_iso

load_dotenv()

st.set_page_config(page_title="Home Care Plan Assistant (MVP)", page_icon="🏠", layout="wide")


def get_client():
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        return None, "GROQ_API_KEY not set. Using rule-based fallback."
    try:
        from groq import Groq
        return Groq(api_key=api_key), None
    except Exception as e:
        return None, f"Groq unavailable: {e}"


def rule_based_plan(data: dict) -> dict:
    last = data.get("last_service", "home service")
    issues = [i.strip() for i in data.get("issues", "").split(",") if i.strip()]
    plan = []
    plan.append({"title": "Review your last service outcome", "why": "Ensures the anchor service issue is fully resolved before considering anything else.", "action": f"Check whether the recent {last} outcome is satisfactory. If not, document the issue (no booking action taken by this app).", "priority": "High", "needs_validation": False})
    if issues:
        for issue in issues[:3]:
            plan.append({"title": f"Assess reported issue: {issue}", "why": "User-reported issue may need attention, but urgency depends on safety/impact.", "action": f"Inspect '{issue}'. If there is safety risk (electrical/water leakage/gas), seek appropriate professional help. Otherwise monitor and schedule only if needed.", "priority": "Medium", "needs_validation": True})
    else:
        plan.append({"title": "No immediate issue reported", "why": "Avoid unnecessary service recommendations.", "action": "No new service is recommended right now. Recheck only if a real need appears.", "priority": "Low", "needs_validation": False})
    plan.append({"title": "Preventive maintenance check (optional)", "why": "Some households benefit from periodic checks, but frequency varies by context.", "action": "Create a simple reminder for yourself only if relevant to your home condition. This is a suggestion, not a booking.", "priority": "Low", "needs_validation": True})
    return {
        "summary": "Personalized home-care checklist generated (rule-based fallback).",
        "recommendations": plan,
        "no_unnecessary_booking": "No service booking is recommended unless a clear need/safety issue is reported.",
        "evidence_note": "This MVP is a prototype. Recommendations are based on user input only and require validation with real users and domain experts.",
        "abstain": False,
    }


def ai_plan(data: dict) -> dict:
    client, err = get_client()
    if err:
        return {**rule_based_plan(data), "mode": "rule_based", "model_note": err}

    prompt = {
        "task": "Create a personalized home-care plan for a customer. This is NOT a booking app.",
        "rules": [
            "Do not book services, contact anyone, or perform transactions.",
            "Do not recommend unnecessary services.",
            "If no clear need is present, say no service is needed now.",
            "If evidence is insufficient, abstain or ask for clarification.",
            "Be transparent and safety-conscious.",
            "No discounts/memberships/pricing advice.",
            "Use only the user input; do not fabricate facts."
        ],
        "user_input": data,
        "output_json": {
            "summary": "string",
            "clarifying_questions": ["..."],
            "recommendations": [{"title":"", "why":"", "action":"", "priority":"High/Medium/Low", "needs_validation": True}],
            "no_unnecessary_booking": "string",
            "evidence_note": "string",
            "abstain": False
        }
    }
    try:
        resp = client.chat.completions.create(
            model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
            temperature=0.2,
            messages=[
                {"role": "system", "content": "You are a cautious home-care planning assistant. Return ONLY valid JSON. Never fabricate. Avoid unnecessary service recommendations."},
                {"role": "user", "content": json.dumps(prompt, ensure_ascii=False)},
            ],
            response_format={"type": "json_object"},
        )
        content = resp.choices[0].message.content or "{}"
        obj = json.loads(content)
        obj["mode"] = "ai"
        obj["model_note"] = ""
        return obj
    except Exception as e:
        out = rule_based_plan(data)
        out["mode"] = "rule_based"
        out["model_note"] = f"AI failed, used fallback: {str(e)[:200]}"
        return out


st.title("Home Care Plan Assistant (MVP)")
st.caption("Evidence-led prototype. Helps customers decide next home-care steps based on their input. No booking, no transactions, no unnecessary recommendations.")

with st.expander("What this MVP can / cannot do", expanded=True):
    st.markdown("""
**Can do**
- Collect your home/service context and generate a structured care plan/checklist.
- Highlight when no service seems needed now.
- Ask for clarification when information is insufficient.

**Cannot do**
- Book Urban Company services or contact professionals.
- Access Urban Company accounts or private data.
- Send messages or perform transactions.
- Guarantee outcomes or provide definitive causal diagnoses.
""")

st.subheader("1) Your context")
with st.form("mvp_form"):
    c1, c2 = st.columns(2)
    with c1:
        city = st.text_input("City (optional)", "")
        home_type = st.selectbox("Home type", ["Apartment", "Independent house", "Other"])
        last_service = st.text_input("Last completed service (anchor)", "AC servicing")
        last_service_date = st.text_input("Approx. date/month of last service", "")
    with c2:
        household = st.selectbox("Household context", ["Living alone", "Family", "Shared", "Other"])
        issues = st.text_area("Any current issues/needs? (comma-separated, optional)", "")
        preference = st.selectbox("Preference", ["Only if needed", "Preventive reminders are okay", "Not sure"])
    consent = st.checkbox("I understand this is a prototype and does not book services or store my data permanently.", value=False)
    submitted = st.form_submit_button("Generate my plan", type="primary")

if submitted:
    if not consent:
        st.error("Please confirm the prototype notice to continue.")
    else:
        data = {
            "city": city, "home_type": home_type, "last_service": last_service,
            "last_service_date": last_service_date, "household": household,
            "issues": issues, "preference": preference,
            "submitted_at": utc_now_iso(),
        }
        with st.spinner("Generating plan..."):
            result = ai_plan(data)
        st.session_state["mvp_result"] = result
        st.session_state["mvp_input"] = data

result = st.session_state.get("mvp_result")
if result:
    st.subheader("2) Your plan")
    st.write(result.get("summary", ""))
    if result.get("model_note"):
        st.caption(result.get("model_note"))
    if result.get("clarifying_questions"):
        st.markdown("**Clarifying questions (if needed):**")
        for q in result.get("clarifying_questions", []):
            st.write(f"- {q}")
    recs = result.get("recommendations", [])
    if isinstance(recs, list) and recs:
        for r in recs:
            with st.container(border=True):
                st.markdown(f"**{r.get('title','Recommendation')}** ({r.get('priority','')})")
                st.write("Why:", r.get("why", ""))
                st.write("Action:", r.get("action", ""))
                if r.get("needs_validation"):
                    st.caption("Needs validation with real users/domain context.")
    st.info(result.get("no_unnecessary_booking", "No unnecessary service recommendations."))
    st.caption(result.get("evidence_note", "Prototype output; validate with real users."))

    st.subheader("3) Feedback (for MVP testing)")
    with st.form("mvp_feedback"):
        useful = st.selectbox("Was this useful?", ["Yes", "Somewhat", "No"])
        unnecessary = st.selectbox("Did it recommend anything unnecessary?", ["No", "Unsure", "Yes"])
        trust = st.selectbox("Did you trust the output?", ["Yes", "Somewhat", "No"])
        comments = st.text_area("Comments / confusion points")
        fb = st.form_submit_button("Save feedback (session)")
        if fb:
            items = st.session_state.get("mvp_feedback_items", [])
            items.append({"at": utc_now_iso(), "useful": useful, "unnecessary": unnecessary, "trust": trust, "comments": comments})
            st.session_state["mvp_feedback_items"] = items
            st.success("Feedback saved in session (exportable by copy/download in future iteration).")
    if st.session_state.get("mvp_feedback_items"):
        st.dataframe(st.session_state["mvp_feedback_items"], use_container_width=True)

st.divider()
st.caption("Privacy: do not enter sensitive personal information. This prototype does not connect to Urban Company accounts or perform bookings.")
