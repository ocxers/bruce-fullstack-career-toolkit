#!/usr/bin/env python3
import hashlib
from pathlib import Path

_md5 = hashlib.md5
try:
    _md5(b"", usedforsecurity=False)
except TypeError:
    def _compat_md5(*args, **kwargs):
        kwargs.pop("usedforsecurity", None)
        return _md5(*args, **kwargs)

    hashlib.md5 = _compat_md5

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parent.parent
OUTPUT_PATH = ROOT / "output" / "ashby-resume.pdf"

ACCENT = colors.HexColor("#4f46e5")
ACCENT_DARK = colors.HexColor("#4338ca")
ACCENT_SOFT = colors.HexColor("#eef0ff")
INK = colors.HexColor("#16161a")
BODY = colors.HexColor("#5f6370")
MUTED = colors.HexColor("#878c98")
LINE = colors.HexColor("#e7e9ee")
SURFACE = colors.HexColor("#ffffff")
SURFACE_SOFT = colors.HexColor("#f7f8fc")
SUCCESS = colors.HexColor("#0f9f6e")


def build_styles():
    styles = getSampleStyleSheet()

    styles.add(
        ParagraphStyle(
            name="HeroName",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=28,
            leading=30,
            textColor=INK,
            spaceAfter=8,
            alignment=TA_LEFT,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Role",
            parent=styles["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=12,
            leading=16,
            textColor=ACCENT_DARK,
            spaceAfter=8,
        )
    )
    styles.add(
        ParagraphStyle(
            name="BodyLarge",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=10.5,
            leading=15,
            textColor=BODY,
            spaceAfter=8,
        )
    )
    styles.add(
        ParagraphStyle(
            name="BodySmall",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=9,
            leading=13,
            textColor=BODY,
            spaceAfter=5,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Eyebrow",
            parent=styles["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=7.5,
            leading=9,
            textColor=ACCENT,
            spaceAfter=6,
        )
    )
    styles.add(
        ParagraphStyle(
            name="SectionTitle",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=16,
            leading=18,
            textColor=INK,
            spaceAfter=8,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CardTitle",
            parent=styles["Heading3"],
            fontName="Helvetica-Bold",
            fontSize=11.5,
            leading=13,
            textColor=INK,
            spaceAfter=6,
        )
    )
    styles.add(
        ParagraphStyle(
            name="CardBody",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=9.5,
            leading=13.5,
            textColor=BODY,
        )
    )
    styles.add(
        ParagraphStyle(
            name="MetricValue",
            parent=styles["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=18,
            leading=20,
            textColor=INK,
            spaceAfter=4,
        )
    )
    styles.add(
        ParagraphStyle(
            name="MetricLabel",
            parent=styles["BodyText"],
            fontName="Helvetica-Bold",
            fontSize=9.5,
            leading=12,
            textColor=INK,
            spaceAfter=4,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Quote",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=9.4,
            leading=14,
            textColor=INK,
        )
    )
    styles.add(
        ParagraphStyle(
            name="Meta",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=8,
            leading=11,
            textColor=MUTED,
        )
    )
    return styles


def section_header(eyebrow, title, styles):
    return [
      Paragraph(eyebrow.upper(), styles["Eyebrow"]),
      Paragraph(title, styles["SectionTitle"]),
      Spacer(1, 4),
    ]


def card(title, body, styles, width):
    table = Table([[Paragraph(f"<b>{title}</b><br/>{body}", styles["CardBody"])]], colWidths=[width])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), SURFACE),
                ("BOX", (0, 0), (-1, -1), 0.75, LINE),
                ("INNERGRID", (0, 0), (-1, -1), 0, SURFACE),
                ("LEFTPADDING", (0, 0), (-1, -1), 12),
                ("RIGHTPADDING", (0, 0), (-1, -1), 12),
                ("TOPPADDING", (0, 0), (-1, -1), 10),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
            ]
        )
    )
    return table


