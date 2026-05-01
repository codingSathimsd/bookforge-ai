"""
PDF Generator - VisionX BookForge AI
Converts book content text files into KDP-ready PDFs using ReportLab.
KDP specs: 6x9 inches, 300 DPI, embedded fonts.
"""

import os
import json
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Image as RLImage
from reportlab.platypus.flowables import HRFlowable

with open("config.json") as f:
    CONFIG = json.load(f)

# KDP standard sizes (in inches → points)
BOOK_SIZES = {
    "kids_story":     (8.5 * inch, 8.5 * inch),
    "coloring_book":  (8.5 * inch, 11.0 * inch),
    "notebook":       (8.5 * inch, 11.0 * inch),
    "nonfiction":     (6.0 * inch, 9.0 * inch),
    "journal":        (6.0 * inch, 9.0 * inch),
    "activity_book":  (8.5 * inch, 11.0 * inch),
    "class_book":     (8.5 * inch, 11.0 * inch),
}

def get_brand_colors(brand):
    cfg = CONFIG["brands"].get(brand, list(CONFIG["brands"].values())[0])
    primary = cfg["cover_colors"]["primary"].lstrip("#")
    accent = cfg["cover_colors"]["accent"].lstrip("#")
    def hex_to_color(h):
        return colors.HexColor(f"#{h}")
    return hex_to_color(primary), hex_to_color(accent)

def build_styles(brand):
    primary_color, accent_color = get_brand_colors(brand)
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "BookTitle",
        parent=styles["Title"],
        fontSize=28,
        textColor=primary_color,
        spaceAfter=20,
        alignment=TA_CENTER,
        fontName="Helvetica-Bold",
    )
    chapter_style = ParagraphStyle(
        "ChapterHead",
        parent=styles["Heading1"],
        fontSize=18,
        textColor=primary_color,
        spaceBefore=24,
        spaceAfter=12,
        fontName="Helvetica-Bold",
    )
    body_style = ParagraphStyle(
        "Body",
        parent=styles["Normal"],
        fontSize=11,
        leading=18,
        spaceAfter=8,
        alignment=TA_JUSTIFY,
        fontName="Helvetica",
    )
    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        fontSize=14,
        textColor=accent_color,
        spaceAfter=16,
        alignment=TA_CENTER,
        fontName="Helvetica",
    )
    author_style = ParagraphStyle(
        "Author",
        parent=styles["Normal"],
        fontSize=13,
        spaceAfter=40,
        alignment=TA_CENTER,
        fontName="Helvetica",
    )
    page_label_style = ParagraphStyle(
        "PageLabel",
        parent=styles["Normal"],
        fontSize=9,
        textColor=colors.grey,
        alignment=TA_CENTER,
    )

    return {
        "title": title_style,
        "chapter": chapter_style,
        "body": body_style,
        "subtitle": subtitle_style,
        "author": author_style,
        "page_label": page_label_style,
    }

def parse_content(content_text):
    """Parse raw content text into structured sections."""
    lines = content_text.split("\n")
    sections = []
    current_section = {"type": "body", "text": []}

    for line in lines:
        line = line.strip()
        if not line:
            if current_section["text"]:
                sections.append(current_section)
                current_section = {"type": "body", "text": []}
            continue

        # Detect chapter headings
        if line.startswith("CHAPTER ") or line.startswith("Chapter ") or line.startswith("UNIT "):
            if current_section["text"]:
                sections.append(current_section)
            current_section = {"type": "chapter", "text": [line]}
            sections.append(current_section)
            current_section = {"type": "body", "text": []}

        elif line.startswith("PAGE ") and line[5:8].strip().rstrip(":").isdigit():
            if current_section["text"]:
                sections.append(current_section)
            current_section = {"type": "page_label", "text": [line]}
            sections.append(current_section)
            current_section = {"type": "body", "text": []}

        elif line.startswith("[ILLUSTRATION:"):
            if current_section["text"]:
                sections.append(current_section)
            sections.append({"type": "illustration", "text": [line]})
            current_section = {"type": "body", "text": []}

        elif line.isupper() and len(line) > 5 and len(line) < 80:
            if current_section["text"]:
                sections.append(current_section)
            current_section = {"type": "chapter", "text": [line]}
            sections.append(current_section)
            current_section = {"type": "body", "text": []}

        else:
            current_section["text"].append(line)

    if current_section["text"]:
        sections.append(current_section)

    return sections

