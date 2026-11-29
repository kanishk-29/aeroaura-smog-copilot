import os
from typing import List, Tuple
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

load_dotenv()


def _get_api_key() -> str:
    key = os.getenv("GEMINI_API_KEY", "")
    if not key:
        try:
            import streamlit as st

            key = str(st.secrets.get("GEMINI_API_KEY", ""))
        except Exception:
            key = ""
    return key.strip().strip('"').strip("'")


class ActionItem(BaseModel):
    title: str = Field(description="Short action title")
    description: str = Field(description="Clear practical instruction")
    timing_or_cost: str = Field(description="Timing window or estimated cost")
    direct_impact_metric: str = Field(description="Quantifiable PM2.5 or CO2 impact")
    why_it_works: str = Field(description="One-sentence scientific explanation")


class SmogActionPlan(BaseModel):
    risk_summary: str = Field(description="Two-sentence summary of local air quality risk")
    cigarette_equivalent: float = Field(description="Daily passive cigarette equivalent")
    estimated_pm25_reduction_pct: int = Field(description="Estimated personal PM2.5 reduction percentage")
    weekly_co2_saved_kg: float = Field(description="Estimated weekly CO2 savings in kg")
    daily_routine: List[ActionItem] = Field(description="Three daily routine actions")
    indoor_air_hacks: List[ActionItem] = Field(description="Three indoor air quality actions")
    sustainable_swaps: List[ActionItem] = Field(description="Three low-emission lifestyle swaps")
    community_action: str = Field(description="One neighborhood or building-level action")


