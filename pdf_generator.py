from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)

def build_family_pdf(
    city: str,
    aqi: int,
    status_label: str,
    household_profile: str,
    commute_mode: str,
    has_purifier: str,
    budget_level: str,
    plan
) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=15 * mm,
        leftMargin=15 * mm,
        topMargin=14 * mm,
        bottomMargin=14 * mm,
    )

    styles = getSampleStyleSheet()
    story = []

    # Custom Colors
    NAVY_DARK = colors.HexColor("#0B1120")
    EMERALD = colors.HexColor("#059669")
    EMERALD_BG = colors.HexColor("#ECFDF5")
    CYAN_DARK = colors.HexColor("#0284C7")
    SLATE_TEXT = colors.HexColor("#1E293B")
    MUTED_TEXT = colors.HexColor("#475569")
    CARD_BG = colors.HexColor("#F8FAFC")
    BORDER_LIGHT = colors.HexColor("#CBD5E1")
    ALERT_BG = colors.HexColor("#FEF2F2")
    ALERT_RED = colors.HexColor("#DC2626")

    # Typography Styles
    title_style = ParagraphStyle(
        "HeroTitle",
        parent=styles["Heading1"],
        fontSize=20,
        leading=24,
        textColor=colors.white,
        fontName="Helvetica-Bold",
        spaceAfter=2,
    )
    subtitle_style = ParagraphStyle(
        "HeroSub",
        parent=styles["Normal"],
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#CBD5E1"),
    )
    section_hdr = ParagraphStyle(
        "SectionHdr",
        parent=styles["Heading2"],
        fontSize=12.5,
        leading=16,
        textColor=NAVY_DARK,
        fontName="Helvetica-Bold",
        spaceBefore=8,
        spaceAfter=5,
    )
    body_style = ParagraphStyle(
        "BodyCustom",
        parent=styles["Normal"],
        fontSize=9.2,
        leading=13,
        textColor=SLATE_TEXT,
    )
    small_meta = ParagraphStyle(
        "SmallMeta",
        parent=styles["Normal"],
        fontSize=8.2,
        leading=11,
        textColor=MUTED_TEXT,
    )

    # 1. HEADER BANNER TABLE
    header_data = [[
        Paragraph("AEROAURA // FAMILY SMOG &amp; EMISSION ACTION CARD", title_style),
        ""
    ], [
        Paragraph(
            f"<b>Location:</b> {city} &nbsp;|&nbsp; <b>AQI:</b> {aqi} ({status_label}) &nbsp;|&nbsp; "
            f"<b>Profile:</b> {household_profile}<br/>"
            f"<b>Commute:</b> {commute_mode} &nbsp;|&nbsp; <b>Setup:</b> {has_purifier} ({budget_level})",
            subtitle_style
        ),
        ""
    ]]
    header_table = Table(header_data, colWidths=[180 * mm])
    header_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY_DARK),
        ("TOPPADDING", (0, 0), (-1, 0), 12),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 2),
        ("TOPPADDING", (0, 1), (-1, 1), 2),
        ("BOTTOMPADDING", (0, 1), (-1, 1), 12),
        ("LEFTPADDING", (0, 0), (-1, -1), 14),
        ("RIGHTPADDING", (0, 0), (-1, -1), 14),
        ("ROUNDEDCORNERS", [8, 8, 8, 8]),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 6 * mm))

    # 2. RISK ADVISORY BOX
    risk_table = Table(
        [[Paragraph(f"<b><font color='#DC2626'>ATMOSPHERIC RISK BRIEFING:</font></b> {plan.risk_summary}", body_style)]],
        colWidths=[180 * mm]
    )
    risk_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), ALERT_BG),
        ("BOX", (0, 0), (-1, -1), 0.8, ALERT_RED),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(risk_table)
    story.append(Spacer(1, 5 * mm))

    # 3. 4-COLUMN KPI SCORECARD
    kpi_style_lbl = ParagraphStyle("KL", parent=styles["Normal"], fontSize=7.5, textColor=MUTED_TEXT, alignment=1)
    kpi_style_val = ParagraphStyle("KV", parent=styles["Normal"], fontSize=14, leading=17, fontName="Helvetica-Bold", textColor=NAVY_DARK, alignment=1)
    kpi_style_sub = ParagraphStyle("KS", parent=styles["Normal"], fontSize=7.5, textColor=EMERALD, fontName="Helvetica-Bold", alignment=1)

    kpi_table = Table([
        [
            Paragraph("AMBIENT AQI", kpi_style_lbl),
            Paragraph("PASSIVE LUNG LOAD", kpi_style_lbl),
            Paragraph("PM2.5 EXPOSURE CUT", kpi_style_lbl),
            Paragraph("WEEKLY CO2 SAVED", kpi_style_lbl),
        ],
        [
            Paragraph(f"{aqi} AQI", kpi_style_val),
            Paragraph(f"{plan.cigarette_equivalent} cigs/day", kpi_style_val),
            Paragraph(f"-{plan.estimated_pm25_reduction_pct}%", kpi_style_val),
            Paragraph(f"{plan.weekly_co2_saved_kg} kg", kpi_style_val),
        ],
        [
            Paragraph(status_label.upper(), kpi_style_sub),
            Paragraph("Unprotected baseline", kpi_style_sub),
            Paragraph("With AeroAura protocol", kpi_style_sub),
            Paragraph(f"~{round(plan.weekly_co2_saved_kg * 4.3, 1)} kg / month", kpi_style_sub),
        ]
    ], colWidths=[45 * mm, 45 * mm, 45 * mm, 45 * mm])

    kpi_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CARD_BG),
        ("GRID", (0, 0), (-1, -1), 0.6, BORDER_LIGHT),
        ("TOPPADDING", (0, 0), (-1, 0), 6),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 6),
    ]))
    story.append(kpi_table)
    story.append(Spacer(1, 4 * mm))

    # Helper to render each category cleanly
    def add_action_section(section_title: str, items: list, accent_hex: str):
        story.append(Paragraph(section_title, section_hdr))
        for idx, item in enumerate(items):
            cell_content = [
                Paragraph(
                    f"<b>{idx + 1}. {item.title}</b> &nbsp;&nbsp;"
                    f"<font color='{accent_hex}'><b>[{item.direct_impact_metric}]</b></font> &nbsp;"
                    f"<font color='#0284C7'>({item.timing_or_cost})</font>",
                    body_style
                ),
                Spacer(1, 1.5 * mm),
                Paragraph(item.description, body_style),
                Spacer(1, 1 * mm),
                Paragraph(f"<i><b>Why it works:</b> {item.why_it_works}</i>", small_meta),
            ]
            card = Table([[cell_content]], colWidths=[180 * mm])
            card.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), CARD_BG),
                ("BOX", (0, 0), (-1, -1), 0.5, BORDER_LIGHT),
                ("LINEBEFORE", (0, 0), (0, -1), 3, colors.HexColor(accent_hex)),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("LEFTPADDING", (0, 0), (-1, -1), 9),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
            ]))
            story.append(card)
            story.append(Spacer(1, 2.5 * mm))

    add_action_section("1. LOW-EMISSION DAILY ROUTINE (THERMAL INVERSION TIMED)", plan.daily_routine, "#059669")
    add_action_section("2. INDOOR AIR QUALITY (IAQ) ENGINEERING HACKS", plan.indoor_air_hacks, "#0284C7")
    add_action_section("3. SUSTAINABLE LIFESTYLE & COMMUTE SWAPS", plan.sustainable_swaps, "#7C3AED")

    # 4. COMMUNITY MULTIPLIER CALLOUT
    comm_table = Table(
        [[Paragraph(
            f"<b><font color='#059669'>NEIGHBORHOOD MULTIPLIER ACTION:</font></b> {plan.community_action} "
            f"<i>(50 participating homes = {round(plan.weekly_co2_saved_kg * 50, 1)} kg CO2 eliminated/week)</i>",
            body_style
        )]],
        colWidths=[180 * mm]
    )
    comm_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), EMERALD_BG),
        ("BOX", (0, 0), (-1, -1), 0.8, EMERALD),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(Spacer(1, 2 * mm))
    story.append(comm_table)

    # 5. FOOTER CREDIT
    story.append(Spacer(1, 5 * mm))
    story.append(HRFlowable(width="100%", thickness=0.6, color=BORDER_LIGHT))
    footer_style = ParagraphStyle("Footer", parent=styles["Normal"], fontSize=8.5, textColor=MUTED_TEXT, alignment=1)
    story.append(Spacer(1, 2 * mm))
    story.append(Paragraph("<b>AEROAURA</b> — Urban Smog &amp; Emission Intelligence &nbsp;|&nbsp; <b>Developed by Kanishk</b>", footer_style))

    doc.build(story)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes