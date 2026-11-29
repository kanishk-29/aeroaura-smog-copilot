import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go
from google import genai
from google.genai import types
from dotenv import load_dotenv
from ai_engine import generate_smog_plan, get_instant_default_plan, _get_api_key
from pdf_generator import build_family_pdf

load_dotenv()

quick_client = genai.Client(
    api_key=_get_api_key() or None,
    http_options=types.HttpOptions(timeout=45000),
)

st.set_page_config(
    page_title="AEROAURA | Urban Smog & Emission Intelligence",
    page_icon="🌬️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .stApp {
        background: radial-gradient(circle at 15% 10%, #111c35 0%, #070b14 65%, #04070d 100%);
        color: #f8fafc;
    }
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0b1224 0%, #070b14 100%) !important;
        border-right: 1px solid rgba(56, 189, 248, 0.18);
    }
    .hero-container {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.14) 0%, rgba(56, 189, 248, 0.14) 50%, rgba(139, 92, 246, 0.12) 100%);
        border: 1px solid rgba(56, 189, 248, 0.3);
        border-radius: 18px;
        padding: 24px 30px;
        margin-bottom: 20px;
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.45);
    }
    .brand-pill {
        background: rgba(16, 185, 129, 0.18);
        color: #34d399;
        border: 1px solid rgba(52, 211, 153, 0.45);
        padding: 4px 14px;
        border-radius: 999px;
        font-size: 0.76rem;
        font-weight: 700;
        letter-spacing: 1.3px;
        text-transform: uppercase;
        display: inline-block;
        margin-bottom: 10px;
    }
    .hero-title {
        font-size: 2.3rem;
        font-weight: 800;
        letter-spacing: -0.6px;
        margin: 0;
        background: linear-gradient(90deg, #ffffff 0%, #38bdf8 50%, #34d399 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .hero-subtitle {
        color: #94a3b8;
        font-size: 1rem;
        margin-top: 6px;
        margin-bottom: 0;
    }
    .kpi-card {
        background: rgba(15, 23, 42, 0.72);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-radius: 16px;
        padding: 18px 20px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3);
        transition: all 0.22s ease;
    }
    .kpi-card:hover {
        transform: translateY(-3px);
        border-color: rgba(56, 189, 248, 0.45);
    }
    .kpi-label {
        font-size: 0.78rem;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.9px;
        font-weight: 700;
    }
    .kpi-value {
        font-size: 1.95rem;
        font-weight: 800;
        color: #f8fafc;
        margin: 6px 0 4px 0;
    }
    .kpi-delta-good {
        font-size: 0.84rem;
        color: #34d399;
        font-weight: 600;
    }
    .kpi-delta-warn {
        font-size: 0.84rem;
        color: #fb7185;
        font-weight: 600;
    }
    .action-card {
        background: linear-gradient(145deg, rgba(15, 23, 42, 0.9), rgba(11, 17, 32, 0.96));
        border: 1px solid rgba(56, 189, 248, 0.2);
        border-left: 4px solid #10b981;
        border-radius: 14px;
        padding: 20px;
        margin-bottom: 12px;
        box-shadow: 0 6px 24px rgba(0, 0, 0, 0.28);
    }
    .action-title {
        font-size: 1.15rem;
        font-weight: 700;
        color: #f1f5f9;
        margin: 0 0 10px 0;
    }
    .impact-badge {
        background: rgba(16, 185, 129, 0.18);
        color: #34d399;
        border: 1px solid rgba(52, 211, 153, 0.4);
        padding: 4px 12px;
        border-radius: 999px;
        font-weight: 600;
        font-size: 0.82rem;
        display: inline-block;
        margin-bottom: 10px;
    }
    .timing-badge {
        background: rgba(56, 189, 248, 0.16);
        color: #38bdf8;
        border: 1px solid rgba(56, 189, 248, 0.4);
        padding: 4px 12px;
        border-radius: 999px;
        font-weight: 600;
        font-size: 0.82rem;
        display: inline-block;
        margin-left: 8px;
        margin-bottom: 10px;
    }
    .science-box {
        background: rgba(30, 41, 59, 0.6);
        border-radius: 8px;
        padding: 10px 14px;
        font-size: 0.88rem;
        color: #cbd5e1;
        margin-top: 10px;
    }
    .footer-credit {
        text-align: center;
        padding: 20px;
        margin-top: 32px;
        border-top: 1px solid rgba(56, 189, 248, 0.22);
        color: #94a3b8;
        font-size: 0.96rem;
        letter-spacing: 0.6px;
    }
    .footer-credit strong {
        color: #38bdf8;
    }
