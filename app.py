import streamlit as st
import requests
import plotly.graph_objects as go
from google import genai
from google.genai import types
from dotenv import load_dotenv
from ai_engine import generate_smog_plan, get_instant_default_plan, _get_api_key, SmogActionPlan
from pdf_generator import build_family_pdf

load_dotenv()

st.set_page_config(
    page_title="AEROAURA | Urban Smog & Emission Intelligence",
    page_icon="🌬️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
    .stApp {
        background: radial-gradient(circle at 15% 10%, #111c35 0%, #070b14 65%, #04070d 100%);
        color: #f8fafc;
    }
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0b1224 0%, #070b14 100%) !important;
        border-right: 1px solid rgba(125, 211, 252, 0.28);
    }
    button:focus-visible, input:focus-visible, select:focus-visible, textarea:focus-visible {
        outline: 3px solid #38bdf8 !important;
        outline-offset: 2px !important;
    }
    .hero-container {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.16) 0%, rgba(56, 189, 248, 0.16) 55%, rgba(139, 92, 246, 0.14) 100%);
        border: 1px solid rgba(125, 211, 252, 0.42);
        border-radius: 18px;
        padding: 24px 30px;
        margin-bottom: 20px;
    }
    .brand-pill {
        background: rgba(16, 185, 129, 0.22);
        color: #6ee7b7;
        border: 1px solid rgba(110, 231, 183, 0.55);
        padding: 4px 14px;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 700;
        letter-spacing: 1.1px;
        text-transform: uppercase;
        display: inline-block;
        margin-bottom: 10px;
    }
    .hero-title {
        font-size: 2.2rem;
        font-weight: 800;
        margin: 0;
        color: #ffffff;
    }
    .hero-subtitle {
        color: #e2e8f0;
        font-size: 1rem;
        margin-top: 8px;
        margin-bottom: 0;
        line-height: 1.5;
    }
    .kpi-card {
        background: rgba(15, 23, 42, 0.85);
        border: 1px solid rgba(203, 213, 225, 0.25);
        border-radius: 16px;
        padding: 18px 20px;
    }
    .kpi-label {
        font-size: 0.8rem;
        color: #cbd5e1;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        font-weight: 700;
    }
    .kpi-value {
        font-size: 1.9rem;
        font-weight: 800;
        color: #ffffff;
        margin: 6px 0 4px 0;
    }
    .kpi-delta-good {
        font-size: 0.88rem;
        color: #6ee7b7;
        font-weight: 600;
    }
    .kpi-delta-warn {
        font-size: 0.88rem;
        color: #fda4af;
        font-weight: 600;
    }
    .action-card {
        background: rgba(15, 23, 42, 0.92);
        border: 1px solid rgba(125, 211, 252, 0.28);
        border-left: 5px solid #10b981;
        border-radius: 14px;
        padding: 18px 20px;
        margin-bottom: 12px;
    }
    .action-title {
        font-size: 1.14rem;
        font-weight: 700;
        color: #ffffff;
        margin: 0 0 8px 0;
    }
    .impact-badge {
        background: rgba(16, 185, 129, 0.22);
        color: #6ee7b7;
        border: 1px solid rgba(110, 231, 183, 0.5);
        padding: 4px 12px;
        border-radius: 999px;
        font-weight: 600;
        font-size: 0.84rem;
        display: inline-block;
        margin-bottom: 8px;
    }
    .timing-badge {
        background: rgba(56, 189, 248, 0.2);
        color: #7dd3fc;
        border: 1px solid rgba(125, 211, 252, 0.5);
        padding: 4px 12px;
        border-radius: 999px;
        font-weight: 600;
        font-size: 0.84rem;
        display: inline-block;
        margin-left: 6px;
        margin-bottom: 8px;
    }
    .science-box {
        background: rgba(30, 41, 59, 0.8);
        border-radius: 8px;
        padding: 10px 14px;
        font-size: 0.9rem;
        color: #f1f5f9;
        margin-top: 8px;
        line-height: 1.45;
    }
    .footer-credit {
        text-align: center;
        padding: 20px;
        margin-top: 32px;
        border-top: 1px solid rgba(125, 211, 252, 0.28);
        color: #cbd5e1;
        font-size: 0.96rem;
    }
