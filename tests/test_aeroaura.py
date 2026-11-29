from ai_engine import SmogActionPlan, get_instant_default_plan, generate_smog_plan
from pdf_generator import build_family_pdf


def test_default_plan_schema_and_customization():
    plan = get_instant_default_plan(
        city="Delhi",
        aqi=410,
        household_profile="Household with asthma / respiratory sensitivity",
        commute_mode="Two-wheeler (Scooter / Bike)",
        has_purifier="1 HEPA air purifier (Bedroom only)",
        budget_level="Low-cost / DIY friendly",
    )
    assert isinstance(plan, SmogActionPlan)
    assert "Delhi" in plan.risk_summary
    assert len(plan.daily_routine) == 3
    assert len(plan.indoor_air_hacks) == 3
    assert len(plan.sustainable_swaps) == 3
    assert plan.estimated_pm25_reduction_pct > 0
    assert plan.weekly_co2_saved_kg > 0


def test_generate_smog_plan_fallback_without_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setattr("ai_engine._get_api_key", lambda: "")

    plan, status = generate_smog_plan(
        city="Lucknow",
        aqi=320,
        household_profile="Family with school kids & elderly grandparents",
        commute_mode="Petrol/Diesel Car & Auto-rickshaw",
        has_purifier="No air purifier (Budget DIY only)",
        budget_level="Low-cost / DIY friendly",
    )
    assert isinstance(plan, SmogActionPlan)
    assert isinstance(status, str) and len(status) > 0


def test_pdf_export_generates_valid_bytes():
    plan = get_instant_default_plan()
    pdf_bytes = build_family_pdf(
        city="Lucknow",
        aqi=365,
        status_label="Severe / Hazardous",
        household_profile="Family with school kids & elderly grandparents",
        commute_mode="Petrol/Diesel Car & Auto-rickshaw",
        has_purifier="No air purifier (Budget DIY only)",
        budget_level="Low-cost / DIY friendly",
        plan=plan,
    )
    assert isinstance(pdf_bytes, bytes)
    assert pdf_bytes.startswith(b"%PDF")