def get_instant_default_plan(
    city: str = "Lucknow",
    aqi: int = 365,
    household_profile: str = "Family with school kids & elderly grandparents",
    commute_mode: str = "Petrol/Diesel Car & Auto-rickshaw",
    has_purifier: str = "No air purifier (Budget DIY only)",
    budget_level: str = "Low-cost / DIY friendly",
) -> SmogActionPlan:
    cig_eq = round(max(0.4, aqi / 25.0), 1)

    if "Multiple HEPA" in has_purifier:
        reduction = 76
        iaq_1 = ActionItem(
            title=f"Continuous Multi-Room HEPA Filtration in {city}",
            description="Run purifiers continuously on medium-high with bedroom doors closed while AQI stays elevated.",
            timing_or_cost="24/7 (Moderate power cost)",
            direct_impact_metric="Cuts indoor PM2.5 exposure by up to 82%",
            why_it_works="Steady filtration outpaces fine particles seeping through window and door gaps.",
        )
    elif "1 HEPA" in has_purifier:
        reduction = 68
        iaq_1 = ActionItem(
            title="Day-to-Night Single Purifier Zone Shift",
            description="Keep your purifier in the main living area by day and move it to the bedroom 45 minutes before sleep.",
            timing_or_cost="Daily rotation (Rs 0 extra)",
            direct_impact_metric="Reduces 16-hour indoor PM2.5 load by ~68%",
            why_it_works="Focusing clean airflow in one closed room raises air exchanges where you spend the most hours.",
        )
    else:
        reduction = 61
        iaq_1 = ActionItem(
            title="DIY Box-Fan Pleated Filter Setup",
            description="Secure a MERV-13 or HEPA pleated filter to a box or pedestal fan in your primary room.",
            timing_or_cost=f"One-time setup ({budget_level})",
            direct_impact_metric="Lowers room PM2.5 by ~60% within an hour",
            why_it_works="Pleated filter media traps fine combustion particles when air is pulled steadily across the surface.",
        )

    if "Car" in commute_mode:
        co2_saved = 16.2
        swap_1 = ActionItem(
            title=f"Two-Day {city} Carpool or Transit Swap",
            description="Replace two solo car trips each week with metro, bus, or shared rides on your regular corridor.",
            timing_or_cost="2 days/week (Saves fuel cost)",
            direct_impact_metric="Saves ~10.5 kg CO2/week",
            why_it_works="Fewer solo vehicle trips cut both tailpipe exhaust and road-dust resuspension.",
        )
    elif "Two-wheeler" in commute_mode:
        co2_saved = 11.0
        swap_1 = ActionItem(
            title="Snug N95 Mask + Off-Peak Two-Wheeler Trips",
            description="Wear a well-fitted N95 mask on traffic-heavy roads and combine errands into fewer trips.",
            timing_or_cost="Daily commute (Low cost)",
            direct_impact_metric="Cuts inhaled PM2.5 & saves ~6.5 kg CO2/week",
            why_it_works="Riders on open two-wheelers sit directly in vehicle exhaust plumes with no cabin shell.",
        )
    elif "Transit" in commute_mode:
        co2_saved = 8.4
        swap_1 = ActionItem(
            title="Clean Last-Mile Feeder & Off-Peak Travel",
            description="Use electric or walking last-mile links instead of diesel autos and travel outside peak rush hours when possible.",
            timing_or_cost="Daily commute (Rs 0 extra)",
            direct_impact_metric="Saves ~4.8 kg CO2/week",
            why_it_works="Reducing stop-and-go diesel idling lowers street-level nitrogen oxides and fine soot.",
        )
    else:
        co2_saved = 5.4
        swap_1 = ActionItem(
            title="Weekly Batching of Deliveries & Errands",
            description="Group online deliveries and local errands into one planned schedule instead of frequent single trips.",
            timing_or_cost="Weekly planning (Free)",
            direct_impact_metric="Saves ~3.2 kg CO2/week",
            why_it_works="Fewer delivery stop-starts in residential lanes reduce localized combustion emissions.",
        )

    if aqi >= 250:
        routine_1 = ActionItem(
            title=f"Avoid Early-Morning Smog Trap in {city}",
            description=f"Keep outdoor walks and school commutes indoors until mid-morning while {city} AQI is {aqi}.",
            timing_or_cost="Early morning (Free)",
            direct_impact_metric="Cuts morning PM2.5 intake by ~58%",
            why_it_works="Cool overnight air and weak mixing trap ground-level pollutants near the surface until daytime warming.",
        )
    elif aqi >= 100:
        routine_1 = ActionItem(
            title=f"Shift Outdoor Activity to Afternoon in {city}",
            description=f"Move brisk outdoor exercise to the afternoon when atmospheric mixing is stronger than early morning.",
            timing_or_cost="Afternoon window (Free)",
            direct_impact_metric="Reduces exertion particulate dose by ~40%",
            why_it_works="Faster breathing pulls more fine particles deep into the lungs when air is stagnant.",
        )
    else:
        routine_1 = ActionItem(
            title=f"Use Low-Traffic Green Routes in {city}",
            description=f"Enjoy outdoor time at AQI {aqi} along parks or quiet streets away from heavy arterial traffic.",
            timing_or_cost="Daytime (Free)",
            direct_impact_metric="Lowers traffic-smoke exposure by ~28%",
            why_it_works="Pollutant concentrations drop sharply within a short distance of busy roadways.",
        )

    severity_word = "high" if aqi >= 250 else ("moderate-to-high" if aqi >= 100 else "low-to-moderate")

    return SmogActionPlan(
        risk_summary=(
            f"In {city} at AQI {aqi}, air quality poses a {severity_word} exposure risk for {household_profile.lower()}. "
            f"Following this plan is estimated to cut personal PM2.5 exposure by {reduction}% and save {co2_saved} kg CO2 per week."
        ),
        cigarette_equivalent=cig_eq,
        estimated_pm25_reduction_pct=reduction,
        weekly_co2_saved_kg=co2_saved,
        daily_routine=[
            routine_1,
            ActionItem(
                title="Short Midday Cross-Ventilation Check",
                description="Ventilate rooms briefly only when outdoor air is cleaner than trapped indoor air, then close windows.",
                timing_or_cost="Mid-afternoon (Free)",
                direct_impact_metric="Balances indoor freshness and PM2.5 control",
                why_it_works="Brief targeted airing refreshes stale indoor air without letting prolonged smog build up.",
            ),
            ActionItem(
                title="Post-Outing Face & Nasal Care",
                description="Wash exposed skin and rinse nasal passages gently after returning from smoky or dusty streets.",
                timing_or_cost="After outdoor trips (Low cost)",
                direct_impact_metric="Removes surface dust and irritants early",
                why_it_works="Clearing settled particles limits ongoing irritation of nasal and upper-airway linings.",
            ),
        ],
        indoor_air_hacks=[
            iaq_1,
            ActionItem(
                title="Wet Mopping Instead of Dry Sweeping",
                description="Use a damp mop or cloth rather than a dry broom on floors and window ledges.",
                timing_or_cost="Daily (Free)",
                direct_impact_metric="Cuts indoor dust resuspension by ~40%",
                why_it_works="Dry sweeping lifts settled fine and coarse dust back into breathing height.",
            ),
            ActionItem(
                title="Seal Gaps Under Main & Balcony Doors",
                description="Place draft stoppers or rolled towels along door gaps facing corridors or outdoor air.",
                timing_or_cost=f"Quick home fix ({budget_level})",
                direct_impact_metric="Reduces draft-driven particle entry by ~45%",
                why_it_works="Pressure differences draw outside air through gaps even when windows are shut.",
            ),
        ],
        sustainable_swaps=[
            swap_1,
            ActionItem(
                title="Exhaust Hood + Covered Cooking",
                description="Turn on kitchen exhaust during cooking and keep pot lids on to cook faster with less fuel.",
                timing_or_cost="Every meal (Saves fuel)",
                direct_impact_metric="Cuts kitchen smoke spikes by up to 65%",
                why_it_works="High-heat cooking releases fine aerosols quickly if not captured at the source.",
            ),
            ActionItem(
                title="Zero Leaf or Waste Burning",
                description=f"Keep dry leaves and yard waste out of open fires in {city}; compost or use municipal collection instead.",
                timing_or_cost="Weekly (Free)",
                direct_impact_metric="Prevents ~2.5 kg CO2 & smoke/week",
                why_it_works="Smoldering yard fires release dense fine particles and irritating gases at neighborhood level.",
            ),
        ],
        community_action=(
            f"Coordinate with neighbors or building staff in {city} to stop idling vehicles at gates and prevent open leaf burning."
        ),
    )