</style>
""", unsafe_allow_html=True)


def fetch_live_aqi(city_name: str):
    try:
        geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city_name}&count=1&language=en&format=json"
        geo_res = requests.get(geo_url, timeout=6).json()
        if not geo_res.get("results"):
            return None, None
        lat = geo_res["results"][0]["latitude"]
        lon = geo_res["results"][0]["longitude"]
        resolved_name = f"{geo_res['results'][0]['name']}, {geo_res['results'][0].get('country', '')}"

        aq_url = f"https://air-quality-api.open-meteo.com/v1/air-quality?latitude={lat}&longitude={lon}&current=us_aqi,pm2_5"
        aq_res = requests.get(aq_url, timeout=6).json()
        live_aqi = aq_res.get("current", {}).get("us_aqi")
        return int(live_aqi) if live_aqi is not None else None, resolved_name
    except Exception:
        return None, None


def get_aqi_status(aqi: int):
    if aqi <= 50:
        return "Good", "#10b981", "🟢"
    elif aqi <= 100:
        return "Moderate", "#eab308", "🟡"
    elif aqi <= 200:
        return "Unhealthy / Poor", "#f97316", "🟠"
    elif aqi <= 300:
        return "Very Unhealthy", "#ef4444", "🔴"
    else:
        return "Severe / Hazardous", "#a855f7", "🟣"


def create_aqi_gauge(aqi: int):
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=aqi,
            number={"font": {"size": 38, "color": "#f8fafc", "family": "sans-serif"}},
            title={"text": "Live Atmospheric Hazard Gauge", "font": {"size": 14, "color": "#94a3b8"}},
            gauge={
                "axis": {"range": [0, 500], "tickwidth": 1, "tickcolor": "#64748b"},
                "bar": {"color": "#38bdf8", "thickness": 0.28},
                "bgcolor": "rgba(15,23,42,0.4)",
                "borderwidth": 1,
                "bordercolor": "rgba(148,163,184,0.2)",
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
            name="Unprotected Outdoor Smog Curve",
            line=dict(color="#fb7185", width=3),
            fill="tozeroy",
            fillcolor="rgba(251, 113, 133, 0.14)",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=hours,
            y=protected_curve,
            mode="lines+markers",
            name="Your Protected Exposure (AeroAura)",
            line=dict(color="#34d399", width=3),
            fill="tozeroy",
            fillcolor="rgba(52, 211, 153, 0.18)",
        )
    )
    fig.add_vrect(
        x0="2 PM",
        x1="4 PM",
        fillcolor="rgba(56, 189, 248, 0.14)",
        layer="below",
        line_width=0,
        annotation_text="Safe Ventilation Window",
        annotation_position="top left",
        annotation_font_color="#38bdf8",
    )
    fig.update_layout(
        title=dict(text="24-Hr Winter Thermal Inversion & Personal Exposure Curve", font=dict(size=14, color="#e2e8f0")),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(15,23,42,0.45)",
        font=dict(color="#94a3b8", size=11),
        height=250,
        margin=dict(l=15, r=15, t=42, b=15),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        xaxis=dict(gridcolor="rgba(148,163,184,0.1)"),
        yaxis=dict(title="Effective AQI Load", gridcolor="rgba(148,163,184,0.1)"),
    )
    return fig


def create_impact_donut(reduction_pct: int):
    routine_share = round(reduction_pct * 0.38)
    iaq_share = round(reduction_pct * 0.44)
    swap_share = max(1, reduction_pct - routine_share - iaq_share)
    remaining = max(5, 100 - reduction_pct)

    fig = go.Figure(
        data=[
            go.Pie(
                labels=["Indoor Air Hacks", "Inversion Routine Timing", "Clean Commute/Home Swaps", "Residual Exposure"],
                values=[iaq_share, routine_share, swap_share, remaining],
                hole=0.58,
                marker=dict(colors=["#38bdf8", "#10b981", "#a855f7", "rgba(148,163,184,0.2)"]),
                textinfo="percent",
                textfont=dict(color="#f8fafc", size=11),
            )
        ]
    )
    fig.update_layout(
        title=dict(text="Where Your PM2.5 Reduction Comes From", font=dict(size=14, color="#e2e8f0")),
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#94a3b8", size=11),
        height=250,
        margin=dict(l=10, r=10, t=42, b=10),
        showlegend=True,
        legend=dict(orientation="v", yanchor="middle", y=0.5, font=dict(size=10)),
    )
    return fig


with st.sidebar:
    st.markdown("## 🌬️ AEROAURA")
    st.caption("Atmospheric Protection & Low-Emission Co-Pilot")
    st.divider()

    st.markdown("### 📍 1. Hyper-Local Telemetry")
    city_input = st.text_input("City / Neighborhood", value="Lucknow")

    if "aqi_val" not in st.session_state:
        st.session_state.aqi_val = 365

    if st.button("📡 Sync Live Sensor AQI", use_container_width=True):
        with st.spinner("Connecting to atmospheric feed..."):
            live_val, resolved = fetch_live_aqi(city_input)
            if live_val is not None:
                st.session_state.aqi_val = live_val
                st.success(f"Synced: {resolved} (AQI {live_val})")
            else:
                st.warning("Offline sensor; adjust simulation slider below.")

    aqi_input = st.slider(
        "Live / Simulated AQI Level",
        min_value=20,
        max_value=500,
        value=st.session_state.aqi_val,
        help="Use live reading or simulate severe winter smog inversion episodes.",
    )
    st.session_state.aqi_val = aqi_input

    st.markdown("### 🏡 2. Household Profile")
    household_profile = st.selectbox(
        "Who lives in your home?",
        [
            "Family with school kids & elderly grandparents",
            "Working professionals (2 adults)",
            "Student / Single resident",
            "Household with asthma / respiratory sensitivity",
        ],
    )

    commute_mode = st.selectbox(
        "Primary Daily Commute",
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
<div class="hero-container">
    <div class="brand-pill">● AEROAURA INTELLIGENCE ENGINE &nbsp;|&nbsp; {city_input.upper()}</div>
    <h1 class="hero-title">Urban Smog Survival & Low-Emission Co-Pilot</h1>
    <p class="hero-subtitle">
        Hyper-local daily routines, indoor air engineering, and verified carbon & PM2.5 impact modeling &nbsp;•&nbsp; 
        Current Status: <strong>{status_emoji} {status_label} (AQI {aqi_input})</strong>
    </p>
</div>
""",
    unsafe_allow_html=True,
)

