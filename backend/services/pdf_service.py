"""
PDF rendering for candidate-facing documents.

Currently used for the offer letter: instead of emailing the AI-generated
text as a plain email body, we render it into a proper letterhead PDF and
attach that to the email, so candidates get something that looks like a
real offer letter and can be saved/printed.
"""
import io
import html

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.enums import TA_CENTER
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
)

COMPANY_NAME = "Teleperformance"
COMPANY_TAGLINE = "The Digital Business Services Leader"


def _styles():
    styles = getSampleStyleSheet()

    styles.add(
        ParagraphStyle(
            name="TPCompanyName",
            parent=styles["Heading1"],
            fontSize=20,
            leading=24,
            textColor=colors.HexColor("#0b1a4a"),
            alignment=TA_CENTER,
            spaceAfter=2,
        )
    )

    styles.add(
        ParagraphStyle(
            name="TPTagline",
            parent=styles["Normal"],
            fontSize=9,
            textColor=colors.HexColor("#6b7280"),
            alignment=TA_CENTER,
            spaceAfter=14,
        )
    )

    styles.add(
        ParagraphStyle(
            name="TPTitle",
            parent=styles["Heading2"],
            fontSize=13,
            textColor=colors.HexColor("#0b1a4a"),
            spaceBefore=6,
            spaceAfter=14,
            alignment=TA_CENTER,
        )
    )

    styles.add(
        ParagraphStyle(
            name="TPBody",
            parent=styles["Normal"],
            fontSize=11,
            leading=17,
            textColor=colors.HexColor("#1f2430"),
            spaceAfter=10,
        )
    )

    styles.add(
        ParagraphStyle(
            name="TPFooter",
            parent=styles["Normal"],
            fontSize=8,
            textColor=colors.HexColor("#9aa0ac"),
            alignment=TA_CENTER,
        )
    )

    return styles


def _paragraphs_from_content(content: str, style):
    """Turn the plain-text offer body into one Paragraph per line/block so
    line breaks from the AI-generated (or fallback) text are preserved.

    Paragraph text is parsed by ReportLab as a small XML-like markup, so raw
    '&', '<', '>' characters (e.g. "R&D", "Terms & Conditions") must be
    escaped first or the whole PDF build silently fails to include that
    paragraph (or raises), leaving the letter body missing.
    """
    flowables = []
    for block in content.replace("\r\n", "\n").split("\n\n"):
        block = block.strip()
        if not block:
            continue
        escaped = html.escape(block, quote=False)
        # keep single newlines inside a block as <br/> so short lines
        # (e.g. "Compensation: ...") don't get glued together
        html_block = escaped.replace("\n", "<br/>")
        flowables.append(Paragraph(html_block, style))
        flowables.append(Spacer(1, 6))
    return flowables


def generate_offer_letter_pdf(offer, candidate) -> bytes:
    """Render an OfferLetter + Candidate into a letterhead PDF and return
    the raw PDF bytes."""

    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        topMargin=28 * mm,
        bottomMargin=22 * mm,
        leftMargin=22 * mm,
        rightMargin=22 * mm,
        title=f"Offer Letter - {candidate.name}",
    )

    styles = _styles()
    story = []

    story.append(Paragraph(COMPANY_NAME, styles["TPCompanyName"]))
    story.append(Paragraph(COMPANY_TAGLINE, styles["TPTagline"]))
    story.append(
        HRFlowable(
            width="100%",
            thickness=1,
            color=colors.HexColor("#0b1a4a"),
            spaceAfter=16,
        )
    )

    story.append(Paragraph("Offer of Employment", styles["TPTitle"]))

    date_str = offer.updated_at.strftime("%d %B %Y") if getattr(offer, "updated_at", None) else ""
    if date_str:
        story.append(Paragraph(f"Date: {date_str}", styles["TPBody"]))

    story.append(
        Table(
            [
                ["Candidate", candidate.name or "-"],
                ["Position", offer.job_title or "-"],
                ["Compensation", offer.salary or "-"],
                ["Joining Date", str(offer.joining_date) if offer.joining_date else "-"],
            ],
            colWidths=[45 * mm, 105 * mm],
            style=TableStyle(
                [
                    ("FONTSIZE", (0, 0), (-1, -1), 10.5),
                    ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#6b7280")),
                    ("TEXTCOLOR", (1, 0), (1, -1), colors.HexColor("#1f2430")),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("LINEBELOW", (0, 0), (-1, -1), 0.5, colors.HexColor("#e6e8f0")),
                ]
            ),
        )
    )
    story.append(Spacer(1, 18))

    story.extend(_paragraphs_from_content(offer.content or "", styles["TPBody"]))

    story.append(Spacer(1, 24))
    story.append(
        HRFlowable(
            width="100%",
            thickness=0.5,
            color=colors.HexColor("#e6e8f0"),
            spaceAfter=8,
        )
    )
    story.append(
        Paragraph(
            f"{COMPANY_NAME} — This letter is confidential and intended solely for "
            f"the named recipient.",
            styles["TPFooter"],
        )
    )

    doc.build(story)

    return buffer.getvalue()
