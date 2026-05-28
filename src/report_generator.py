# src/report_generator.py
"""
report_generator.py  — Fixed layout version
--------------------------------------------
Changes from previous version:
  - Info table col widths recalculated to prevent overflow
  - Summary table rebalanced — equal width stat boxes
  - Signature block uses Spacer rows instead of \\n for proper line spacing
  - CONFIDENTIAL removed from footer
  - Default operator name is Zafar
"""

import io
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph,
    Spacer, HRFlowable
)

# ── COLOUR PALETTE ─────────────────────────────────────────────────────────────
COLOR_DARK_BLUE  = colors.HexColor("#1E3A8A")
COLOR_MID_BLUE   = colors.HexColor("#2563EB")
COLOR_LIGHT_BLUE = colors.HexColor("#DBEAFE")
COLOR_PASS_GREEN = colors.HexColor("#16A34A")
COLOR_FAIL_RED   = colors.HexColor("#DC2626")
COLOR_PASS_BG    = colors.HexColor("#F0FDF4")
COLOR_FAIL_BG    = colors.HexColor("#FEF2F2")
COLOR_ROW_ALT    = colors.HexColor("#F8FAFC")
COLOR_BORDER     = colors.HexColor("#CBD5E1")
COLOR_WHITE      = colors.white
COLOR_BLACK      = colors.HexColor("#0F172A")
COLOR_GREY       = colors.HexColor("#64748B")

# ── PAGE GEOMETRY ──────────────────────────────────────────────────────────────
# A4 = 210mm wide. Margins = 20mm each side → usable width = 170mm exactly.
# All table colWidths must sum to 170mm.
PAGE_W = 170 * mm


def _style(name, **kwargs):
    """Shorthand for creating a ParagraphStyle."""
    return ParagraphStyle(name, **kwargs)


