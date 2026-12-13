import os
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


def generate_report(result, filename, output_path):
    """
    Generate a professional PDF resume-analysis report.
    """

    os.makedirs(
        os.path.dirname(output_path),
        exist_ok=True
    )

    document = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        fontSize=24,
        spaceAfter=8,
    )

    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        alignment=TA_CENTER,
        fontSize=10,
        textColor=colors.grey,
        spaceAfter=20,
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=15,
        spaceBefore=12,
        spaceAfter=8,
    )

    body_style = ParagraphStyle(
        "Body",
        parent=styles["BodyText"],
        fontSize=10,
        leading=15,
        spaceAfter=8,
    )

    bullet_style = ParagraphStyle(
        "Bullet",
        parent=body_style,
        leftIndent=12,
        firstLineIndent=-8,
    )

    story = []

    # --------------------------------------------------------
    # HEADER
    # --------------------------------------------------------

    story.append(
        Paragraph(
            "ResumeAI Pro",
            title_style
        )
    )

    story.append(
        Paragraph(
            "AI-Powered Resume Analysis Report",
            subtitle_style
        )
    )

    story.append(
        Paragraph(
            f"<b>Resume:</b> {filename}",
            body_style
        )
    )

    story.append(
        Paragraph(
            f"<b>Generated:</b> "
            f"{datetime.now().strftime('%d %B %Y, %I:%M %p')}",
            body_style
        )
    )

    story.append(
        Spacer(1, 10)
    )

    # --------------------------------------------------------
    # SCORES
    # --------------------------------------------------------

    ats_score = int(
        result.get("ats_score", 0)
    )

    job_match = int(
        result.get(
            "job_match_percentage",
            0
        )
    )

    skills_count = len(
        result.get(
            "skills_found",
            []
        )
    )

    keywords_count = len(
        result.get(
            "keywords_found",
            []
        )
    )

    score_data = [
        [
            Paragraph("<b>ATS Score</b>", body_style),
            Paragraph("<b>Job Match</b>", body_style),
            Paragraph("<b>Skills</b>", body_style),
            Paragraph("<b>Keywords</b>", body_style),
        ],
        [
            Paragraph(
                f"<b>{ats_score}/100</b>",
                body_style
            ),
            Paragraph(
                f"<b>{job_match}%</b>",
                body_style
            ),
            Paragraph(
                f"<b>{skills_count}</b>",
                body_style
            ),
            Paragraph(
                f"<b>{keywords_count}</b>",
                body_style
            ),
        ],
    ]

    score_table = Table(
        score_data,
        colWidths=[
            42 * mm,
            42 * mm,
            42 * mm,
            42 * mm,
        ],
    )

    score_table.setStyle(
        TableStyle([
            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor("#eeeeff"),
            ),
            (
                "BOX",
                (0, 0),
                (-1, -1),
                0.7,
                colors.grey,
            ),
            (
                "INNERGRID",
                (0, 0),
                (-1, -1),
                0.4,
                colors.lightgrey,
            ),
            (
                "ALIGN",
                (0, 0),
                (-1, -1),
                "CENTER",
            ),
            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "MIDDLE",
            ),
            (
                "TOPPADDING",
                (0, 0),
                (-1, -1),
                10,
            ),
            (
                "BOTTOMPADDING",
                (0, 0),
                (-1, -1),
                10,
            ),
        ])
    )

    story.append(score_table)

    # --------------------------------------------------------
    # PROFESSIONAL SUMMARY
    # --------------------------------------------------------

    story.append(
        Paragraph(
            "Professional Summary",
            heading_style
        )
    )

    summary = result.get(
        "professional_summary",
        "No summary available."
    )

    story.append(
        Paragraph(
            summary,
            body_style
        )
    )

    # --------------------------------------------------------
    # STRENGTHS
    # --------------------------------------------------------

    story.append(
        Paragraph(
            "Strengths",
            heading_style
        )
    )

    strengths = result.get(
        "strengths",
        []
    )

    if strengths:

        for item in strengths:

            story.append(
                Paragraph(
                    f"• {item}",
                    bullet_style
                )
            )

    else:

        story.append(
            Paragraph(
                "No strengths identified.",
                body_style
            )
        )

    # --------------------------------------------------------
    # WEAKNESSES
    # --------------------------------------------------------

    story.append(
        Paragraph(
            "Areas to Improve",
            heading_style
        )
    )

    weaknesses = result.get(
        "weaknesses",
        []
    )

    if weaknesses:

        for item in weaknesses:

            story.append(
                Paragraph(
                    f"• {item}",
                    bullet_style
                )
            )

    else:

        story.append(
            Paragraph(
                "No major weaknesses identified.",
                body_style
            )
        )

    # --------------------------------------------------------
    # SKILLS
    # --------------------------------------------------------

    story.append(
        Paragraph(
            "Skills Found",
            heading_style
        )
    )

    skills = result.get(
        "skills_found",
        []
    )

    if skills:

        story.append(
            Paragraph(
                ", ".join(skills),
                body_style
            )
        )

    else:

        story.append(
            Paragraph(
                "No skills identified.",
                body_style
            )
        )

    # --------------------------------------------------------
    # MISSING SKILLS
    # --------------------------------------------------------

    story.append(
        Paragraph(
            "Missing Skills",
            heading_style
        )
    )

    missing_skills = result.get(
        "missing_skills",
        []
    )

    if missing_skills:

        story.append(
            Paragraph(
                ", ".join(missing_skills),
                body_style
            )
        )

    else:

        story.append(
            Paragraph(
                "No major missing skills identified.",
                body_style
            )
        )

    # --------------------------------------------------------
    # KEYWORDS
    # --------------------------------------------------------

    story.append(
        Paragraph(
            "Keyword Analysis",
            heading_style
        )
    )

    keywords = result.get(
        "keywords_found",
        []
    )

    missing_keywords = result.get(
        "missing_keywords",
        []
    )

    story.append(
        Paragraph(
            "<b>Found:</b> "
            + (
                ", ".join(keywords)
                if keywords
                else "None"
            ),
            body_style
        )
    )

    story.append(
        Paragraph(
            "<b>Missing:</b> "
            + (
                ", ".join(missing_keywords)
                if missing_keywords
                else "None"
            ),
            body_style
        )
    )

    # --------------------------------------------------------
    # RECOMMENDATIONS
    # --------------------------------------------------------

    story.append(
        Paragraph(
            "AI Recommendations",
            heading_style
        )
    )

    recommendations = result.get(
        "recommendations",
        []
    )

    if recommendations:

        for index, item in enumerate(
            recommendations,
            start=1
        ):

            story.append(
                Paragraph(
                    f"{index}. {item}",
                    bullet_style
                )
            )

    else:

        story.append(
            Paragraph(
                "No recommendations available.",
                body_style
            )
        )

    # --------------------------------------------------------
    # FOOTER
    # --------------------------------------------------------

    story.append(
        Spacer(1, 20)
    )

    story.append(
        Paragraph(
            "Generated by ResumeAI Pro",
            subtitle_style
        )
    )

    document.build(story)

    return output_path