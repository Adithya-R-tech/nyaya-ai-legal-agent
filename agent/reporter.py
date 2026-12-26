from datetime import datetime
from io import BytesIO
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor


def generate_case_brief_docx(
    case_title: str,
    court_level: str,
    client_side: str,
    law_framework: str,
    intake_text: str,
    analysis_text: str,
    research_text: str,
) -> bytes:
    """
    Generates a clean, formatted Word (.docx) Case Brief combining:
    1. Translated Intake & OCR Summary
    2. Timeline, Contradictions & Cross-Examination Questions
    3. Applicable Laws (BNS/IPC) & Research Brief
    Returns the .docx file as bytes ready for Streamlit download_button.
    """
    doc = Document()

    # Document Title Header
    title = doc.add_heading("NYAYAAI — ADVOCATE CASE BRIEF", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in title.runs:
        run.font.color.rgb = RGBColor(11, 21, 40)  # Deep Judicial Navy

    subtitle = doc.add_paragraph(
        f"Prepared on: {datetime.now().strftime('%d %B %Y, %I:%M %p')}"
    )
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.runs[0].font.size = Pt(9.5)
    subtitle.runs[0].font.color.rgb = RGBColor(100, 116, 139)

    doc.add_paragraph("")

    # Case Metadata Table
    table = doc.add_table(rows=4, cols=2)
    table.style = "Light Grid Accent 1"
    meta_rows = [
        ("Case Title / Ref No.", case_title or "Untitled Case"),
        ("Court / Jurisdiction", court_level),
        ("Representing Side", client_side),
        ("Criminal Code Framework", law_framework),
    ]
    for row_idx, (label, val) in enumerate(meta_rows):
        table.cell(row_idx, 0).text = label
        table.cell(row_idx, 1).text = val
        table.cell(row_idx, 0).paragraphs[0].runs[0].bold = True

    doc.add_paragraph("")

    def _add_section(heading_text: str, content_text: str):
        heading = doc.add_heading(heading_text, level=1)
        for run in heading.runs:
            run.font.color.rgb = RGBColor(184, 134, 11)  # Judicial Gold
        for line in (content_text or "").splitlines():
            clean_line = line.strip()
            if not clean_line:
                doc.add_paragraph("")
            elif clean_line.startswith("### "):
                doc.add_heading(clean_line.replace("### ", ""), level=3)
            elif clean_line.startswith("## "):
                doc.add_heading(clean_line.replace("## ", ""), level=2)
            elif clean_line.startswith(("- ", "* ")):
                doc.add_paragraph(clean_line[2:], style="List Bullet")
            else:
                doc.add_paragraph(clean_line.replace("**", ""))

    # Add 3 Core Sections
    _add_section("1. Case Analysis, Timeline & Cross-Examination", analysis_text)
    doc.add_page_break()
    _add_section("2. Applicable Laws & Precedent Research", research_text)
    doc.add_page_break()
    _add_section("3. Vernacular Intake & Translated Record", intake_text)

    # Disclaimer Footer
    doc.add_paragraph("")
    disc = doc.add_paragraph(
        "Note: This brief is AI-assisted draft research for internal advocate review. "
        "Please verify all citations, statutory provisions, and OCR transcriptions against original court records."
    )
    disc.runs[0].italic = True
    disc.runs[0].font.size = Pt(8.5)
    disc.runs[0].font.color.rgb = RGBColor(100, 116, 139)

    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()