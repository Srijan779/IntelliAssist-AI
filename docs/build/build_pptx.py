"""Builds docs/presentation/IntelliAssist_Presentation.pptx from scratch (safe to re-run).

Run from the project root:  venv/Scripts/python.exe docs/build/build_pptx.py
Simple on purpose: one idea per slide, big text, speaker notes on every slide.
"""
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

IMG = Path("docs/build/img")
OUT = Path("docs/presentation/IntelliAssist_Presentation.pptx")

NAVY = RGBColor(0x1F, 0x38, 0x64)
INDIGO = RGBColor(0x63, 0x66, 0xF1)
LIGHT = RGBColor(0xF1, 0xF4, 0xFB)
GREY = RGBColor(0x55, 0x5E, 0x70)
GREEN = RGBColor(0x1E, 0x8E, 0x5A)
RED = RGBColor(0xC0, 0x39, 0x2B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "Calibri"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
W, H = prs.slide_width, prs.slide_height


def text(slide, x, y, w, h, content, size=20, bold=False, color=GREY, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    lines = content if isinstance(content, list) else [content]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(6)
        r = p.add_run()
        r.text = line
        r.font.size, r.font.bold, r.font.name = Pt(size), bold, FONT
        r.font.color.rgb = color
    return box


def rect(slide, x, y, w, h, fill, shape=MSO_SHAPE.RECTANGLE, line=None):
    s = slide.shapes.add_shape(shape, x, y, w, h)
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    if line:
        s.line.color.rgb = line
    else:
        s.line.fill.background()
    s.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = 0.08
    return s


def card(slide, x, y, w, h, title, body, fill=LIGHT, title_color=NAVY, body_color=GREY, tsize=22, bsize=16):
    rect(slide, x, y, w, h, fill, MSO_SHAPE.ROUNDED_RECTANGLE)
    text(slide, x + Inches(0.2), y + Inches(0.18), w - Inches(0.4), Inches(0.6), title, tsize, True, title_color)
    if body:
        text(slide, x + Inches(0.2), y + Inches(0.85), w - Inches(0.4), h - Inches(0.9), body, bsize, False, body_color)


def new_slide(title, notes, n):
    s = prs.slides.add_slide(BLANK)
    rect(s, 0, 0, W, Inches(1.05), NAVY)
    rect(s, 0, Inches(1.05), W, Inches(0.06), INDIGO)
    text(s, Inches(0.6), Inches(0.12), Inches(12), Inches(0.85), title, 34, True, WHITE, anchor=MSO_ANCHOR.MIDDLE)
    text(s, Inches(12.3), Inches(6.95), Inches(0.8), Inches(0.4), str(n), 12, False, GREY, PP_ALIGN.RIGHT)
    text(s, Inches(0.6), Inches(6.95), Inches(6), Inches(0.4), "IntelliAssist AI", 12, False, GREY)
    s.notes_slide.notes_text_frame.text = notes
    return s


def picture(slide, name, x, y, w=None, h=None):
    pic = slide.shapes.add_picture(str(IMG / name), x, y, width=w, height=h)
    pic.line.color.rgb = RGBColor(0xC9, 0xD1, 0xE3)
    pic.line.width = Pt(1)
    return pic


def style_chart(chart, colors, number_format='0.0', size=14):
    chart.has_legend = False
    chart.font.size = Pt(size)
    chart.font.name = FONT
    plot = chart.plots[0]
    plot.gap_width = 60
    plot.has_data_labels = True
    plot.data_labels.number_format = number_format
    plot.data_labels.number_format_is_linked = False
    plot.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    plot.data_labels.font.size = Pt(size + 2)
    plot.data_labels.font.bold = True
    for i, c in enumerate(colors):
        pt = plot.series[0].points[i]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = c
    chart.value_axis.has_major_gridlines = False
    chart.value_axis.visible = False
    chart.category_axis.format.line.color.rgb = RGBColor(0xC9, 0xD1, 0xE3)


# ---------------------------------------------------------------- 1 title
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, W, H, NAVY)
rect(s, 0, Inches(4.55), W, Inches(0.06), INDIGO)
text(s, Inches(0.9), Inches(1.5), Inches(11.5), Inches(1.3), "IntelliAssist AI", 66, True, WHITE)
text(s, Inches(0.9), Inches(2.9), Inches(11.5), Inches(1.2),
     "Ask questions about your own documents.\nGet answers you can check.", 30, False, RGBColor(0xD6, 0xDE, 0xF0))
text(s, Inches(0.9), Inches(4.9), Inches(11.5), Inches(1.6),
     ["Srijan Sourav  |  B.Tech Mathematics and Computing, SMVDU",
      "AI Internship, Launched Global (with Digital Hercules Innovations and IIT Patna)  |  Mentor: Shruti Ganta"],
     18, False, RGBColor(0xD6, 0xDE, 0xF0))
s.notes_slide.notes_text_frame.text = ("Introduce yourself. One sentence: IntelliAssist AI is a chatbot that answers only from "
                                       "the documents you give it, and shows where each answer came from.")

# ---------------------------------------------------------------- 2 problem
s = new_slide("The problem", "Two ways people find answers today, and why both fall short. Then the need: answers from the "
              "document that show their source.", 2)
text(s, Inches(0.8), Inches(1.5), Inches(11.7), Inches(0.8), "You have a long document and one question.", 30, True, NAVY)
card(s, Inches(0.8), Inches(2.6), Inches(5.7), Inches(2.5), "Reading everything", "Slow. It is easy to miss the answer.", tsize=26, bsize=22)
card(s, Inches(6.9), Inches(2.6), Inches(5.7), Inches(2.5), "Asking a normal chatbot",
     "It has not seen your file, so it may make things up.", tsize=26, bsize=22)
rect(s, Inches(0.8), Inches(5.5), Inches(11.8), Inches(1.0), INDIGO, MSO_SHAPE.ROUNDED_RECTANGLE)
text(s, Inches(1.0), Inches(5.5), Inches(11.4), Inches(1.0),
     "We need answers that come from the document and show where they came from.", 24, True, WHITE, anchor=MSO_ANCHOR.MIDDLE)

# ---------------------------------------------------------------- 3 solution
s = new_slide("The solution", "Upload PDF, Word or text files, then use three tools. Point at the screenshot: this is the real "
              "app, running online. Mention the light and dark theme.", 3)
card(s, Inches(0.6), Inches(1.5), Inches(5.0), Inches(1.55), "Chat", "Ask a question. Get an answer with its source.", tsize=24, bsize=17)
card(s, Inches(0.6), Inches(3.2), Inches(5.0), Inches(1.55), "Summarizer", "Short bullets, an overview, or a detailed summary.", tsize=24, bsize=17)
card(s, Inches(0.6), Inches(4.9), Inches(5.0), Inches(1.55), "Sentiment and Intent", "The tone, the purpose and the top five themes.", tsize=24, bsize=17)
picture(s, "app_empty_c.png", Inches(5.9), Inches(1.6), w=Inches(7.0))
text(s, Inches(5.9), Inches(4.45), Inches(7.0), Inches(0.5), "The live app. Built with Python and Streamlit.", 14, False, GREY, PP_ALIGN.CENTER)

# ---------------------------------------------------------------- 4 demo screenshot
s = new_slide("See it working", "Real result from a real PDF (a list of 147 student attendance records). I clicked 'Summarize this "
              "document'. The answer lists what the file contains, names the source and pages, and took about 2 seconds.", 4)
picture(s, "app_answer_c.png", Inches(0.6), Inches(1.35), w=Inches(8.4))
card(s, Inches(9.3), Inches(1.5), Inches(3.5), Inches(1.5), "Answer from the file", "Not from the internet.", tsize=20, bsize=15)
card(s, Inches(9.3), Inches(3.15), Inches(3.5), Inches(1.5), "Source shown", "Document name and pages.", tsize=20, bsize=15)
card(s, Inches(9.3), Inches(4.8), Inches(3.5), Inches(1.5), "Fast: 2.18 seconds", "On this 11-page PDF.", tsize=20, bsize=15)

# ---------------------------------------------------------------- 5 how it works
s = new_slide("How it works", "RAG means: find the right text first, then let the AI answer from that text only. Steps 1 to 3 run "
              "once when you upload. Steps 4 and 5 run for every question.", 5)
steps = [("1", "Read", "Get the text out of the files"), ("2", "Split", "Cut it into small pieces"),
         ("3", "Index", "Make it searchable"), ("4", "Find", "Pick the pieces that match the question"),
         ("5", "Answer", "AI answers from them only")]
x0, bw, gap = Inches(0.6), Inches(2.25), Inches(0.2)
for i, (n, t, d) in enumerate(steps):
    x = x0 + i * (bw + gap)
    dark = i >= 3
    rect(s, x, Inches(2.0), bw, Inches(2.6), NAVY if dark else INDIGO, MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, x, Inches(2.1), bw, Inches(0.7), n, 34, True, WHITE, PP_ALIGN.CENTER)
    text(s, x, Inches(2.8), bw, Inches(0.5), t, 26, True, WHITE, PP_ALIGN.CENTER)
    text(s, x + Inches(0.1), Inches(3.4), bw - Inches(0.2), Inches(1.1), d, 16, False, WHITE, PP_ALIGN.CENTER)
rect(s, x0, Inches(4.85), Inches(5.55), Inches(0.5), LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE)
text(s, x0, Inches(4.85), Inches(5.55), Inches(0.5), "Once, automatically, when you add files", 15, True, NAVY, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
rect(s, x0 + Inches(5.75), Inches(4.85), Inches(5.35), Inches(0.5), LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE)
text(s, x0 + Inches(5.75), Inches(4.85), Inches(5.35), Inches(0.5), "For every question", 15, True, NAVY, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
text(s, Inches(0.6), Inches(5.8), Inches(12), Inches(0.9),
     "The pieces used are shown under every answer, so you can check the answer yourself.", 22, True, NAVY, PP_ALIGN.CENTER)

# ---------------------------------------------------------------- 6 accuracy
s = new_slide("Making answers accurate", "After testing on real files I found three weaknesses and fixed them. Give one example "
              "for each if asked: a counting question, an ID lookup, a follow-up like 'which of them'.", 6)
card(s, Inches(0.6), Inches(1.6), Inches(3.9), Inches(3.9), "Better search",
     ["Looks for meaning, for exact words, and for exact IDs.", "Small files are read in full, so no row is missed."], tsize=26, bsize=19)
card(s, Inches(4.7), Inches(1.6), Inches(3.9), Inches(3.9), "Exact numbers",
     ["Counts, totals and averages are worked out by code, not guessed by the AI."], tsize=26, bsize=19)
card(s, Inches(8.8), Inches(1.6), Inches(3.9), Inches(3.9), "Remembers the chat",
     ["Follow-up questions such as \"count them once each\" work."], tsize=26, bsize=19)
text(s, Inches(0.6), Inches(5.9), Inches(12.1), Inches(0.8),
     "Rule: the AI explains. Code does the exact work.", 24, True, INDIGO, PP_ALIGN.CENTER)

# ---------------------------------------------------------------- 7 relevance chart
s = new_slide("It says \"not found\" instead of guessing", "I measured how close different questions are to the document "
              "(lower is closer). On-topic questions are far closer than off-topic ones. The cutoff of 1.75 sits between them. "
              "Vague questions like 'explain in brief' are handled separately.", 7)
cd = CategoryChartData()
cd.categories = ["On-topic\n(what causes climate change)", "Vague\n(explain in brief)", "Off-topic\n(who won the football world cup)"]
cd.add_series("Distance", (0.6, 1.7, 1.85))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.6), Inches(1.5), Inches(7.6), Inches(5.2), cd)
style_chart(gf.chart, [GREEN, RGBColor(0xE0, 0xA1, 0x1B), RED], '0.0#')
gf.chart.has_title = True
gf.chart.chart_title.text_frame.text = "Distance to the document (lower = closer)"
gf.chart.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(16)
card(s, Inches(8.5), Inches(1.7), Inches(4.3), Inches(1.9), "Cutoff = 1.75", "Closer than this: answer. Farther: say \"not found\" and do not call the AI.", tsize=22, bsize=16)
card(s, Inches(8.5), Inches(3.8), Inches(4.3), Inches(2.6), "Saves money and trust",
     "The AI is never asked about things the document does not contain.", tsize=22, bsize=16)

# ---------------------------------------------------------------- 8 guardrails
s = new_slide("Guardrails: safe and honest", "Safety does not depend on the AI behaving. These checks are ordinary code.", 8)
g = [("Upload limits", "Max 10 files, 25 MB each"), ("Question checks", "No empty or huge questions"),
     ("Relevance check", "Off-topic? \"Not found\""), ("Injection defence", "Text in a file cannot give orders to the AI"),
     ("Usage limit", "50 AI requests per session"), ("Safe errors", "No keys or stack traces shown")]
for i, (t, d) in enumerate(g):
    x = Inches(0.6) + (i % 3) * Inches(4.1)
    y = Inches(1.6) + (i // 3) * Inches(2.6)
    card(s, x, y, Inches(3.9), Inches(2.3), t, d, tsize=24, bsize=18)

# ---------------------------------------------------------------- 9 speed chart
s = new_slide("Problems I met and fixed", "Slow answers were the biggest problem. A stalled model had no timeout; later four models "
              "each waited 30 seconds. I put the reliable model first and added time limits. The last bar is a small document read "
              "in full: 2.18 seconds in the screenshot.", 9)
cd = CategoryChartData()
cd.categories = ["First version", "Models timing out", "After the fix", "Now (small file)"]
cd.add_series("Seconds", (35, 120.6, 7, 2.2))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.6), Inches(1.5), Inches(7.4), Inches(5.2), cd)
style_chart(gf.chart, [RGBColor(0xE0, 0xA1, 0x1B), RED, INDIGO, GREEN])
gf.chart.has_title = True
gf.chart.chart_title.text_frame.text = "Time to get an answer (seconds)"
gf.chart.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(16)
rows = [("Wrong model used (audio)", "Skip models that cannot write text"),
        ("Very slow answers", "Time limits, reliable model first"),
        ("AI miscounted table rows", "Code does the counting"),
        ("Page showed a faded copy", "Fixed the page layout")]
