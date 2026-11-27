import os
from typing import List
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

load_dotenv()
client = genai.Client()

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

# Instant default plan so the UI opens in < 1 second without waiting
def get_instant_default_plan() -> SmogActionPlan:
    return SmogActionPlan(
        risk_summary="Severe winter thermal inversions in Lucknow (AQI 365) are trapping toxic PM2.5 near ground level, posing acute respiratory stress to children and elderly grandparents. Following this tailored low-cost protocol immediately cuts household particulate inhalation by over two-thirds.",
        cigarette_equivalent=14.3,
        estimated_pm25_reduction_pct=72,
        weekly_co2_saved_kg=14.8,
        daily_routine=[
            ActionItem(
                title="Delay Morning Outdoor Activity Past 10:30 AM",
                description="Shift morning walks and school drop-off wait times indoors until solar warming breaks the shallow winter inversion layer.",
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
                title="Zero-Idling School & Traffic Protocol",
                description="Switch off your car/auto engine at red lights >15 seconds and outside school gates while waiting.",
                timing_or_cost="Daily Commute (Saves ₹450/week fuel)",
                direct_impact_metric="Eliminates 2.8 kg CO2 & localized NOx spikes/week",
                why_it_works="Idling engines burn fuel incompletely at low temperatures, emitting concentrated ultrafine particles right at breathing height."
            )
        ],
        indoor_air_hacks=[
            ActionItem(
                title="DIY Corsi-Rosenthal Box Fan Filter",
                description="Tape a MERV-13 / HEPA pleated filter sheet to the intake of a standard ₹1,500 pedestal or box fan in the kids' & grandparents' room.",
                timing_or_cost="₹1,800 one-time DIY build",
                direct_impact_metric="Reduces bedroom PM2.5 by up to 65% in 45 mins",
                why_it_works="High-volume airflow through pleated media captures fine combustion particles at a fraction of commercial purifier cost."
            ),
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
                description="Pool school runs with one neighboring family or shift two solo car commutes per week to Lucknow Metro / e-rickshaw.",
                timing_or_cost="2 days/week (Saves ₹600/week)",
                direct_impact_metric="Saves 9.4 kg CO2 & 18g tailpipe PM/week",
                why_it_works="Removing cold-start urban car trips directly cuts primary exhaust particulates and road dust resuspension."
            ),
            ActionItem(
                title="High-Heat Exhaust + Lid-On Induction Cooking",
                description="Always run the kitchen chimney/exhaust on high during tadka/frying and keep lids on pots to reduce cooking time.",
                timing_or_cost="Every meal (Saves 15% LPG)",
                direct_impact_metric="Cuts indoor kitchen PM2.5 spikes by 70%",
                why_it_works="Cooking oils and gas combustion generate indoor PM2.5 levels exceeding 500 µg/m³ if not vented immediately."
            ),
            ActionItem(
                title="Compost Dry Garden Leaves Instead of Burning",
                description="Bag fallen winter leaves for society composting bins instead of allowing evening leaf-burning piles.",
                timing_or_cost="Evening / Weekly (Free)",
                direct_impact_metric="Prevents 2.6 kg CO2 & toxic dioxin smoke/week",
                why_it_works="Smoldering damp winter leaves produce 10x more fine particulate smoke per kg than dry combustion."
            )
        ],
        community_action="Organize a 'No-Idling & Zero Leaf-Burning' pledge with your RWA/apartment security guards—stopping gate leaf fires and delivery-van idling cuts hyper-local neighborhood PM2.5 by up to 30%."
    )

def generate_smog_plan(
    city: str,
    aqi: int,
    household_profile: str,
    commute_mode: str,
    has_purifier: str,
    budget_level: str
) -> SmogActionPlan:
    
    prompt = f"""
    You are AeroAura, an expert environmental health scientist and hyper-local urban sustainability advisor.
    Generate a personalized winter smog survival and low-emission action plan for this household:
    
    - Location: {city}
    - Current AQI: {aqi}
    - Household Profile: {household_profile}
    - Primary Commute Mode: {commute_mode}
    - Air Purifier Access: {has_purifier}
    - Budget Preference: {budget_level}
    
    Rules:
    1. Account for winter meteorology (morning/late-night thermal inversion trapping pollutants, afternoon mixing window).
    2. Tailor recommendations strictly to their equipment and budget.
    3. Quantify EVERY single action with realistic, scientifically grounded impact numbers (PM2.5 % drop, CO2 kg saved).
    4. Keep tone supportive, empowering, and crystal clear.
    """

    candidate_models = ["gemini-3.8-flash", "gemini-3.8-flash-lite"]
    last_error = None

    for model_name in candidate_models:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=SmogActionPlan,
                    temperature=0.3,
                ),
            )
            return SmogActionPlan.model_validate_json(response.text)
        except Exception as e:
            last_error = e
            continue

    raise RuntimeError(f"API busy ({last_error})")