if "current_plan" not in st.session_state:
    st.session_state.current_plan = get_instant_default_plan()
    st.session_state.plan_source = "Instant Baseline (Lucknow • AQI 365)"

if generate_btn:
    with st.spinner(f"Synthesizing custom AI blueprint for {city_input} (AQI {aqi_input})..."):
        result = generate_smog_plan(
            city=city_input,
            aqi=aqi_input,
            household_profile=household_profile,
            commute_mode=commute_mode,
            has_purifier=has_purifier,
            budget_level=budget_level,
        )
        if isinstance(result, tuple):
            st.session_state.current_plan, st.session_state.plan_source = result
        else:
            st.session_state.current_plan = result
            st.session_state.plan_source = f"Custom Plan ({city_input} • AQI {aqi_input})"
        st.toast(f"Updated: {st.session_state.plan_source}", icon="✅")

if isinstance(st.session_state.current_plan, tuple):
    st.session_state.current_plan, st.session_state.plan_source = st.session_state.current_plan

plan = st.session_state.current_plan
st.caption(f"⚙️ **Active Synthesis Mode:** `{st.session_state.get('plan_source', 'Ready')}`")

if aqi_input >= 300:
    st.error(f"**🚨 CRITICAL SMOG ADVISORY:** {plan.risk_summary}")
