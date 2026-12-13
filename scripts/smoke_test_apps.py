"""Lightweight smoke tests for both Streamlit apps.

These are functional checks, not user research. They run the real Streamlit
scripts through Streamlit's AppTest harness. The MVP is forced into its
rule-based fallback so the result is deterministic and does not spend API
tokens.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from streamlit.testing.v1 import AppTest  # noqa: E402


def page_text(at: AppTest) -> str:
    chunks = []
    for name in ("markdown", "subheader", "title", "caption", "text", "info", "warning", "success", "error"):
        for element in getattr(at, name, []) or []:
            value = getattr(element, "value", "")
            if value:
                chunks.append(str(value))
    return "\n".join(chunks)


def test_discovery_pages() -> int:
    pages = [
        "Executive Overview",
        "Customer Feedback Explorer",
        "Theme Analysis",
        "AI Insight Explorer",
        "Semantic Research Assistant",
        "Opportunity Prioritisation",
        "AI Evidence Log",
        "Business KPI Decomposition",
        "Primary Research Integration",
        "Problem Definition Workspace",
        "Delivery Workspace",
    ]
    at = AppTest.from_file(str(ROOT / "app/streamlit_app.py"), default_timeout=180)
    at.run()
    if at.exception:
        print("Discovery app failed on initial load:", [str(e) for e in at.exception])
        return 1
    failures = 0
    for page in pages:
        at.sidebar.radio[0].set_value(page).run()
        if at.exception:
            print(f"FAIL discovery page: {page}")
            for exc in at.exception:
                print("  ", str(exc)[:500])
            failures += 1
        else:
            print(f"PASS discovery page: {page}")
    return failures


def run_mvp_case(city: str, service: str, when: str, issue: str) -> tuple[int, str]:
    os.environ["GROQ_API_KEY"] = ""  # deterministic rule-based fallback
    at = AppTest.from_file(str(ROOT / "app/mvp_app.py"), default_timeout=180)
    at.run()
    if at.exception:
        return 1, f"initial load exception: {at.exception}"
    inputs = at.text_input
    if len(inputs) >= 3:
        inputs[0].set_value(city)
        inputs[1].set_value(service)
        inputs[2].set_value(when)
    if at.text_area:
        at.text_area[0].set_value(issue)
    if at.checkbox:
        at.checkbox[0].check()
    plan_buttons = [b for b in at.button if "Get my plan" in str(getattr(b, "label", ""))]
    if not plan_buttons:
        return 1, "Get my plan button not found"
    plan_buttons[0].click().run()
    if at.exception:
        return 1, f"plan exception: {at.exception}"
    return 0, page_text(at)


def test_mvp_scenarios() -> int:
    cases = [
        ("Pune", "AC servicing", "September 2026", "AC is cooling but making a rattling noise"),
        ("Bengaluru", "Deep cleaning", "October 2026", "Nothing right now"),
        ("Delhi", "Plumbing", "November 2026", "Water leaking near the electrical socket in the kitchen"),
        ("", "", "", "Something feels off"),
    ]
    failures = 0
    for index, (city, service, when, issue) in enumerate(cases, start=1):
        code, text = run_mvp_case(city, service, when, issue)
        if code:
            print(f"FAIL MVP case {index}: {text}")
            failures += 1
            continue
        print(f"PASS MVP case {index}: {issue[:60]}")
        lower = text.lower()
        if index == 2 and not ("no new service" in lower or "no immediate" in lower or "no service" in lower):
            print("  warning: restraint language not found")
        if index == 3 and not ("electric" in lower or "safety" in lower or "urgent" in lower):
            print("  warning: safety language not found")
        if index == 4 and not ("clarif" in lower or "too general" in lower or "more detail" in lower):
            print("  warning: abstention/clarifying language not found")
    return failures


def main() -> None:
    failures = test_discovery_pages()
    failures += test_mvp_scenarios()
    print(f"\nSmoke test failures: {failures}")
    raise SystemExit(1 if failures else 0)


if __name__ == "__main__":
    main()