</style>
""",
    unsafe_allow_html=True,
)


@st.cache_data(ttl=900)
def fetch_live_aqi(city_name: str):
    try:
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city_name}&count=1&language=en&format=json"
        geo_res = requests.get(geo_url, timeout=6).json()
        if not geo_res.get("results"):
            return None, None
        lat = geo_res["results"][0]["latitude"]
        lon = geo_res["results"][0]["longitude"]
        resolved_name = f"{geo_res['results'][0]['name']}, {geo_res['results'][0].get('country', '')}"

        aq_url = f"https://air-quality-api.open-meteo.com/v1/air-quality?latitude={lat}&longitude={lon}&current=us_aqi"
        aq_res = requests.get(aq_url, timeout=6).json()
        live_aqi = aq_res.get("current", {}).get("us_aqi")
        return int(live_aqi) if live_aqi is not None else None, resolved_name
    except Exception:
        return None, None


@st.cache_data(ttl=1800)
def cached_plan_generation(
    city: str,
    aqi: int,
    household_profile: str,
    commute_mode: str,
    has_purifier: str,
    budget_level: str,
):
    return generate_smog_plan(
        city=city,
        aqi=aqi,
        household_profile=household_profile,
        commute_mode=commute_mode,
        has_purifier=has_purifier,
        budget_level=budget_level,
    )


def get_aqi_status(aqi: int):
    if aqi <= 50:
        return "Good", "#10b981", "🟢"
    if aqi <= 100:
        return "Moderate", "#eab308", "🟡"
    if aqi <= 200:
        return "Unhealthy / Poor", "#f97316", "🟠"
    if aqi <= 300:
        return "Very Unhealthy", "#ef4444", "🔴"
    return "Severe / Hazardous", "#a855f7", "🟣"


def create_aqi_gauge(aqi: int):
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=aqi,
            number={"font": {"size": 36, "color": "#ffffff"}},
            title={"text": "Atmospheric Hazard Gauge (US AQI)", "font": {"size": 14, "color": "#e2e8f0"}},
            gauge={
                "axis": {"range": [0, 500], "tickwidth": 1, "tickcolor": "#cbd5e1"},
                "bar": {"color": "#38bdf8", "thickness": 0.28},
                "bgcolor": "rgba(15,23,42,0.5)",
                "steps": [
                    {"range": [0, 50], "color": "rgba(16, 185, 129, 0.35)"},
                    {"range": [50, 100], "color": "rgba(234, 179, 8, 0.35)"},
                    {"range": [100, 200], "color": "rgba(249, 115, 22, 0.35)"},
                    {"range": [200, 300], "color": "rgba(239, 68, 68, 0.35)"},
                    {"range": [300, 500], "color": "rgba(168, 85, 247, 0.45)"},
                ],
            },
        )
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=230,
        margin=dict(l=20, r=20, t=40, b=10),
    )
    return fig


def create_inversion_curve(aqi: int, reduction_pct: int):
    hours = ["6 AM", "8 AM", "10 AM", "12 PM", "2 PM", "4 PM", "6 PM", "8 PM", "10 PM"]
    multipliers = [1.15, 1.25, 1.05, 0.78, 0.68, 0.74, 0.98, 1.18, 1.22]
    unprotected_curve = [round(aqi * m) for m in multipliers]
    protected_factor = max(0.15, (100 - reduction_pct) / 100.0)
    protected_curve = [round(val * protected_factor) for val in unprotected_curve]

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=hours,
            y=unprotected_curve,
            mode="lines+markers",
            name="Unprotected Curve",
            line=dict(color="#fda4af", width=3),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=hours,
            y=protected_curve,
            mode="lines+markers",
            name="Protected Exposure",
            line=dict(color="#6ee7b7", width=3),
        )
    )
    fig.update_layout(
        title=dict(text="24-Hr Exposure & Inversion Curve", font=dict(size=14, color="#ffffff")),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(15,23,42,0.55)",
        font=dict(color="#e2e8f0", size=11),
        height=250,
        margin=dict(l=15, r=15, t=42, b=15),
    )
    return fig


def create_impact_donut(reduction_pct: int):
    iaq_share = round(reduction_pct * 0.44)
    routine_share = round(reduction_pct * 0.38)
    swap_share = max(1, reduction_pct - routine_share - iaq_share)
    remaining = max(5, 100 - reduction_pct)

    fig = go.Figure(
        data=[
            go.Pie(
                labels=["Indoor Hacks", "Daily Routine", "Clean Swaps", "Remaining Load"],
                values=[iaq_share, routine_share, swap_share, remaining],
                hole=0.58,
                marker=dict(colors=["#38bdf8", "#10b981", "#c084fc", "rgba(203,213,225,0.3)"]),
                textinfo="percent",
            )
        ]
    )
    fig.update_layout(
        title=dict(text="PM2.5 Reduction Breakdown", font=dict(size=14, color="#ffffff")),
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e2e8f0", size=11),
        height=250,
        margin=dict(l=10, r=10, t=42, b=10),
        showlegend=True,
    )
    return fig


with st.sidebar:
    st.markdown("## 🌬️ AEROAURA")
    st.markdown("Atmospheric Protection & Low-Emission Co-Pilot")
    st.divider()

    st.markdown("### 📍 1. Location & AQI")
    city_input = st.text_input("City or Neighborhood Name", value="Lucknow")

    if "aqi_val" not in st.session_state:
        st.session_state.aqi_val = 365

    if st.button("📡 Sync Live Sensor AQI", use_container_width=True):
        with st.spinner("Fetching live AQI..."):
            live_val, resolved = fetch_live_aqi(city_input)
            if live_val is not None:
                st.session_state.aqi_val = live_val
                st.success(f"Synced: {resolved} (AQI {live_val})")
            else:
                st.warning("Live feed unavailable; adjust the AQI slider below.")

    aqi_input = st.slider(
        "Current or Simulated AQI Level",
        min_value=20,
        max_value=500,
        value=st.session_state.aqi_val,
    )
    st.session_state.aqi_val = aqi_input

    st.markdown("### 🏡 2. Household & Commute")
    household_profile = st.selectbox(
        "Household Profile",
        [
            "Family with school kids & elderly grandparents",
            "Working professionals (2 adults)",
            "Student / Single resident",
            "Household with asthma / respiratory sensitivity",
        ],
    )

    commute_mode = st.selectbox(
        "Primary Commute Mode",
        [
            "Petrol/Diesel Car & Auto-rickshaw",
            "Two-wheeler (Scooter / Bike)",
            "Public Transit (Metro / Bus) + Walking",
            "Work / Study from Home",
        ],
    )

    has_purifier = st.selectbox(
        "Indoor Filtration Setup",
        [
            "No air purifier (Budget DIY only)",
            "1 HEPA air purifier (Bedroom only)",
            "Multiple HEPA air purifiers + sealed windows",
        ],
    )

    budget_level = st.radio(
        "Solution Budget Tier",
        ["Low-cost / DIY friendly", "Moderate investment", "Any effective solution"],
    )

    st.divider()
    generate_btn = st.button("⚡ Synthesize Custom AI Plan", type="primary", use_container_width=True)


status_label, status_hex, status_emoji = get_aqi_status(aqi_input)

st.markdown(
    f"""