def metric_card(value, label, note, styles, width):
    table = Table(
        [[Paragraph(value, styles["MetricValue"])], [Paragraph(label, styles["MetricLabel"])], [Paragraph(note, styles["CardBody"])]],
        colWidths=[width],
    )
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), SURFACE),
                ("BOX", (0, 0), (-1, -1), 0.75, LINE),
                ("LEFTPADDING", (0, 0), (-1, -1), 12),
                ("RIGHTPADDING", (0, 0), (-1, -1), 12),
                ("TOPPADDING", (0, 0), (-1, -1), 10),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
            ]
        )
    )
    return table


def quote_card(name, role, relation, paragraphs, styles, width):
    rows = [
        [Paragraph(name, styles["CardTitle"])],
        [Paragraph(role, styles["Meta"])],
        [Paragraph(relation, styles["Meta"])],
        [Spacer(1, 4)],
    ]
    for text in paragraphs:
        rows.append([Paragraph(text, styles["Quote"])])
    table = Table(rows, colWidths=[width])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), ACCENT_SOFT),
                ("BOX", (0, 0), (-1, -1), 0.75, LINE),
                ("LEFTPADDING", (0, 0), (-1, -1), 14),
                ("RIGHTPADDING", (0, 0), (-1, -1), 14),
                ("TOPPADDING", (0, 0), (-1, -1), 10),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
            ]
        )
    )
    return table


def two_column_table(items, col_width):
    rows = []
    pending = []
    for item in items:
        pending.append(item)
        if len(pending) == 2:
            rows.append(pending)
            pending = []
    if pending:
        rows.append([pending[0], ""])
    table = Table(rows, colWidths=[col_width, col_width], hAlign="LEFT")
    table.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return table


def header_footer(canvas, doc):
    canvas.saveState()
    width, height = A4
    canvas.setStrokeColor(ACCENT)
    canvas.setLineWidth(2)
    canvas.line(doc.leftMargin, height - 10 * mm, width - doc.rightMargin, height - 10 * mm)
    canvas.setFont("Helvetica-Bold", 9)
    canvas.setFillColor(INK)
    canvas.drawString(doc.leftMargin, height - 8 * mm, "Bruce Chi")
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawRightString(width - doc.rightMargin, 8 * mm, f"Page {doc.page}")
    canvas.restoreState()


