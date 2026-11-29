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
    title: str = Field(description="Short punchy action title")
    description: str = Field(description="Practical, hyper-local instructions")
    timing_or_cost: str = Field(description="When to do it or estimated cost in local currency")
    direct_impact_metric: str = Field(
        description="Quantifiable benefit, e.g., 'Cuts indoor PM2.5 by ~45%' or 'Saves 4.2 kg CO2/week'"
    )
    why_it_works: str = Field(description="Clear 1-sentence scientific explanation of the direct impact")


class SmogActionPlan(BaseModel):
    risk_summary: str = Field(description="2-sentence urgent, empathetic summary of current local air risk")
    cigarette_equivalent: float = Field(
        description="Estimated passive cigarettes smoked today based on AQI (approx 1 cigarette per 22 ug/m3 PM2.5)"
    )
    estimated_pm25_reduction_pct: int = Field(
        description="Total estimated % reduction in personal PM2.5 exposure if user follows this plan"
    )
    weekly_co2_saved_kg: float = Field(
        description="Total estimated kg of CO2 saved per week from sustainable swaps"
    )
    daily_routine: List[ActionItem] = Field(
        description="3 time-blocked daily routine adjustments for low emission and low exposure"
    )
    indoor_air_hacks: List[ActionItem] = Field(
        description="3 tailored indoor air quality hacks based on their budget/equipment"
    )
    sustainable_swaps: List[ActionItem] = Field(
        description="3 low-emission lifestyle alternatives tailored to their commute and home"
    )
    community_action: str = Field(
        description="1 high-impact action for their apartment complex, school, or neighborhood"
    )