def generate_smog_plan(
    city: str,
    aqi: int,
    household_profile: str,
    commute_mode: str,
    has_purifier: str,
    budget_level: str,
) -> Tuple[SmogActionPlan, str]:
    fallback = get_instant_default_plan(
        city=city,
        aqi=aqi,
        household_profile=household_profile,
        commute_mode=commute_mode,
        has_purifier=has_purifier,
        budget_level=budget_level,
    )

    api_key = _get_api_key()
    if not api_key:
        return fallback, "Smart Parametric Plan (No GEMINI_API_KEY configured)"

    client = genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(timeout=30000),
    )

    prompt = (
        f"Create a concise, practical smog protection and low-emission action plan for {city} (AQI {aqi}). "
        f"Household: {household_profile}. Commute: {commute_mode}. "
        f"Indoor setup: {has_purifier}. Budget: {budget_level}. "
        "Keep every description and why_it_works to one clear sentence."
    )

    last_reason = "Unavailable"
    for model_name in ["gemini-2.5-flash", "gemini-2.0-flash"]:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=SmogActionPlan,
                ),
            )
            parsed = SmogActionPlan.model_validate_json(response.text)
            return parsed, f"Live Gemini ({model_name} • {city} AQI {aqi})"
        except Exception as exc:
            last_reason = f"{type(exc).__name__}"

    return fallback, f"Smart Parametric Fallback ({last_reason})"