for i, (p, f) in enumerate(rows):
    y = Inches(1.6) + i * Inches(1.25)
    rect(s, Inches(8.3), y, Inches(4.5), Inches(1.1), LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, Inches(8.45), y + Inches(0.05), Inches(4.2), Inches(0.5), p, 15, True, RED)
    text(s, Inches(8.45), y + Inches(0.5), Inches(4.2), Inches(0.5), "Fix: " + f, 15, False, GREEN)

# ---------------------------------------------------------------- 10 quality
s = new_slide("Clean and tested", "The project started as one 290-line file. It is now 17 small modules, each with one job, and 37 "
              "automated tests that all pass.", 10)
for i, (num, lab) in enumerate([("17", "modules, one job each"), ("37", "automated tests, all passing"), ("1", "settings file")]):
    y = Inches(1.6) + i * Inches(1.7)
    rect(s, Inches(0.6), y, Inches(4.6), Inches(1.5), LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, Inches(0.8), y, Inches(1.6), Inches(1.5), num, 54, True, INDIGO, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    text(s, Inches(2.4), y, Inches(2.7), Inches(1.5), lab, 18, False, NAVY, anchor=MSO_ANCHOR.MIDDLE)
cd = CategoryChartData()
cd.categories = ["Single file\n(first version)", "After restructure\nand guardrails", "Now"]
cd.add_series("Tests", (0, 9, 37))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(5.6), Inches(1.5), Inches(7.2), Inches(5.2), cd)
style_chart(gf.chart, [RGBColor(0xB8, 0xC2, 0xD6), INDIGO, GREEN], '0')
gf.chart.has_title = True
gf.chart.chart_title.text_frame.text = "Automated tests"
gf.chart.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(16)