def get_instant_default_plan(
    city: str = "Lucknow",
    aqi: int = 365,
    household_profile: str = "Family with school kids & elderly grandparents",
    commute_mode: str = "Petrol/Diesel Car & Auto-rickshaw",
    has_purifier: str = "No air purifier (Budget DIY only)",
) -> SmogActionPlan:
    cig_eq = round(max(0.4, aqi / 25.5), 1)
    reduction = 76 if "Multiple HEPA" in has_purifier else (68 if "1 HEPA" in has_purifier else 61)
    co2_saved = (
        16.4
        if "Car" in commute_mode
        else (11.2 if "Two-wheeler" in commute_mode else (8.4 if "Transit" in commute_mode else 5.2))
    )

    if aqi >= 250:
        routine_1 = ActionItem(
            title=f"Lockdown Morning Inversion Window in {city}",
            description=f"Keep all outdoor walks, school runs, and balcony time strictly indoors before 10:45 AM while AQI is {aqi}.",
            timing_or_cost="6:00 AM - 10:45 AM (Free)",
            direct_impact_metric="Cuts peak morning PM2.5 inhalation by ~62%",
            why_it_works="Severe winter temperature inversions trap dense ground-level exhaust within breathing height until late-morning sun warms the surface.",
        )
    elif aqi >= 120:
        routine_1 = ActionItem(
            title=f"Shift Outdoor Exercise to Mid-Afternoon in {city}",
            description=f"Move jogging, cycling, or park visits from 7 AM to 3:00 PM when {city}'s AQI ({aqi}) dips to its daily low.",
            timing_or_cost="2:30 PM - 4:15 PM (Free)",
            direct_impact_metric="Lowers exercise lung particulate dose by ~44%",
            why_it_works="Deep aerobic breathing draws higher PM2.5 deep into alveoli; afternoon thermal mixing disperses ground pollutants.",
        )
    else:
        routine_1 = ActionItem(
            title=f"Maintain Clean-Air Morning Routine in {city}",
            description=f"Ambient AQI ({aqi}) is safe for morning outdoor activity; prioritize tree-lined routes away from main arterial traffic.",
            timing_or_cost="7:00 AM - 9:30 AM (Free)",
            direct_impact_metric="Reduces roadside black-carbon exposure by ~30%",
            why_it_works="Even on cleaner days, busy intersections have higher ultrafine tailpipe emissions than residential lanes.",
        )

    if "Multiple HEPA" in has_purifier:
        iaq_1 = ActionItem(
            title="Positive-Pressure Bedroom & Living Zone Sealing",
            description="Run HEPA units continuously on Medium-High with bedroom doors closed to maintain positive clean-air pressure.",
            timing_or_cost="24/7 Continuous (~Rs 18/day power)",
            direct_impact_metric="Maintains indoor PM2.5 below 25 ug/m3 (-84%)",
            why_it_works="Continuous CADR filtration outpaces outdoor smog seeping through window frames.",
        )
    elif "1 HEPA" in has_purifier:
        iaq_1 = ActionItem(
            title="Portable Clean-Air Sanctuary Room Rotation",
            description="Keep your single HEPA purifier in the living room by day and move it to the bedroom 45 mins before sleep with doors shut.",
            timing_or_cost="Day/Night Rotation (Rs 0 extra)",
            direct_impact_metric="Cuts 16-hour daily PM2.5 exposure by ~68%",
            why_it_works="Concentrating one purifier's airflow in an occupied, closed room maximizes air changes per hour.",
        )
    else:
        iaq_1 = ActionItem(
            title="DIY Corsi-Rosenthal Box Fan Filter Build",
            description="Attach a MERV-13 or HEPA pleated filter sheet to a pedestal or box fan in your main sleeping room.",
            timing_or_cost="Rs 1,800 one-time DIY build",
            direct_impact_metric="Reduces indoor PM2.5 by up to 65% in 45 mins",
            why_it_works="High-volume fan airflow through pleated filter media captures fine combustion particles at a fraction of commercial purifier cost.",
        )

    if "Car" in commute_mode:
        swap_1 = ActionItem(
            title=f"2-Day {city} Metro / Carpool Commute Shift",
            description="Replace two solo car commutes each week with Metro/bus or carpool with a neighbor on the same route.",
            timing_or_cost="2 days/week (Saves Rs 650/week fuel)",
            direct_impact_metric="Saves 10.6 kg CO2 & 22g tailpipe PM/week",
            why_it_works="Eliminating cold-start urban car trips directly cuts primary exhaust particulates and road dust.",
        )
    elif "Two-wheeler" in commute_mode:
        swap_1 = ActionItem(
            title="N95 Under-Helmet Seal + Transit Swap",
            description="Wear a snug N95 mask under your helmet on high-traffic corridors and shift 2 weekly trips to public transit.",
            timing_or_cost="Rs 150 mask + 2 transit days/week",
            direct_impact_metric="Blocks 95% inhaled PM2.5 + saves 6.8 kg CO2/week",
            why_it_works="Two-wheeler riders travel directly in vehicle exhaust plumes at higher concentration than enclosed cabins.",
        )
    elif "Transit" in commute_mode:
        swap_1 = ActionItem(
            title="E-Rickshaw Last-Mile + Off-Peak Boarding",
            description="Use electric e-rickshaws instead of diesel autos for last-mile station legs and wear an N95 on busy platforms.",
            timing_or_cost="Daily Commute (Rs 0 extra)",
            direct_impact_metric="Cuts transit PM2.5 dose by 75% + saves 4.5 kg CO2/week",
            why_it_works="Zero-tailpipe electric last-mile feeders eliminate localized diesel soot in narrow neighborhood lanes.",
        )
    else:
        swap_1 = ActionItem(
            title="Batch Grocery & Parcel Deliveries",
            description="Consolidate online orders into one weekly delivery slot to cut neighborhood delivery-van trips.",
            timing_or_cost="Weekly Batching (Saves delivery fees)",
            direct_impact_metric="Cuts hyper-local van emissions by 3.4 kg CO2/week",
            why_it_works="Fewer stop-and-go delivery vehicles in residential lanes reduces street-level NOx and PM2.5.",
        )

    return SmogActionPlan(
        risk_summary=f"In {city} at AQI {aqi}, ambient particulate concentration poses {'severe' if aqi >= 250 else 'notable'} respiratory load for {household_profile.lower()}. Following this customized protocol cuts personal PM2.5 inhalation by {reduction}% and saves {co2_saved} kg CO2 weekly.",
        cigarette_equivalent=cig_eq,
        estimated_pm25_reduction_pct=reduction,
        weekly_co2_saved_kg=co2_saved,
        daily_routine=[
            routine_1,
            ActionItem(
                title="25-Minute Afternoon Cross-Ventilation Flush",
                description="Open opposite windows strictly between 2:30 PM and 3:00 PM to flush indoor CO2, then seal immediately.",
                timing_or_cost="2:30 PM - 3:00 PM (Free)",
                direct_impact_metric="Flushes stale indoor air while keeping PM2.5 35% lower",
                why_it_works="Afternoon solar heating lifts the atmospheric boundary layer, diluting outdoor smog to its daily minimum.",
            ),
            ActionItem(
                title="Saline Nasal Rinse & Evening Warm Steam",
                description="Do a 2-minute isotonic saline nasal rinse after returning indoors to clear trapped particulate matter from nasal cilia.",
                timing_or_cost="Evening / Post-Commute (Rs 20)",
                direct_impact_metric="Clears ~50% of upper-airway trapped PM10/PM2.5",
                why_it_works="Restores mucociliary clearance before ultrafine particles trigger overnight airway inflammation.",
            ),
        ],
        indoor_air_hacks=[
            iaq_1,
            ActionItem(
                title="Wet-Mopping & Damp Microfiber Dusting Only",
                description="Replace dry broom sweeping with damp mopping twice daily and wipe window sills with a wet cloth.",
                timing_or_cost="Morning & Evening (Rs 0)",
                direct_impact_metric="Prevents 40% of settled heavy-metal dust resuspension",
                why_it_works="Dry sweeping launches settled PM2.5 and PM10 back into indoor breathing zones for hours.",
            ),
            ActionItem(
                title="Door Bottom Draft-Sealing Strips",
                description="Seal bottom gaps of main entrance and balcony doors using rolled damp towels or Rs 150 adhesive foam strips.",
                timing_or_cost="Rs 150 / 10 mins setup",
                direct_impact_metric="Blocks 50% of overnight outdoor smog infiltration",
                why_it_works="Stack-effect pressure pulls cold, polluted night air through unsealed door cracks even when windows are shut.",
            ),
        ],
        sustainable_swaps=[
            swap_1,
            ActionItem(
                title="High-Heat Kitchen Exhaust + Lid-On Cooking",
                description="Run kitchen chimney/exhaust on high during frying/tadka and keep lids on pots to shorten burner time.",
                timing_or_cost="Every meal (Saves 15% cooking fuel)",
                direct_impact_metric="Cuts indoor kitchen PM2.5 spikes by 70%",
                why_it_works="Cooking oils and gas combustion generate high indoor PM2.5 spikes if not vented immediately.",
            ),
            ActionItem(
                title="Zero Leaf-Burning & Society Composting",
                description=f"Bag fallen winter leaves in your {city} complex for composting instead of evening leaf-burning piles.",
                timing_or_cost="Evening / Weekly (Free)",
                direct_impact_metric="Prevents 2.6 kg CO2 & toxic dioxin smoke/week",
                why_it_works="Smoldering damp winter leaves produce heavy fine particulate smoke compared to clean composting.",
            ),
        ],
        community_action=f"Launch a No-Idling and Zero Leaf-Burning rule with your {city} RWA/apartment security; stopping gate leaf fires and delivery-van idling cuts hyper-local neighborhood PM2.5 by up to 30%.",
    )