def create_pdf(book_id, book_type, brand, title, author, subtitle, content_text, cover_path=None):
    """Generate a complete KDP-ready PDF."""
    os.makedirs("books/final_pdf", exist_ok=True)
    pdf_path = f"books/final_pdf/{book_id}.pdf"

    page_size = BOOK_SIZES.get(book_type, (6.0 * inch, 9.0 * inch))
    margin = 0.75 * inch

    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=page_size,
        leftMargin=margin,
        rightMargin=margin,
        topMargin=margin,
        bottomMargin=margin,
        title=title,
        author=author,
        subject=subtitle,
    )

    styles = build_styles(brand)
    primary_color, accent_color = get_brand_colors(brand)
    story = []

    # ── Cover page ────────────────────────────────────────────────────────────
    if cover_path and os.path.exists(cover_path):
        try:
            cover_img = RLImage(cover_path, width=page_size[0] - 2 * margin, height=page_size[1] - 2 * margin)
            story.append(cover_img)
            story.append(PageBreak())
        except:
            pass

    # ── Title page ────────────────────────────────────────────────────────────
    story.append(Spacer(1, 1.5 * inch))
    story.append(Paragraph(title, styles["title"]))
    story.append(Spacer(1, 0.3 * inch))
    if subtitle:
        story.append(Paragraph(subtitle, styles["subtitle"]))
    story.append(Spacer(1, 0.5 * inch))
    story.append(HRFlowable(width="60%", thickness=2, color=accent_color, hAlign="CENTER"))
    story.append(Spacer(1, 0.5 * inch))
    story.append(Paragraph(f"by {author}", styles["author"]))
    story.append(Spacer(1, 0.3 * inch))
    story.append(Paragraph(brand, styles["subtitle"]))
    story.append(PageBreak())

    # ── Copyright page ────────────────────────────────────────────────────────
    from datetime import datetime
    year = datetime.now().year
    copyright_text = f"""
Copyright © {year} {author}<br/>
All rights reserved. No part of this publication may be reproduced,
distributed, or transmitted in any form or by any means without
prior written permission from the publisher.<br/><br/>
Published by {brand} — VisionX Books<br/><br/>
First Edition. Printed and distributed via Amazon KDP,
Google Play Books, and Draft2Digital.<br/><br/>
<b>No refund policy applies to digital products.</b>
All sales are final on digital editions.
"""
    story.append(Spacer(1, 1 * inch))
    story.append(Paragraph(copyright_text, styles["body"]))
    story.append(PageBreak())

    # ── Main content ──────────────────────────────────────────────────────────
    sections = parse_content(content_text)

    for section in sections:
        text = " ".join(section["text"]).strip()
        if not text:
            continue

        if section["type"] == "chapter":
            story.append(Spacer(1, 0.3 * inch))
            story.append(Paragraph(text, styles["chapter"]))
            story.append(HRFlowable(width="100%", thickness=1, color=primary_color))
            story.append(Spacer(1, 0.1 * inch))

        elif section["type"] == "page_label":
            story.append(Spacer(1, 0.2 * inch))
            story.append(Paragraph(text, styles["page_label"]))

        elif section["type"] == "illustration":
            illus_text = text.replace("[ILLUSTRATION:", "✦ Illustration:").replace("]", "")
            illus_style = ParagraphStyle(
                "Illus",
                parent=styles["body"],
                textColor=accent_color,
                fontSize=9,
                fontName="Helvetica-Oblique",
            )
            story.append(Paragraph(illus_text, illus_style))
            story.append(Spacer(1, 0.1 * inch))

        else:
            story.append(Paragraph(text, styles["body"]))

    # ── Back page ─────────────────────────────────────────────────────────────
    story.append(PageBreak())
    story.append(Spacer(1, 1 * inch))
    story.append(Paragraph("About the Publisher", styles["chapter"]))
    about_text = f"""
{brand} is an imprint of VisionX Books, dedicated to publishing
high-quality books that educate, inspire, and entertain readers of all ages.
We publish across Amazon KDP, Google Play Books, Smashwords, and Draft2Digital.<br/><br/>
Find more books by {author} and other VisionX authors on Amazon.
"""
    story.append(Paragraph(about_text, styles["body"]))

    # Build PDF
    doc.build(story)
    print(f"[PDF] ✅ PDF created: {pdf_path}")
    return pdf_path
