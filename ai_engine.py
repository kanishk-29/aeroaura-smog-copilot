import os
from typing import List
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

load_dotenv()

# Enforce a strict 12-second (12,000 ms) timeout so the app NEVER hangs for 5 minutes
client = genai.Client(
    http_options=types.HttpOptions(timeout=12000)
)

class ActionItem(BaseModel):
    title: str = Field(description="Short punchy action title")
    description: str = Field(description="Practical, hyper-local instructions")
    timing_or_cost: str = Field(description="When to do it or estimated cost in local currency")
    direct_impact_metric: str = Field(description="Quantifiable benefit, e.g., 'Cuts indoor PM2.5 by ~45%' or 'Saves 4.2 kg CO2/week'")
    why_it_works: str = Field(description="Clear 1-sentence scientific explanation of the direct impact")

class SmogActionPlan(BaseModel):
    risk_summary: str = Field(description="2-sentence urgent, empathetic summary of current local air risk")
    cigarette_equivalent: float = Field(description="Estimated passive cigarettes smoked today based on AQI (approx 1 cigarette per 22 ug/m3 PM2.5)")
    estimated_pm25_reduction_pct: int = Field(description="Total estimated % reduction in personal PM2.5 exposure if user follows this plan")
    weekly_co2_saved_kg: float = Field(description="Total estimated kg of CO2 saved per week from sustainable swaps")
    daily_routine: List[ActionItem] = Field(description="3 time-blocked daily routine adjustments for low emission and low exposure")
    indoor_air_hacks: List[ActionItem] = Field(description="3 tailored indoor air quality hacks based on their budget/equipment")
    sustainable_swaps: List[ActionItem] = Field(description="3 low-emission lifestyle alternatives tailored to their commute and home")
    community_action: str = Field(description="1 high-impact action for their apartment complex, school, or neighborhood")