def build_story(styles, doc_width):
    story = []

    story.append(Paragraph("BRUCE CHI", styles["HeroName"]))
    story.append(Paragraph("Product-minded full-stack engineer | React | TypeScript | Node.js | Applied AI", styles["Role"]))
    story.append(
        Paragraph(
            "Carlow, Ireland  |  ocxers@gmail.com  |  linkedin.com/in/chi-shengxing",
            styles["BodySmall"],
        )
    )
    story.append(Spacer(1, 8))
    story.append(
        Paragraph(
            "I work best on ambiguous, customer-facing problems where engineering quality directly shapes the product outcome. "
            "My strongest work spans product thinking, architecture, and execution across frontend, backend, AI integration, "
            "streaming UX, and the systems that make future features easier to build.",
            styles["BodyLarge"],
        )
    )
    story.append(HRFlowable(width="100%", thickness=0.6, color=LINE, spaceBefore=8, spaceAfter=12))

    story.extend(section_header("Why Me For Ashby", "The fit is strongest where ownership, ambiguity, and leverage matter.", styles))
    why_cards = [
        card("End-to-end ownership", "I take product problems from brief to shipped behavior, not just ticket to ticket.", styles, doc_width / 2 - 12),
        card("Comfort with ambiguity", "My best work starts from unclear requirements, evolving product needs, and high-stakes technical trade-offs.", styles, doc_width / 2 - 12),
        card("Full-stack range", "I have shipped across React, TypeScript, Node.js, GraphQL, browser extensions, real-time transport, and AI workflows.", styles, doc_width / 2 - 12),
        card("Leverage mindset", "I invest in shared contracts, better build tooling, architecture patterns, and reliability systems that compound over time.", styles, doc_width / 2 - 12),
    ]
    story.append(two_column_table(why_cards, doc_width / 2 - 6))
    story.append(Spacer(1, 14))

    story.extend(section_header("Selected Impact", "Quantified results from product-heavy engineering work.", styles))
    metrics = [
        metric_card("97%", "Faster dev startup at KYC", "Migrated CRA to Vite and reduced local startup time from about 15s to 0.4s.", styles, doc_width / 2 - 6),
        metric_card("80%", "Fewer streaming failures", "Reduced disconnect-related failures by moving AI delivery to SSE with better retry behavior.", styles, doc_width / 2 - 6),
        metric_card("<200ms", "First-token latency", "Improved perceived responsiveness for classroom-facing AI generation flows.", styles, doc_width / 2 - 6),
        metric_card("50%", "Faster onboarding", "Shared monorepo contracts and standards materially improved alignment and onboarding efficiency.", styles, doc_width / 2 - 6),
    ]
    story.append(two_column_table(metrics, doc_width / 2 - 6))
    story.append(Spacer(1, 14))

    story.extend(section_header("Flagship Case Study", "Colleague AI: a 0-to-1 product system built for reliability inside real workflows.", styles))
    story.append(
        Paragraph(
            "Colleague AI was a K-12 product for lesson planning, classroom activities, and AI-assisted grading. The product problem was not just to add AI, "
            "but to make it dependable inside existing LMS workflows and under real school network conditions. I owned the technical foundation across frontend, "
            "backend, browser extension, workers, and provider integration.",
            styles["BodyLarge"],
        )
    )
    story.append(
        Paragraph(
            "<b>Key architecture decisions</b>: shared TypeScript contracts in a monorepo; provider-agnostic routing across OpenAI, Anthropic, Bedrock, and Gemini; "
            "SSE-first streaming for resilient one-way AI delivery; BullMQ plus Redis for long-running asynchronous work.",
            styles["BodyLarge"],
        )
    )
    story.append(
        Paragraph(
            "<b>Why it matters</b>: this is the way I like to work. Start from a real user problem, identify the brittle parts of the experience, invest in the right "
            "abstractions, and ship across the full stack so the product gets better now and later.",
            styles["BodyLarge"],
        )
    )
    story.append(Spacer(1, 8))

    story.extend(section_header("Experience", "Recent roles with the clearest signal for Ashby.", styles))
    experience_blocks = [
        KeepTogether(
            [
                Paragraph("Know Your Customer | Head of Frontend and Senior Frontend Engineer", styles["CardTitle"]),
                Paragraph("Jul 2022 - Present | Ireland", styles["Meta"]),
                Paragraph(
                    "Leading frontend architecture for an enterprise KYC/AML platform used by global financial institutions. "
                    "I partner closely with product, design, and backend teams on complex workflows, data visualization, and real-time collaboration.",
                    styles["CardBody"],
                ),
            ]
        ),
        KeepTogether(
            [
                Paragraph("Colleague AI | Foundational Technical Owner / Hands-on Technical Lead", styles["CardTitle"]),
                Paragraph("2022 - 2026 | Remote", styles["Meta"]),
                Paragraph(
                    "Built the technical foundation of a multi-module AI education platform spanning React frontend, Node.js backend, browser extension, "
                    "AI worker, and batch pipelines. I owned the highest-risk architectural decisions and execution paths.",
                    styles["CardBody"],
                ),
            ]
        ),
        KeepTogether(
            [
                Paragraph("Trendalytics | Senior Frontend Engineer", styles["CardTitle"]),
                Paragraph("Jan 2018 - Jul 2020 | China", styles["Meta"]),
                Paragraph(
                    "Built data-heavy user interfaces for retail forecasting and predictive trend analysis, with a strong emphasis on product usability and trust.",
                    styles["CardBody"],
                ),
            ]
        ),
    ]
    for block in experience_blocks:
        story.append(block)
        story.append(Spacer(1, 8))

    story.append(PageBreak())
    story.extend(section_header("Recommendations", "Full recommendations included for credibility, not excerpts.", styles))
    recommendation_width = doc_width
    recommendations = [
        (
            "Cece Lee Arnold",
            "GTM @ chord | revenue leader | former CEO @ Trendalytics",
            "August 9, 2022 | Cece managed Chi directly",
            [
                "ShengXing was a great employee and always tried his best to fulfill requirements and understand the business use case he was working on. "
                "He also has his own ideas and viewpoints, which is a great trait for someone who wants input and not just execution.",
                "Best of luck!",
            ],
        ),
        (
            "Rui Min",
            "Principal Machine Learning Engineer, Comcast",
            "June 24, 2020 | Rui managed Chi directly",
            [
                "We worked together on bringing up a new startup company. Chi is very talented, knowledgeable and hard-working; always willing to put in the extra hours to meet deadlines when the situation demanded it. "
                "He was a pleasure to work with and got along well with everyone in the team. He also took on the challenge to build a system that can convert D&D UI into responsive pages and the results were amazing.",
                "I highly recommend him.",
            ],
        ),
        (
            "Jian (Kevin) He",
            "Co-Founder at Colleague AI",
            "June 16, 2020 | Jian (Kevin) managed Chi directly",
            [
                "ShengXing worked for me as a Senior Software Engineer since 2018. His responsibilities included frontend/backend development and DevOps (YES! A fullstack master). "
                "ShengXing proved himself to be an invaluable team member with his solid problem solving and technical skills. Rest of team was always impressed by his ability to not only complete the task ahead of schedule but also offer better alternative solutions and work seamless with business team to refine the requirements. "
                "ShengXing takes his work very seriously and keep learning latest technologies. He would be an asset to have on any team. Highly recommend!"
            ],
        ),
    ]

    for item in recommendations:
        story.append(quote_card(*item, styles, recommendation_width))
        story.append(Spacer(1, 10))

    story.extend(section_header("Core Stack And Working Style", "Typed systems, practical abstractions, and customer-centered execution.", styles))
    stack_rows = [
        [
            Paragraph("<b>Build</b><br/>React, TypeScript, Node.js, GraphQL, Vite, Redux Toolkit", styles["CardBody"]),
            Paragraph("<b>Integrate</b><br/>OpenAI, Anthropic, Gemini, Bedrock, SSE, Redis, BullMQ", styles["CardBody"]),
        ],
        [
            Paragraph("<b>Operate</b><br/>Testing strategy, build systems, code quality, architecture docs, developer experience", styles["CardBody"]),
            Paragraph("<b>Working style</b><br/>Own the problem, clarify trade-offs, communicate deliberately, invest in leverage", styles["CardBody"]),
        ],
    ]
    stack_table = Table(stack_rows, colWidths=[doc_width / 2 - 6, doc_width / 2 - 6])
    stack_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), SURFACE_SOFT),
                ("BOX", (0, 0), (-1, -1), 0.75, LINE),
                ("INNERGRID", (0, 0), (-1, -1), 0.75, LINE),
                ("LEFTPADDING", (0, 0), (-1, -1), 12),
                ("RIGHTPADDING", (0, 0), (-1, -1), 12),
                ("TOPPADDING", (0, 0), (-1, -1), 12),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
            ]
        )
    )
    story.append(stack_table)
    story.append(Spacer(1, 12))
    story.append(
        Paragraph(
            '<font color="#0f9f6e"><b>Export note:</b></font> The matching SPA is available at <b>html/ashby-resume.html</b>. '
            "This PDF is a dedicated print-optimized companion, not a raw webpage screenshot.",
            styles["BodySmall"],
        )
    )
    return story


def main():
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(OUTPUT_PATH),
        pagesize=A4,
        leftMargin=15 * mm,
        rightMargin=15 * mm,
        topMargin=16 * mm,
        bottomMargin=14 * mm,
        title="Bruce Chi - Ashby Resume",
        author="Bruce Chi",
    )
    styles = build_styles()
    story = build_story(styles, doc.width)
    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    print(f"Wrote {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
