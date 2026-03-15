import sys
from datetime import datetime
from pathlib import Path

from pypdf import PdfReader
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak


def extract_text(pdf_path: Path) -> str:
    reader = PdfReader(str(pdf_path))
    chunks: list[str] = []
    for page in reader.pages:
        text = page.extract_text() or ""
        chunks.append(text.strip())
    return "\n\n".join(chunk for chunk in chunks if chunk)


def _add_paragraphs(story, text: str, style):
    for block in [b for b in text.split("\n\n") if b.strip()]:
        story.append(Paragraph(block.replace("\n", "<br/>"), style))
        story.append(Spacer(1, 6))


def build_report(
    ddr_path: Path,
    sample_report_path: Path,
    thermal_images_path: Path,
    output_pdf: Path,
) -> None:
    # We mainly use DDR to copy the high-level structure (sections 1–5),
    # but we fill content from sample inspection report + thermal images.
    _ = extract_text(ddr_path)  # kept for future use if needed
    sample_text = extract_text(sample_report_path)
    thermal_text = extract_text(thermal_images_path)

    styles = getSampleStyleSheet()
    title_style = styles["Title"]
    h1 = styles["Heading1"]
    h2 = styles["Heading2"]
    body = styles["BodyText"]

    story = []

    # ------------------------------------------------------------------
    # Cover / first page – similar idea to Main DDR
    # ------------------------------------------------------------------
    today = datetime.now().strftime("%d-%m-%Y")
    story.append(Paragraph("DETAILED DIAGNOSIS REPORT", title_style))
    story.append(Spacer(1, 18))
    story.append(Paragraph(f"Report Generated: {today}", body))
    story.append(Spacer(1, 12))
    story.append(
        Paragraph(
            "This report is generated automatically based on the inspection form "
            "and thermal imaging data provided.",
            body,
        )
    )
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # SECTION 1 – INTRODUCTION
    # ------------------------------------------------------------------
    story.append(Paragraph("SECTION 1 INTRODUCTION", h1))
    story.append(Spacer(1, 8))

    story.append(Paragraph("1.1 BACKGROUND:", h2))
    story.append(Spacer(1, 4))
    story.append(
        Paragraph(
            "The purpose of this report is to provide a detailed diagnosis of leakage, dampness, "
            "and related defects based on the latest inspection and thermal imaging exercise.",
            body,
        )
    )
    story.append(Spacer(1, 10))

    story.append(Paragraph("1.2 OBJECTIVE OF THE HEALTH ASSESSMENT", h2))
    story.append(Spacer(1, 4))
    story.append(
        Paragraph(
            "• Detect and document observable defects affecting the building envelope and internal finishes.<br/>"
            "• Prioritise repairs based on severity and risk to structure and occupants.<br/>"
            "• Provide a technical basis for budgeting, planning and executing waterproofing and repair works.",
            body,
        )
    )
    story.append(Spacer(1, 10))

    story.append(Paragraph("1.3 SCOPE OF WORK:", h2))
    story.append(Spacer(1, 4))
    story.append(
        Paragraph(
            "Visual inspection of impacted areas, review of inspection checklist data, and review of "
            "thermal images indicating temperature anomalies and moisture-related behaviour.",
            body,
        )
    )
    story.append(Spacer(1, 10))

    story.append(Paragraph("1.4 TOOLS USED DURING VISUAL INSPECTION", h2))
    story.append(Spacer(1, 4))
    story.append(
        Paragraph(
            "Standard inspection tools (visual checklist, camera) and infrared thermography device "
            "as per thermal reference document.",
            body,
        )
    )
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # SECTION 2 – GENERAL INFORMATION (from Sample Report)
    # ------------------------------------------------------------------
    story.append(Paragraph("SECTION 2 GENERAL INFORMATION", h1))
    story.append(Spacer(1, 8))
    story.append(Paragraph("2.1 CLIENT & INSPECTION DETAILS", h2))
    story.append(Spacer(1, 4))

    # Use the first part of the sample report where high-level info lives.
    first_block = sample_text.split("\n\n")[0] if sample_text else ""
    if first_block:
        _add_paragraphs(story, first_block, body)
    else:
        story.append(Paragraph("Inspection metadata not available in source documents.", body))
        story.append(Spacer(1, 6))

    story.append(Spacer(1, 10))
    story.append(Paragraph("2.2 DESCRIPTION OF SITE", h2))
    story.append(Spacer(1, 4))
    story.append(
        Paragraph(
            "Site description and basic property information are based on the inspection form "
            "content (property type, floors, previous audits and repairs).",
            body,
        )
    )
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # SECTION 3 – VISUAL OBSERVATION AND READINGS
    # (primarily from Sample Report summary and checklists)
    # ------------------------------------------------------------------
    story.append(Paragraph("SECTION 3 VISUAL OBSERVATION AND READINGS", h1))
    story.append(Spacer(1, 8))

    story.append(Paragraph("3.1 SOURCES OF LEAKAGE – SUMMARY", h2))
    story.append(Spacer(1, 4))
    story.append(
        Paragraph(
            "Summary of negative and positive side inputs as reported in the inspection form. "
            "The following text is extracted from the sample inspection report:",
            body,
        )
    )
    story.append(Spacer(1, 8))
    _add_paragraphs(story, sample_text, body)
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # SECTION 4 – ANALYSIS & SUGGESTIONS
    # ------------------------------------------------------------------
    story.append(Paragraph("SECTION 4 ANALYSIS & SUGGESTIONS", h1))
    story.append(Spacer(1, 8))

    story.append(Paragraph("4.1 ACTIONS REQUIRED & SUGGESTED THERAPIES", h2))
    story.append(Spacer(1, 4))
    story.append(
        Paragraph(
            "Based on the observed dampness, leakage paths and external wall condition, the following "
            "general actions are typically required:<br/>"
            "• Repair or replace failed waterproofing at bathrooms, balconies and terraces.<br/>"
            "• Treat cracks on external walls and terrace screed before repainting.<br/>"
            "• Address plumbing leakages contributing to continuous dampness.<br/>"
            "• Restore damaged plaster and finishes after sources of moisture are controlled.",
            body,
        )
    )
    story.append(Spacer(1, 10))

    story.append(Paragraph("4.2 FURTHER POSSIBILITIES DUE TO DELAYED ACTION", h2))
    story.append(Spacer(1, 4))
    story.append(
        Paragraph(
            "Delayed action can result in progressive deterioration of plaster, corrosion of reinforcement, "
            "and widening of cracks, ultimately increasing repair scope and cost.",
            body,
        )
    )
    story.append(Spacer(1, 10))

    story.append(Paragraph("4.3 SUMMARY TABLE", h2))
    story.append(Spacer(1, 4))
    story.append(
        Paragraph(
            "Refer to the summary table extracted from the inspection form for mapping of impacted "
            "areas (negative side) to exposed areas (positive side).",
            body,
        )
    )
    story.append(Spacer(1, 10))

    story.append(Paragraph("4.4 THERMAL REFERENCES FOR NEGATIVE SIDE INPUTS", h2))
    story.append(Spacer(1, 4))
    story.append(
        Paragraph(
            "The following thermal readings summarise temperature variations at inspected locations "
            "and help to identify moisture-affected zones:",
            body,
        )
    )
    story.append(Spacer(1, 8))
    _add_paragraphs(story, thermal_text, body)
    story.append(PageBreak())

    # ------------------------------------------------------------------
    # SECTION 5 – LIMITATION AND PRECAUTION NOTE
    # ------------------------------------------------------------------
    story.append(Paragraph("SECTION 5 LIMITATION AND PRECAUTION NOTE", h1))
    story.append(Spacer(1, 8))
    story.append(
        Paragraph(
            "This report is based on visual observation and non‑destructive assessment of readily "
            "accessible areas at the time of inspection. Hidden elements, intermittent defects and "
            "future changes in use or exposure conditions may alter the actual behaviour of the "
            "structure. Specialist structural or MEP review is recommended where significant defects, "
            "structural cracks or safety concerns are suspected.",
            body,
        )
    )

    doc = SimpleDocTemplate(str(output_pdf), pagesize=A4)
    doc.build(story)


def main(argv: list[str]) -> None:
    if len(argv) != 4:
        print(
            "Usage:\n"
            "  python build_report.py "
            "\"C:\\Users\\rajsa\\OneDrive\\Desktop\\Report_Builder\\Main DDR.pdf\" "
            "\"C:\\Users\\rajsa\\OneDrive\\Desktop\\Report_Builder\\Sample Report.pdf\" "
            "\"C:\\Users\\rajsa\\OneDrive\\Desktop\\Report_Builder\\Thermal Images.pdf\" "
            "\"C:\\Users\\rajsa\\OneDrive\\Desktop\\Report_Builder\\Final_Report.pdf\""
        )
        sys.exit(1)

    ddr_path = Path(argv[0])
    sample_report_path = Path(argv[1])
    thermal_images_path = Path(argv[2])
    output_pdf = Path(argv[3])

    build_report(ddr_path, sample_report_path, thermal_images_path, output_pdf)
    print(f"Report written to: {output_pdf}")


if __name__ == "__main__":
    main(sys.argv[1:])

