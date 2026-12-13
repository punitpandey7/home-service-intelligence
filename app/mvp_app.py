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
    plan.append({
        "title": "Check how your last service went",
        "why": f"Before planning anything new, it helps to make sure the recent {last} actually solved the problem.",
        "action": f"Take a quick look at the result of your recent {last}. If something still feels off, note what happened and what you expected. This app won’t book or contact anyone for you.",
        "priority": "High",
        "needs_validation": False,
    })
    if issues:
        for issue in issues[:3]:
            low = issue.lower()
            safety = any(k in low for k in ["leak", "spark", "smell", "gas", "shock", "fire", "water"])
            plan.append({
                "title": f"Look into: {issue}",
                "why": "You mentioned this issue, so it’s worth checking. The right next step depends on how urgent or risky it is.",
                "action": (
                    f"Check '{issue}' closely. Because this could be a safety risk, please get appropriate professional help quickly."
                    if safety else
                    f"Check '{issue}' and note when it happens, how often, and how much it affects daily life. If it’s minor and not getting worse, you may not need a new service right now."
                ),
                "priority": "High" if safety else "Medium",
                "needs_validation": not safety,
            })
    else:
        plan.append({
            "title": "No new service needed right now",
            "why": "You didn’t report a clear issue, so the safest recommendation is not to book anything unnecessarily.",
            "action": "Nothing urgent to do. If a real need shows up later, come back and we’ll help you decide the next step.",
            "priority": "Low",
            "needs_validation": False,
        })
    plan.append({
        "title": "Optional: set a simple reminder",
        "why": "Some homes benefit from preventive checks, but it depends on your home, usage, and last service outcome.",
        "action": "If it feels useful, set a personal reminder to recheck this area later. Skip this if everything is working fine.",
        "priority": "Low",
        "needs_validation": True,
    })
    return {
        "summary": f"Here’s a simple, no-pressure plan based on what you shared about your {last}.",
        "clarifying_questions": [] if issues else ["Is there anything in your home that feels unsafe, broken, or unusually inconvenient right now?"],
        "recommendations": plan,
        "no_unnecessary_booking": "No new service is recommended unless there’s a clear need or a safety concern.",
        "evidence_note": "This is a prototype plan based only on what you entered. It’s meant to support your decision, not replace a professional inspection.",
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
            "Use only the user input; do not fabricate facts.",
            "Write like a helpful, calm human: plain language, warm, specific, not robotic or salesy.",
            "Keep recommendations practical and few (max 4).",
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
                {"role": "system", "content": "You are a cautious, warm home-care planning assistant. Write like a thoughtful human: clear, calm, and practical. Return ONLY valid JSON. Never fabricate. Avoid unnecessary service recommendations. If unsure, ask a clarifying question or abstain."},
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


st.title("Home Care Plan Assistant")
st.caption("A calm, practical helper for deciding what to do next after a home service. No booking, no sales push, no unnecessary recommendations.")

with st.expander("What this can and can’t do", expanded=False):
    st.markdown("""
**What it can do**
- Turn the context you share into a simple, practical next-step plan.
- Tell you when it’s okay to wait and do nothing right now.
- Ask a clarifying question when it doesn’t have enough information.

**What it won’t do**
- Book services, contact professionals, or take payments.
- Access any Urban Company account or private data.
- Guess or make up facts about your home.
""")

st.subheader("1) Tell us a bit about your home")
with st.form("mvp_form"):
    c1, c2 = st.columns(2)
    with c1:
        city = st.text_input("City (optional)", "")
        home_type = st.selectbox("Home type", ["Apartment", "Independent house", "Other"])
        last_service = st.text_input("Last completed service", "AC servicing")
        last_service_date = st.text_input("When was it done? (approx. month/date)", "")
    with c2:
        household = st.selectbox("Who lives there?", ["Living alone", "Family", "Shared", "Other"])
        issues = st.text_area("Anything bothering you right now? (optional, comma-separated)", "", placeholder="e.g., AC making noise, water leakage, nothing right now")
        preference = st.selectbox("How do you prefer to handle home care?", ["Only if needed", "Preventive reminders are okay", "Not sure"])
    consent = st.checkbox("I understand this is a prototype. It won’t book services or store my details permanently.", value=False)
    submitted = st.form_submit_button("Get my plan", type="primary")

if submitted:
    if not consent:
        st.error("Please tick the checkbox so we know you’re okay to continue.")
    else:
        data = {
            "city": city, "home_type": home_type, "last_service": last_service,
            "last_service_date": last_service_date, "household": household,
            "issues": issues, "preference": preference,
            "submitted_at": utc_now_iso(),
        }
        with st.spinner("Putting together a simple plan..."):
            result = ai_plan(data)
        st.session_state["mvp_result"] = result
        st.session_state["mvp_input"] = data

result = st.session_state.get("mvp_result")
if result:
    st.subheader("2) Your next steps")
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
                if r.get("needs_validation") and str(r.get("priority", "")).lower() != "high":
                    st.caption("Optional step — check whether it fits your situation.")
    st.info(result.get("no_unnecessary_booking", "No unnecessary service recommendations."))
    st.caption(result.get("evidence_note", "Prototype output; validate with real users."))

    st.subheader("3) Quick feedback")
    st.caption("This helps improve the prototype. Your feedback stays in this session only.")
    with st.form("mvp_feedback"):
        useful = st.selectbox("Did this help you decide what to do next?", ["Yes", "Somewhat", "No"])
        unnecessary = st.selectbox("Did it suggest anything you didn’t need?", ["No", "Unsure", "Yes"])
        trust = st.selectbox("Did the plan feel trustworthy?", ["Yes", "Somewhat", "No"])
        comments = st.text_area("Anything confusing or missing? (optional)")
        fb = st.form_submit_button("Save feedback")
        if fb:
            items = st.session_state.get("mvp_feedback_items", [])
            items.append({"at": utc_now_iso(), "useful": useful, "unnecessary": unnecessary, "trust": trust, "comments": comments})
            st.session_state["mvp_feedback_items"] = items
            st.success("Thanks — your feedback was saved for this session.")
    if st.session_state.get("mvp_feedback_items"):
        st.dataframe(st.session_state["mvp_feedback_items"], use_container_width=True)

st.divider()
st.caption("Privacy: do not enter sensitive personal information. This prototype does not connect to Urban Company accounts or perform bookings.")
