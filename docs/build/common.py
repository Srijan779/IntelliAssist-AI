"""Shared ReportLab helpers for the report and handbook builders (Calibri look)."""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, KeepTogether, Paragraph, Preformatted, Spacer, Table, TableStyle)
from xml.sax.saxutils import escape

FONTS = Path("C:/Windows/Fonts")
for name, file in [("Cal", "calibri.ttf"), ("Cal-B", "calibrib.ttf"), ("Cal-I", "calibrii.ttf"),
                   ("Mono", "consola.ttf")]:
    pdfmetrics.registerFont(TTFont(name, str(FONTS / file)))
pdfmetrics.registerFontFamily("Cal", normal="Cal", bold="Cal-B", italic="Cal-I", boldItalic="Cal-B")

NAVY = colors.HexColor("#1F3864")
LIGHT = colors.HexColor("#EEF2FA")
GRID = colors.HexColor("#B8C2D6")

BODY = ParagraphStyle("body", fontName="Cal", fontSize=10.5, leading=15, spaceAfter=6, alignment=TA_JUSTIFY)
BODY_L = ParagraphStyle("bodyl", parent=BODY, alignment=0)
H1 = ParagraphStyle("h1", fontName="Cal-B", fontSize=19, leading=24, textColor=NAVY, spaceAfter=10)
H2 = ParagraphStyle("h2", fontName="Cal-B", fontSize=13.5, leading=18, textColor=NAVY, spaceBefore=8, spaceAfter=5)
H3 = ParagraphStyle("h3", fontName="Cal-B", fontSize=11.5, leading=15, textColor=NAVY, spaceBefore=4, spaceAfter=3)
BUL = ParagraphStyle("bul", parent=BODY_L, leftIndent=16, bulletIndent=5, spaceAfter=3)
CELL = ParagraphStyle("cell", fontName="Cal", fontSize=9.5, leading=12.5)
CELLB = ParagraphStyle("cellb", parent=CELL, fontName="Cal-B", textColor=colors.white)
CAP = ParagraphStyle("cap", fontName="Cal-I", fontSize=9, leading=12, alignment=1, spaceAfter=8, textColor=colors.HexColor("#444444"))
CODE = ParagraphStyle("code", fontName="Mono", fontSize=7.6, leading=9.6)
FRAME_W = A4[0] - 40 * mm


def P(text, style=BODY):
    return Paragraph(text, style)


def bullets(items, style=BUL):
    return [Paragraph(t, style, bulletText="•") for t in items]


def numbered(items):
    return [Paragraph(t, BUL, bulletText=f"{i}.") for i, t in enumerate(items, 1)]


def table(rows, widths, header=True, size=None):
    """rows: list of lists of strings (inline markup allowed). widths: relative numbers."""
    total = sum(widths)
    col_w = [FRAME_W * w / total for w in widths]
    data = []
    for r, row in enumerate(rows):
        data.append([Paragraph(str(c), CELLB if (header and r == 0) else CELL) for c in row])
    t = Table(data, colWidths=col_w, repeatRows=1 if header else 0)
    style = [("GRID", (0, 0), (-1, -1), 0.5, GRID), ("VALIGN", (0, 0), (-1, -1), "TOP"),
             ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
             ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]
    if header:
        style.append(("BACKGROUND", (0, 0), (-1, 0), NAVY))
    for r in range(1 if header else 0, len(rows)):
        if r % 2 == 0:
            style.append(("BACKGROUND", (0, r), (-1, r), LIGHT))
    t.setStyle(TableStyle(style))
    return t


def figure(path, caption, width=FRAME_W):
    from PIL import Image as PILImage
    w, h = PILImage.open(path).size
    img = Image(str(path), width=width, height=width * h / w)
    img.hAlign = "CENTER"
    return KeepTogether([img, Spacer(1, 3), Paragraph(caption, CAP)])


def code_block(text):
    pre = Preformatted(text, CODE)
    t = Table([[pre]], colWidths=[FRAME_W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F5F6F8")),
                           ("BOX", (0, 0), (-1, -1), 0.4, GRID), ("LEFTPADDING", (0, 0), (-1, -1), 6),
                           ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    return t


def footer_factory(left):
    def draw(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(GRID)
        canvas.line(20 * mm, 17 * mm, A4[0] - 20 * mm, 17 * mm)
        canvas.setFont("Cal", 8.5)
        canvas.setFillColor(colors.HexColor("#666666"))
        canvas.drawString(20 * mm, 12 * mm, left)
        canvas.drawRightString(A4[0] - 20 * mm, 12 * mm, f"Page {doc.page}")
        canvas.restoreState()
    return draw


esc = escape