# ---------------------------------------------------------------- 11 limits / next
s = new_slide("Limits and what is next", "Be honest about limits: it cannot read scanned pages, and I have not yet measured accuracy "
              "on a labelled question set. That is the next step.", 11)
card(s, Inches(0.6), Inches(1.6), Inches(5.9), Inches(4.6), "Current limits",
     ["Scanned PDFs are not read (no OCR).", "Documents are kept in memory only, for a few hours.",
      "Very long files: the summary uses the first part.", "Depends on free Gemini quotas."], tsize=26, bsize=19)
card(s, Inches(6.9), Inches(1.6), Inches(5.9), Inches(4.6), "Next steps",
     ["Save documents in a database.", "Test accuracy on a set of labelled questions.",
      "Show answers as they are written.", "Read scanned pages with OCR."], fill=RGBColor(0xE8, 0xEA, 0xFD), tsize=26, bsize=19)

# ---------------------------------------------------------------- 12 close
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, W, H, NAVY)
text(s, Inches(0.9), Inches(0.9), Inches(11.5), Inches(1.0), "What I learned", 44, True, WHITE)
text(s, Inches(0.9), Inches(2.0), Inches(11.5), Inches(2.4),
     ["RAG keeps AI answers tied to real documents.", "Exact work, like counting, belongs in code.",
      "Guardrails and tests matter as much as the model."], 26, False, RGBColor(0xD6, 0xDE, 0xF0))
rect(s, 0, Inches(4.6), W, Inches(0.06), INDIGO)
text(s, Inches(0.9), Inches(4.9), Inches(11.5), Inches(1.8),
     ["Thank you. Questions?", "Code: github.com/Srijan779/IntelliAssist-AI",
      "Live app: srijan779-intelliassist-ai-app-ilnbh7.streamlit.app"], 22, True, WHITE)
s.notes_slide.notes_text_frame.text = "Three lessons, then questions. Keep the live app open in a browser tab in case you are asked for a demo."

prs.save(OUT)
print("saved", OUT, len(prs.slides), "slides")
