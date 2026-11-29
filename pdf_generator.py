from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer


def build_family_pdf(
    city: str,
    aqi: int,
    status_label: str,
    household_profile: str,
    commute_mode: str,
    has_purifier: str,
    budget_level: str,
    plan,
) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph(f"AeroAura Family Smog Action Card - {city}", styles["Title"]))
    story.append(Spacer(1, 10))
    story.append(Paragraph(f"Air Quality: {aqi} AQI ({status_label})", styles["Normal"]))
    story.append(Paragraph(f"Household: {household_profile}", styles["Normal"]))
    story.append(Paragraph(f"Commute: {commute_mode}", styles["Normal"]))
    story.append(Paragraph(f"Indoor Setup: {has_purifier} | Budget: {budget_level}", styles["Normal"]))
    story.append(Spacer(1, 12))
    story.append(Paragraph(plan.risk_summary, styles["BodyText"]))
    story.append(Spacer(1, 12))

    sections = [
        ("Daily Routine", plan.daily_routine),
        ("Indoor Air Hacks", plan.indoor_air_hacks),
        ("Sustainable Swaps", plan.sustainable_swaps),
    ]

    for heading, items in sections:
        story.append(Paragraph(heading, styles["Heading2"]))
        for item in items:
            story.append(
                Paragraph(
                    f"<b>{item.title}</b> ({item.timing_or_cost} | {item.direct_impact_metric}): {item.description}",
                    styles["Normal"],
                )
            )
            story.append(Spacer(1, 6))
        story.append(Spacer(1, 8))

    story.append(Paragraph("Community Action", styles["Heading2"]))
    story.append(Paragraph(plan.community_action, styles["Normal"]))

    doc.build(story)
    return buffer.getvalue()