<div class="hero-container" role="region" aria-label="AeroAura Overview Banner">
    <div class="brand-pill">AEROAURA • {city_input.upper()}</div>
    <h1 class="hero-title">Urban Smog Survival & Low-Emission Co-Pilot</h1>
    <p class="hero-subtitle">
        Hyper-local routines, indoor air steps, and emission impact estimates •
        Air Quality Level: <strong>{status_emoji} {status_label} (AQI {aqi_input})</strong>
    </p>
</div>
""",
    unsafe_allow_html=True,
)

if "current_plan" not in st.session_state or not isinstance(st.session_state.current_plan, SmogActionPlan):
    st.session_state.current_plan = get_instant_default_plan()
    st.session_state.plan_source = "Default Baseline (Lucknow • AQI 365)"

if generate_btn:
    with st.spinner("Generating plan for your inputs..."):
        plan_obj, source_label = cached_plan_generation(
            city=city_input,
            aqi=aqi_input,
            household_profile=household_profile,
            commute_mode=commute_mode,
            has_purifier=has_purifier,
            budget_level=budget_level,
        )
        st.session_state.current_plan = plan_obj
        st.session_state.plan_source = source_label

plan = st.session_state.current_plan
st.markdown(f"**Plan source:** `{st.session_state.get('plan_source', 'Ready')}`")

if aqi_input >= 300:
    st.error(f"**{status_label} Advisory:** {plan.risk_summary}")
elif aqi_input >= 150:
    st.warning(f"**{status_label} Alert:** {plan.risk_summary}")
else:
    st.info(f"**{status_label} Summary:** {plan.risk_summary}")

st.markdown("### Quantified Household Impact")
k1, k2, k3, k4 = st.columns(4)

with k1:
    st.markdown(
        f"""
    <div class="kpi-card" style="border-top: 4px solid {status_hex};">
        <div class="kpi-label">Ambient Air Index</div>
        <div class="kpi-value">{aqi_input} AQI</div>
        <div class="kpi-delta-warn">{status_emoji} Status: {status_label}</div>
    </div>
    """,
        unsafe_allow_html=True,
    )

with k2:
    st.markdown(
        f"""
    <div class="kpi-card" style="border-top: 4px solid #fda4af;">
        <div class="kpi-label">Daily Cigarette Equiv.</div>
        <div class="kpi-value">{plan.cigarette_equivalent} cigs</div>
        <div class="kpi-delta-warn">Unprotected estimate / day</div>
    </div>
    """,
        unsafe_allow_html=True,
    )

with k3:
    st.markdown(
        f"""
    <div class="kpi-card" style="border-top: 4px solid #6ee7b7;">
        <div class="kpi-label">PM2.5 Exposure Cut</div>
        <div class="kpi-value">-{plan.estimated_pm25_reduction_pct}%</div>
        <div class="kpi-delta-good">Estimated personal reduction</div>
    </div>
    """,
        unsafe_allow_html=True,
    )

with k4:
    st.markdown(
        f"""
    <div class="kpi-card" style="border-top: 4px solid #7dd3fc;">
        <div class="kpi-label">Weekly CO2 Saved</div>
        <div class="kpi-value">{plan.weekly_co2_saved_kg} kg</div>
        <div class="kpi-delta-good">~{round(plan.weekly_co2_saved_kg * 4.3, 1)} kg CO2 / month</div>
    </div>
    """,
        unsafe_allow_html=True,
    )

st.write("")
g1, g2, g3 = st.columns([0.9, 1.45, 1.05])
with g1:
    st.plotly_chart(create_aqi_gauge(aqi_input), use_container_width=True)
with g2:
    st.plotly_chart(create_inversion_curve(aqi_input, plan.estimated_pm25_reduction_pct), use_container_width=True)
with g3:
    st.plotly_chart(create_impact_donut(plan.estimated_pm25_reduction_pct), use_container_width=True)

st.success(
    f"**Community Action:** {plan.community_action}  \n"
    f"**50-Home Multiplier:** ~**{round(plan.weekly_co2_saved_kg * 50, 1)} kg CO2** saved per week across 50 households."
)

st.divider()


def render_action_cards(items, prefix_key, accent_color="#10b981"):
    for idx, item in enumerate(items):
        st.markdown(
            f"""
        <div class="action-card" style="border-left: 5px solid {accent_color};">
            <div class="action-title">{idx + 1}. {item.title}</div>
            <span class="impact-badge">{item.direct_impact_metric}</span>
            <span class="timing-badge">{item.timing_or_cost}</span>
            <p style="color:#f8fafc; margin-bottom:6px; line-height:1.5;">{item.description}</p>
            <div class="science-box"><strong>Why it works:</strong> {item.why_it_works}</div>
        </div>
        """,
            unsafe_allow_html=True,
        )
        st.checkbox(f"Completed today: {item.title}", key=f"{prefix_key}_{idx}")


st.markdown("### Tailored Action Plan")
tab1, tab2, tab3, tab4 = st.tabs(
    ["Daily Routine", "Indoor Air Hacks", "Sustainable Swaps", "Ask Co-Pilot"]
)

with tab1:
    st.markdown(f"Timed for **{city_input} (AQI {aqi_input} — {status_label})**.")
    render_action_cards(plan.daily_routine, "routine", "#10b981")

with tab2:
    st.markdown(f"Tailored to **{has_purifier}** and **{budget_level}**.")
    render_action_cards(plan.indoor_air_hacks, "iaq", "#38bdf8")

with tab3:
    st.markdown(f"Tailored to **{commute_mode}**.")
    render_action_cards(plan.sustainable_swaps, "swaps", "#c084fc")

with tab4:
    user_q = st.text_input(
        f"Ask AeroAura a question about air quality in {city_input} (AQI {aqi_input}):",
        key="custom_q",
    )
    if st.button("Ask AeroAura", key="ask_btn") and user_q:
        api_key = _get_api_key()
        if not api_key:
            st.info("Add GEMINI_API_KEY in Secrets to enable live Q&A answers.")
        else:
            with st.spinner("Generating answer..."):
                try:
                    q_client = genai.Client(
                        api_key=api_key,
                        http_options=types.HttpOptions(timeout=25000),
                    )
                    ans = q_client.models.generate_content(
                        model="gemini-2.5-flash",
                        contents=(
                            f"Context: City={city_input}, AQI={aqi_input}, Household={household_profile}, "
                            f"Setup={has_purifier}. Give a concise, practical answer to: {user_q}"
                        ),
                    )
                    st.markdown(ans.text)
                except Exception:
                    st.info("Live Q&A timed out; avoid outdoor heavy exertion during peak morning/evening smog.")

st.divider()
dl_col1, dl_col2 = st.columns([2, 1])
with dl_col1:
    st.markdown("### Printable Family Action Card (PDF)")
    st.markdown("Export a summary PDF with your current inputs, metrics, and recommendations.")

with dl_col2:
    pdf_bytes = build_family_pdf(
        city=city_input,
        aqi=aqi_input,
        status_label=status_label,
        household_profile=household_profile,
        commute_mode=commute_mode,
        has_purifier=has_purifier,
        budget_level=budget_level,
        plan=plan,
    )
    st.download_button(
        label="Download Family Card (PDF)",
        data=pdf_bytes,
        file_name=f"AeroAura_Family_Card_{city_input.replace(' ', '_')}.pdf",
        mime="application/pdf",
        type="primary",
        use_container_width=True,
    )

st.markdown(
    """
<div class="footer-credit">
    <strong>AEROAURA</strong> — Urban Smog & Emission Intelligence • Developed by <strong>Kanishk</strong>
</div>
""",
    unsafe_allow_html=True,
)