def generate_pdf_report(report,
                        equipment_id: str = "SIM-SENSOR-001",
                        operator: str = "Zafar") -> bytes:
    """
    Generates a professional A4 PDF test report.

    Returns bytes ready for st.download_button().
    """

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=20*mm, rightMargin=20*mm,
        topMargin=20*mm,  bottomMargin=20*mm,
        title="Sensor Validation Test Report",
        author="IoT Sensor Monitor Pro",
    )

    # ── SHARED STYLES ──────────────────────────────────────────────────────────
    s_title    = _style("sTitle",    fontSize=16, fontName="Helvetica-Bold",
                         textColor=COLOR_WHITE,      alignment=TA_CENTER)
    s_subtitle = _style("sSubtitle", fontSize=9,  fontName="Helvetica",
                         textColor=COLOR_LIGHT_BLUE, alignment=TA_CENTER)
    s_section  = _style("sSection",  fontSize=10, fontName="Helvetica-Bold",
                         textColor=COLOR_DARK_BLUE,  spaceBefore=4, spaceAfter=2)
    s_label    = _style("sLabel",    fontSize=8,  fontName="Helvetica-Bold",
                         textColor=COLOR_GREY)
    s_body     = _style("sBody",     fontSize=8,  fontName="Helvetica",
                         textColor=COLOR_BLACK)
    s_body_c   = _style("sBodyC",    fontSize=8,  fontName="Helvetica",
                         textColor=COLOR_BLACK,      alignment=TA_CENTER)
    s_footer   = _style("sFooter",   fontSize=7,  fontName="Helvetica",
                         textColor=COLOR_GREY,       alignment=TA_CENTER)

    story = []

    # ── 1. HEADER BANNER ───────────────────────────────────────────────────────
    header_table = Table(
        [[Paragraph("SENSOR VALIDATION TEST REPORT", s_title)]],
        colWidths=[PAGE_W]
    )
    header_table.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,-1), COLOR_DARK_BLUE),
        ("TOPPADDING",    (0,0), (-1,-1), 10),
        ("BOTTOMPADDING", (0,0), (-1,-1), 8),
        ("LEFTPADDING",   (0,0), (-1,-1), 8),
    ]))
    story.append(header_table)

    subtitle_table = Table(
        [[Paragraph("IoT Sensor Monitor Pro  \u2022  Automated Test &amp; Measurement System", s_subtitle)]],
        colWidths=[PAGE_W]
    )
    subtitle_table.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,-1), COLOR_MID_BLUE),
        ("TOPPADDING",    (0,0), (-1,-1), 4),
        ("BOTTOMPADDING", (0,0), (-1,-1), 4),
    ]))
    story.append(subtitle_table)
    story.append(Spacer(1, 5*mm))

    # ── 2. DOCUMENT INFO TABLE ─────────────────────────────────────────────────
    # Total = 170mm. Split: label 30 | value 52 | label 28 | value 60
    # The rightmost value column is widest to fit "IoT Sensor Monitor Pro v1.0"
    IW = [30*mm, 52*mm, 28*mm, 60*mm]

    info_data = [
        # Row 0 — section heading spanning all 4 cols
        [Paragraph("DOCUMENT INFORMATION", s_section), "", "", ""],
        # Rows 1-4 — label / value pairs
        [Paragraph("Equipment ID:",        s_label), Paragraph(equipment_id,                              s_body),
         Paragraph("Report Date:",         s_label), Paragraph(datetime.now().strftime("%Y-%m-%d"),       s_body)],
        [Paragraph("Test Standard:",       s_label), Paragraph("ISO 10816 / Internal Spec Rev 1.0",      s_body),
         Paragraph("Report Time:",         s_label), Paragraph(datetime.now().strftime("%H:%M:%S"),       s_body)],
        [Paragraph("Operator:",            s_label), Paragraph(operator,                                  s_body),
         Paragraph("Test Cases:",          s_label), Paragraph(f"{report.total_tests} cases executed",   s_body)],
        [Paragraph("Sequence Run At:",     s_label), Paragraph(report.run_timestamp,                     s_body),
         Paragraph("Software:",            s_label), Paragraph("IoT Sensor Monitor Pro v1.0",            s_body)],
    ]

    info_table = Table(info_data, colWidths=IW)
    info_table.setStyle(TableStyle([
        ("SPAN",          (0,0), (3,0)),
        ("BACKGROUND",    (0,0), (3,0), COLOR_LIGHT_BLUE),
        ("LINEBELOW",     (0,0), (3,0), 1,   COLOR_DARK_BLUE),
        ("TOPPADDING",    (0,0), (-1,-1), 3),
        ("BOTTOMPADDING", (0,0), (-1,-1), 3),
        ("LEFTPADDING",   (0,0), (-1,-1), 4),
        ("RIGHTPADDING",  (0,0), (-1,-1), 4),
        ("GRID",          (0,1), (-1,-1), 0.3, COLOR_BORDER),
        ("ROWBACKGROUNDS",(0,1), (-1,-1), [COLOR_WHITE, COLOR_ROW_ALT]),
        ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 5*mm))

    # ── 3. OVERALL RESULT SUMMARY ──────────────────────────────────────────────
    # Layout: [OVERALL RESULT box 70mm] [PASS 33mm] [FAIL 33mm] [PASS RATE 34mm]
    # Total = 170mm
    overall_color = COLOR_PASS_GREEN if report.overall_result == "PASS" else COLOR_FAIL_RED
    overall_bg    = COLOR_PASS_BG    if report.overall_result == "PASS" else COLOR_FAIL_BG
    result_symbol = "\u2713  PASS" if report.overall_result == "PASS" else "\u2717  FAIL"

    SW = [70*mm, 33*mm, 33*mm, 34*mm]

    s_result_big = _style("sResBig", fontSize=18, fontName="Helvetica-Bold",
                           textColor=overall_color, alignment=TA_CENTER)
    s_stat_hdr   = _style("sStatH",  fontSize=8,  fontName="Helvetica-Bold",
                           alignment=TA_CENTER)
    s_stat_val   = _style("sStatV",  fontSize=20, fontName="Helvetica-Bold",
                           alignment=TA_CENTER)

    summary_data = [
        # Header row
        [Paragraph("OVERALL RESULT",       _style("sh0", fontSize=9, fontName="Helvetica-Bold",
                                                   textColor=COLOR_DARK_BLUE)),
         Paragraph("PASS",   _style("sh1", fontSize=8, fontName="Helvetica-Bold",
                                    textColor=COLOR_PASS_GREEN, alignment=TA_CENTER)),
         Paragraph("FAIL",   _style("sh2", fontSize=8, fontName="Helvetica-Bold",
                                    textColor=COLOR_FAIL_RED,   alignment=TA_CENTER)),
         Paragraph("PASS RATE", _style("sh3", fontSize=8, fontName="Helvetica-Bold",
                                       textColor=COLOR_GREY, alignment=TA_CENTER))],
        # Value row
        [Paragraph(result_symbol,                s_result_big),
         Paragraph(str(report.passed_tests),
                   _style("sv1", fontSize=20, fontName="Helvetica-Bold",
                           textColor=COLOR_PASS_GREEN, alignment=TA_CENTER)),
         Paragraph(str(report.failed_tests),
                   _style("sv2", fontSize=20, fontName="Helvetica-Bold",
                           textColor=COLOR_FAIL_RED, alignment=TA_CENTER)),
         Paragraph(f"{report.pass_rate:.1f}%",
                   _style("sv3", fontSize=20, fontName="Helvetica-Bold",
                           textColor=COLOR_DARK_BLUE, alignment=TA_CENTER))],
    ]

    summary_table = Table(summary_data, colWidths=SW)
    summary_table.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (0,1), overall_bg),
        ("BACKGROUND",    (1,0), (1,1), COLOR_PASS_BG),
        ("BACKGROUND",    (2,0), (2,1), COLOR_FAIL_BG),
        ("BACKGROUND",    (3,0), (3,1), COLOR_LIGHT_BLUE),
        ("BOX",           (0,0), (-1,-1), 1.5, overall_color),
        ("INNERGRID",     (0,0), (-1,-1), 0.3, COLOR_BORDER),
        ("LINEBELOW",     (0,0), (-1,0), 0.5, COLOR_BORDER),
        ("TOPPADDING",    (0,0), (-1,-1), 6),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6),
        ("LEFTPADDING",   (0,0), (-1,-1), 4),
        ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 5*mm))

    # ── 4. TEST CASE RESULTS TABLE ─────────────────────────────────────────────
    # Cols: TC ID | Description | Parameter | Min | Max | Actual | Unit | Result
    # Total = 170mm
    story.append(Paragraph("TEST CASE RESULTS", s_section))

    RW = [13*mm, 46*mm, 34*mm, 14*mm, 14*mm, 16*mm, 14*mm, 19*mm]
    # Verify: 13+46+34+14+14+16+14+19 = 170 ✓

    def th(text, center=True):
        align = TA_CENTER if center else TA_LEFT
        return Paragraph(text, _style(f"th_{text}", fontSize=7, fontName="Helvetica-Bold",
                                       textColor=COLOR_WHITE, alignment=align))

    col_headers = [
        th("TC ID"), th("Description", center=False), th("Parameter", center=False),
        th("Min"), th("Max"), th("Actual"), th("Unit"), th("Result"),
    ]
    table_data = [col_headers]

    for r in report.results:
        result_text  = "PASS" if r.passed else "FAIL"
        result_color = COLOR_PASS_GREEN if r.passed else COLOR_FAIL_RED

        def tc(text, center=True):
            align = TA_CENTER if center else TA_LEFT
            return Paragraph(str(text), _style(f"tc_{r.tc_id}_{text}",
                             fontSize=7, fontName="Helvetica",
                             textColor=COLOR_BLACK, alignment=align))

        min_str = str(r.limit_min) if r.limit_min is not None else "\u2014"
        max_str = str(r.limit_max) if r.limit_max is not None else "\u2014"

        table_data.append([
            tc(r.tc_id),
            tc(r.description, center=False),
            tc(r.parameter,   center=False),
            tc(min_str),
            tc(max_str),
            tc(r.actual),
            tc(r.unit),
            Paragraph(result_text, _style(f"res_{r.tc_id}", fontSize=7,
                      fontName="Helvetica-Bold", textColor=result_color,
                      alignment=TA_CENTER)),
        ])

    ts_cmds = [
        ("BACKGROUND",    (0,0), (-1,0), COLOR_DARK_BLUE),
        ("TOPPADDING",    (0,0), (-1,-1), 3),
        ("BOTTOMPADDING", (0,0), (-1,-1), 3),
        ("LEFTPADDING",   (0,0), (-1,-1), 3),
        ("RIGHTPADDING",  (0,0), (-1,-1), 3),
        ("GRID",          (0,0), (-1,-1), 0.3, COLOR_BORDER),
        ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
        ("BOX",           (0,0), (-1,-1), 1, COLOR_BORDER),
        ("ROWBACKGROUNDS",(0,1), (-1,-1), [COLOR_WHITE, COLOR_ROW_ALT]),
    ]
    for i, r in enumerate(report.results, start=1):
        bg = COLOR_PASS_BG if r.passed else COLOR_FAIL_BG
        ts_cmds.append(("BACKGROUND", (7, i), (7, i), bg))

    results_table = Table(table_data, colWidths=RW, repeatRows=1)
    results_table.setStyle(TableStyle(ts_cmds))
    story.append(results_table)
    story.append(Spacer(1, 5*mm))

    # ── 5. DIAGNOSTIC NOTES ────────────────────────────────────────────────────
    story.append(Paragraph("DIAGNOSTIC NOTES", s_section))

    notes_data = [
        [Paragraph("TC ID", _style("nh0", fontSize=7, fontName="Helvetica-Bold",
                                    textColor=COLOR_WHITE)),
         Paragraph("Engineering Note", _style("nh1", fontSize=7, fontName="Helvetica-Bold",
                                               textColor=COLOR_WHITE))],
    ]
    for r in report.results:
        if r.note:
            notes_data.append([
                Paragraph(r.tc_id, _style(f"nid_{r.tc_id}", fontSize=7,
                           fontName="Helvetica-Bold", textColor=COLOR_DARK_BLUE)),
                Paragraph(r.note,  _style(f"ntx_{r.tc_id}", fontSize=7,
                           fontName="Helvetica",      textColor=COLOR_BLACK)),
            ])

    notes_table = Table(notes_data, colWidths=[16*mm, 154*mm])
    notes_table.setStyle(TableStyle([
        ("BACKGROUND",    (0,0), (-1,0), COLOR_MID_BLUE),
        ("ROWBACKGROUNDS",(0,1), (-1,-1), [COLOR_WHITE, COLOR_ROW_ALT]),
        ("GRID",          (0,0), (-1,-1), 0.3, COLOR_BORDER),
        ("TOPPADDING",    (0,0), (-1,-1), 3),
        ("BOTTOMPADDING", (0,0), (-1,-1), 3),
        ("LEFTPADDING",   (0,0), (-1,-1), 4),
        ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
    ]))
    story.append(notes_table)
    story.append(Spacer(1, 8*mm))

    # ── 6. SIGNATURE BLOCK ─────────────────────────────────────────────────────
    # Fix: ReportLab Paragraph ignores \n.
    # Use a 3-row table: [labels] [blank space row] [signature lines]
    # This gives controlled vertical spacing for physical signatures.
    story.append(HRFlowable(width="100%", thickness=0.5, color=COLOR_BORDER))
    story.append(Spacer(1, 4*mm))

    s_sig_label = _style("sSigL", fontSize=8, fontName="Helvetica-Bold",
                           textColor=COLOR_GREY)
    s_sig_name  = _style("sSigN", fontSize=8, fontName="Helvetica",
                           textColor=COLOR_BLACK)
    s_sig_line  = _style("sSigLn", fontSize=9, fontName="Helvetica",
                           textColor=COLOR_GREY, alignment=TA_CENTER)

    sig_col = [40*mm, 40*mm, 40*mm, 50*mm]   # total = 170mm

    sig_data = [
        # Row 0 — labels
        [Paragraph("Tested By:",    s_sig_label),
         Paragraph("Reviewed By:",  s_sig_label),
         Paragraph("Approved By:",  s_sig_label),
         Paragraph("Date:",         s_sig_label)],
        # Row 1 — name / date value
        [Paragraph(operator,                                s_sig_name),
         Paragraph("",                                      s_sig_name),
         Paragraph("",                                      s_sig_name),
         Paragraph(datetime.now().strftime("%Y-%m-%d"),     s_sig_name)],
        # Row 2 — blank space for physical signature (12mm tall)
        [Paragraph("", s_sig_name)] * 4,
        # Row 3 — signature underlines
        [Paragraph("______________________", s_sig_line),
         Paragraph("______________________", s_sig_line),
         Paragraph("______________________", s_sig_line),
         Paragraph("",                       s_sig_line)],
    ]

    sig_table = Table(sig_data, colWidths=sig_col,
                      rowHeights=[5*mm, 5*mm, 14*mm, 5*mm])
    sig_table.setStyle(TableStyle([
        ("TOPPADDING",    (0,0), (-1,-1), 2),
        ("BOTTOMPADDING", (0,0), (-1,-1), 2),
        ("LEFTPADDING",   (0,0), (-1,-1), 4),
        ("LINEAFTER",     (0,0), (2,-1), 0.3, COLOR_BORDER),
        ("VALIGN",        (0,0), (-1,-1), "BOTTOM"),
    ]))
    story.append(sig_table)
    story.append(Spacer(1, 4*mm))

    # ── 7. FOOTER ──────────────────────────────────────────────────────────────
    # Removed CONFIDENTIAL as requested.
    story.append(HRFlowable(width="100%", thickness=0.5, color=COLOR_BORDER))
    story.append(Spacer(1, 2*mm))
    story.append(Paragraph(
        f"IoT Sensor Monitor Pro  \u2022  "
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  \u2022  "
        f"Document Control: AUTO-GENERATED",
        s_footer
    ))

    doc.build(story)
    buffer.seek(0)
    return buffer.read()