elif aqi_input >= 150:
    st.warning(f"**⚠️ ELEVATED POLLUTION ALERT:** {plan.risk_summary}")
else:
    st.info(f"**ℹ️ ATMOSPHERIC OUTLOOK:** {plan.risk_summary}")

st.markdown("### 📊 Quantified Household Impact")
k1, k2, k3, k4 = st.columns(4)

with k1:
    st.markdown(
        f"""
    <div class="kpi-card" style="border-top: 3px solid {status_hex};">
        <div class="kpi-label">Ambient Air Index</div>
        <div class="kpi-value">{aqi_input} AQI</div>
        <div class="kpi-delta-warn">{status_emoji} {status_label}</div>
    </div>
    """,
        unsafe_allow_html=True,
    )

with k2:
    st.markdown(
        f"""
    <div class="kpi-card" style="border-top: 3px solid #fb7185;">
        <div class="kpi-label">Unprotected Lung Load</div>
        <div class="kpi-value">{plan.cigarette_equivalent} cigs</div>
        <div class="kpi-delta-warn">Passive equivalent / day</div>
    </div>
    """,
        unsafe_allow_html=True,
    )

with k3:
    st.markdown(
        f"""
    <div class="kpi-card" style="border-top: 3px solid #34d399;">
        <div class="kpi-label">PM2.5 Exposure Cut</div>
        <div class="kpi-value">-{plan.estimated_pm25_reduction_pct}%</div>
        <div class="kpi-delta-good">▼ Toxic inhalation reduced</div>
    </div>
    """,
        unsafe_allow_html=True,
    )

with k4:
    st.markdown(
        f"""
    <div class="kpi-card" style="border-top: 3px solid #38bdf8;">
        <div class="kpi-label">Carbon Footprint Saved</div>
        <div class="kpi-value">{plan.weekly_co2_saved_kg} kg</div>
        <div class="kpi-delta-good">~{round(plan.weekly_co2_saved_kg * 4.3, 1)} kg CO₂ / month</div>
    </div>
    """,
        unsafe_allow_html=True,
    )

st.write("")

st.markdown("### 📈 Atmospheric & Exposure Intelligence")
g1, g2, g3 = st.columns([0.9, 1.45, 1.05])

with g1:
    st.plotly_chart(create_aqi_gauge(aqi_input), use_container_width=True)

with g2:
    st.plotly_chart(create_inversion_curve(aqi_input, plan.estimated_pm25_reduction_pct), use_container_width=True)

with g3:
    st.plotly_chart(create_impact_donut(plan.estimated_pm25_reduction_pct), use_container_width=True)

st.success(
    f"**🏘️ Community Multiplier Effect:** {plan.community_action}  \n"
    f"🌍 **Scale Impact:** If just **50 households** in your society adopt this plan, your community eliminates "
    f"**{round(plan.weekly_co2_saved_kg * 50, 1)} kg of CO₂** every single week!"
)

st.divider()