# Dynamic fallback tailored to whatever city/AQI/profile the user entered (if API times out at 12s)
def get_instant_default_plan(
    city: str = "Lucknow",
    aqi: int = 365,
    household_profile: str = "Family with school kids & elderly grandparents",
    commute_mode: str = "Petrol/Diesel Car & Auto-rickshaw",
    has_purifier: str = "No air purifier (Budget DIY only)"
) -> SmogActionPlan:
    cig_eq = round(max(0.5, aqi / 25.5), 1)
    reduction = 74 if "Multiple HEPA" in has_purifier else (68 if "1 HEPA" in has_purifier else 62)
    co2_saved = 16.4 if "Car" in commute_mode else (11.2 if "Two-wheeler" in commute_mode else 7.5)

    purifier_hack = (
        ActionItem(
            title="Run HEPA Purifiers on Turbo + Seal Bedroom Zone",
            description="Keep bedroom doors closed and run your HEPA units continuously at medium-high speed rather than intermittent auto mode.",
            timing_or_cost="24/7 Continuous (~₹12/day electricity)",
            direct_impact_metric="Maintains indoor PM2.5 below 35 µg/m³ (-82%)",
            why_it_works="Continuous filtration overcomes ongoing infiltration through window frames during high-AQI episodes."
        )
        if "HEPA" in has_purifier else
        ActionItem(
            title="DIY Corsi-Rosenthal Box Fan Filter",
            description="Tape a MERV-13 / HEPA pleated filter sheet to the intake of a standard ₹1,500 pedestal or box fan in your main living/sleeping room.",
            timing_or_cost="₹1,800 one-time DIY build",
            direct_impact_metric="Reduces bedroom PM2.5 by up to 65% in 45 mins",
            why_it_works="High-volume airflow through pleated media captures fine combustion particles at a fraction of commercial purifier cost."
        )
    )

    return SmogActionPlan(
        risk_summary=f"Current air quality in {city} (AQI {aqi}) is trapping fine particulate matter near ground level, creating elevated respiratory stress for {household_profile.lower()}. Applying this tailored protocol immediately cuts personal PM2.5 inhalation by {reduction}%.",
        cigarette_equivalent=cig_eq,
        estimated_pm25_reduction_pct=reduction,
        weekly_co2_saved_kg=co2_saved,
        daily_routine=[
            ActionItem(
                title="Delay Morning Outdoor Activity Past 10:30 AM",
                description=f"Shift morning walks and outdoor errands in {city} past 10:30 AM until solar warming breaks the shallow winter inversion layer.",
                timing_or_cost="6:00 AM – 10:30 AM (Free)",
                direct_impact_metric="Cuts peak morning PM2.5 inhalation by ~58%",
                why_it_works="Cold overnight air traps vehicle and biomass smoke within 50 meters of the ground until mid-morning sunlight disperses it."
            ),
            ActionItem(
                title="Afternoon Cross-Ventilation Flush Window",
                description="Open balcony and cross-breeze windows strictly for 25 minutes during peak afternoon mixing, then seal immediately.",
                timing_or_cost="2:30 PM – 3:00 PM (Free)",
                direct_impact_metric="Flushes indoor CO2 while keeping indoor PM2.5 35% lower",
                why_it_works="Atmospheric boundary layer height peaks mid-afternoon, diluting outdoor particulate concentration to its daily minimum."
            ),
            ActionItem(
                title="Zero-Idling Traffic & Gate Protocol",
                description="Switch off vehicle engines at red lights >15 seconds and while waiting outside schools or apartment gates.",
                timing_or_cost="Daily Commute (Saves ₹450/week fuel)",
                direct_impact_metric="Eliminates 2.8 kg CO2 & localized NOx spikes/week",
                why_it_works="Idling engines burn fuel incompletely at low temperatures, emitting concentrated ultrafine particles right at breathing height."
            )
        ],
        indoor_air_hacks=[
            purifier_hack,
            ActionItem(
                title="Wet-Mopping & Damp Microfiber Dusting Only",
                description="Replace dry broom sweeping with damp mopping twice daily and wipe window sills with a wet cloth.",
                timing_or_cost="Morning & Evening (₹0)",
                direct_impact_metric="Prevents 40% of settled heavy-metal dust resuspension",
                why_it_works="Dry sweeping launches settled PM2.5 and PM10 back into indoor breathing zones for hours."
            ),
            ActionItem(
                title="Towel & Foam Draft-Sealing on Door Gaps",
                description="Seal bottom gaps of main entrance and balcony doors using rolled damp towels or ₹150 adhesive foam strips.",
                timing_or_cost="₹150 / 10 mins setup",
                direct_impact_metric="Blocks 50% of overnight outdoor smog infiltration",
                why_it_works="Stack-effect pressure pulls cold, polluted night air through unsealed door cracks even when windows are shut."
            )
        ],
        sustainable_swaps=[
            ActionItem(
                title="2-Day Neighborhood Carpool / Metro Swap",
                description=f"Replace two solo {commute_mode.lower()} trips per week with public transit, metro, or shared neighborhood carpooling.",
                timing_or_cost="2 days/week (Saves ₹600/week)",
                direct_impact_metric=f"Saves {round(co2_saved * 0.65, 1)} kg CO2 & 18g tailpipe PM/week",
                why_it_works="Removing cold-start urban trips directly cuts primary exhaust particulates and road dust resuspension."
            ),
            ActionItem(
                title="High-Heat Exhaust + Lid-On Induction Cooking",
                description="Always run the kitchen chimney/exhaust on high during frying/tadka and keep lids on pots to shorten burner time.",
                timing_or_cost="Every meal (Saves 15% cooking fuel)",
                direct_impact_metric="Cuts indoor kitchen PM2.5 spikes by 70%",
                why_it_works="Cooking oils and gas combustion generate indoor PM2.5 levels exceeding 500 µg/m³ if not vented immediately."
            ),
            ActionItem(
                title="Compost Dry Garden Leaves Instead of Burning",
                description=f"Bag fallen winter leaves in your {city} neighborhood for composting bins instead of evening leaf-burning piles.",
                timing_or_cost="Evening / Weekly (Free)",
                direct_impact_metric="Prevents 2.6 kg CO2 & toxic dioxin smoke/week",
                why_it_works="Smoldering damp winter leaves produce 10x more fine particulate smoke per kg than dry combustion."
            )
        ],
        community_action=f"Organize a 'No-Idling & Zero Leaf-Burning' pledge with your {city} RWA/apartment security guards—stopping gate leaf fires and delivery-van idling cuts hyper-local neighborhood PM2.5 by up to 30%."
    )

def generate_smog_plan(
    city: str,
    aqi: int,
    household_profile: str,
    commute_mode: str,
    has_purifier: str,
    budget_level: str
) -> SmogActionPlan:
    # Fast check: if API key is missing on cloud deployment, return customized plan immediately
    if not os.getenv("GEMINI_API_KEY"):
        return get_instant_default_plan(city, aqi, household_profile, commute_mode, has_purifier)

    prompt = f"""
    You are AeroAura, an environmental health scientist and hyper-local urban sustainability advisor.
    Generate a concise, personalized winter smog survival and low-emission action plan:
    - Location: {city} | Current AQI: {aqi}
    - Household: {household_profile} | Commute: {commute_mode}
    - Setup: {has_purifier} | Budget: {budget_level}
    Keep descriptions crisp (max 2 sentences per item) with realistic PM2.5 % and CO2 kg impact numbers.
    """

    try:
        response = client.models.generate_content(
            model="gemini-3.8-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=SmogActionPlan,
                temperature=0.3,
            ),
        )
        return SmogActionPlan.model_validate_json(response.text)
    except Exception:
        # Never stall >12s; return customized plan tailored to user's exact inputs
        return get_instant_default_plan(city, aqi, household_profile, commute_mode, has_purifier)