def generate_smog_plan(
    city: str,
    aqi: int,
    household_profile: str,
    commute_mode: str,
    has_purifier: str,
    budget_level: str,
) -> Tuple[SmogActionPlan, str]:
    api_key = _get_api_key()
    if not api_key:
        return (
            get_instant_default_plan(city, aqi, household_profile, commute_mode, has_purifier),
            "Smart Local Engine (Missing GEMINI_API_KEY)",
        )

    # 45-second timeout fits your 30-50s window while preventing multi-minute hangs
    client = genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(timeout=45000),
    )

    prompt = f"""
    You are AeroAura, an environmental health scientist and hyper-local urban sustainability advisor.
    Create a deeply customized, specific winter smog survival & low-emission plan for:
    - City: {city}
    - Current AQI: {aqi}
    - Household: {household_profile}
    - Commute: {commute_mode}
    - Indoor Air Setup: {has_purifier}
    - Budget Tier: {budget_level}

    Make every single title and description explicitly tailored to {city}, AQI {aqi}, {household_profile}, {commute_mode}, {has_purifier}, and {budget_level}.
    Quantify realistic PM2.5 % reduction and CO2 kg saved for every item.
    """

    last_err = ""
    for model_name in ["gemini-3.8-flash"]:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=SmogActionPlan,
                    thinking_config=types.ThinkingConfig(thinking_level="LOW"),
                ),
            )
            return (
                SmogActionPlan.model_validate_json(response.text),
                f"Live Gemini AI ({model_name} • {city} AQI {aqi})",
            )
        except Exception as e:
            last_err = f"{type(e).__name__}: {str(e)[:100]}"

    return (
        get_instant_default_plan(city, aqi, household_profile, commute_mode, has_purifier),
        f"Smart Parametric Fallback ({last_err})",
    )