def render_action_cards(items, prefix_key, accent_color="#10b981"):
    for idx, item in enumerate(items):
        st.markdown(
            f"""
        <div class="action-card" style="border-left: 4px solid {accent_color};">
            <div class="action-title">{idx + 1}. {item.title}</div>
            <span class="impact-badge">🎯 {item.direct_impact_metric}</span>
            <span class="timing-badge">⏱️ / 💰 {item.timing_or_cost}</span>
            <p style="color:#e2e8f0; margin-bottom:6px; line-height:1.55;">{item.description}</p>
            <div class="science-box">
                <strong>🔬 Direct Impact Mechanism:</strong> {item.why_it_works}
            </div>
        </div>
        """,
            unsafe_allow_html=True,
        )
        st.checkbox("Commit to this action today", key=f"{prefix_key}_{idx}")


st.markdown("### 🧭 Tailored Household Action Blueprint")
tab1, tab2, tab3, tab4 = st.tabs(
    [
        "🕒 Low-Emission Daily Routine",
        "🏠 Indoor Air Quality Hacks",
        "🌱 Sustainable Swaps",
        "💬 Ask AeroAura Co-Pilot",
    ]
)

with tab1:
    st.caption("Timed around winter boundary-layer thermal inversions to avoid peak ground-level smog.")
    render_action_cards(plan.daily_routine, "routine", "#10b981")

with tab2:
    st.caption(f"Engineered specifically for: **{has_purifier}** • **{budget_level}**.")
    render_action_cards(plan.indoor_air_hacks, "iaq", "#38bdf8")

with tab3:
    st.caption(f"High-impact alternatives tailored to: **{commute_mode}**.")
    render_action_cards(plan.sustainable_swaps, "swaps", "#a855f7")

with tab4:
    st.caption(f"Ask any hyper-local follow-up question for **{city_input} (AQI {aqi_input})**.")
    user_q = st.text_input(
        "Example: 'Is it safe for my kids to play outside at 4 PM?' or 'How do I make a DIY box-fan filter?'",
        key="custom_q",
    )
    if st.button("Ask AeroAura", key="ask_btn") and user_q:
        with st.spinner("Calculating hyper-local guidance..."):
            try:
                ans = quick_client.models.generate_content(
                    model="gemini-3.8-flash",
                    contents=(
                        f"You are AeroAura, an urban smog & sustainability advisor. Context: City={city_input}, "
                        f"AQI={aqi_input}, Household={household_profile}, Setup={has_purifier}. "
                        f"Answer this question concisely in 3-4 bullet points with exact scientific/practical impact: {user_q}"
                    ),
                    config=types.GenerateContentConfig(
                        thinking_config=types.ThinkingConfig(thinking_level="LOW")
                    ),
                )
                st.markdown(ans.text)
            except Exception:
                st.info(
                    f"**Guidance for {city_input} (AQI {aqi_input}):**\n"
                    f"- Keep outdoor physical exertion indoors until afternoon mixing (2:30 PM - 3:30 PM).\n"
                    f"- Use a properly fitted N95/KN95 mask if stepping outside during morning or late-evening inversion hours.\n"
                    f"- Keep indoor filtration running and entry/balcony door gaps sealed during high-AQI periods."
                )

st.divider()
dl_col1, dl_col2 = st.columns([2, 1])
with dl_col1:
    st.markdown("### 📄 Export Printable Family Smog Action Card")
    st.caption("Download a color-coded, fridge-ready PDF briefing with your household's exact impact metrics and daily schedule.")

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
        label="📥 Download Styled Family Card (PDF)",
        data=pdf_bytes,
        file_name=f"AeroAura_Family_Card_{city_input.replace(' ', '_')}.pdf",
        mime="application/pdf",
        type="primary",
        use_container_width=True,
    )

st.markdown("""
<div class="footer-credit">
    🌬️ <strong>AEROAURA</strong> — Urban Smog & Emission Intelligence &nbsp;|&nbsp; Developed by <strong>Kanishk</strong>
</div>
""", unsafe_allow_html=True)