"""Reusable page design for the AI Sunday project books."""
import re
from pathlib import Path

import matplotlib
from PIL import Image as PILImage
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Flowable, Frame, Image,
                                NextPageTemplate, PageBreak, PageTemplate,
                                Paragraph, Spacer, Table, TableStyle)

FONTS = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
for name, file in [("Sans", "DejaVuSans"), ("Sans-B", "DejaVuSans-Bold"),
                   ("Sans-I", "DejaVuSans-Oblique"), ("Sans-BI", "DejaVuSans-BoldOblique"),
                   ("Mono", "DejaVuSansMono"), ("Mono-B", "DejaVuSansMono-Bold")]:
    pdfmetrics.registerFont(TTFont(name, str(FONTS / f"{file}.ttf")))
pdfmetrics.registerFontFamily("Sans", normal="Sans", bold="Sans-B", italic="Sans-I", boldItalic="Sans-BI")
pdfmetrics.registerFontFamily("Mono", normal="Mono", bold="Mono-B", italic="Mono", boldItalic="Mono-B")

NAVY, ORANGE, YELLOW = HexColor("#0B1F3A"), HexColor("#D97706"), HexColor("#FACC15")
PURPLE, SKY, GREEN = HexColor("#7C3AED"), HexColor("#0EA5E9"), HexColor("#059669")
RED, INK, GREY = HexColor("#E11D48"), HexColor("#1F2937"), HexColor("#64748B")
LINE, SOFT = HexColor("#CBD5E1"), HexColor("#F1F5F9")
W, H = letter
M = 54
WIDTH = W - 2 * M

BODY = ParagraphStyle("body", fontName="Sans", fontSize=9.6, leading=14.2, textColor=INK, spaceAfter=7)
H2 = ParagraphStyle("h2", parent=BODY, fontName="Sans-B", fontSize=13, leading=17, textColor=NAVY, spaceBefore=6)
H1 = ParagraphStyle("h1", parent=H2, fontSize=21, leading=26, spaceAfter=10)
CELL = ParagraphStyle("cell", parent=BODY, fontSize=8.2, leading=11, spaceAfter=0)
HEAD = ParagraphStyle("head", parent=CELL, fontName="Sans-B", textColor=white)
BULLET = ParagraphStyle("bullet", parent=BODY, leftIndent=14, bulletIndent=3, spaceAfter=3)

BOXES = {"analogy": ("Real-life analogy", SKY, "#E6F4FC"), "remember": ("Remember", GREEN, "#E7F6F0"),
         "think": ("Think about it", PURPLE, "#F0EBFE"), "fact": ("Fun fact", ORANGE, "#FDF2E0"),
         "watch": ("Watch out", RED, "#FDE9EC"), "turn": ("Your turn", ORANGE, "#FDF2E0")}


def P(text, style=BODY):
    return Paragraph(text, style)


def h2(text):
    return Paragraph(text, H2)


def bullets(*items):
    return [Paragraph(t, BULLET, bulletText="•") for t in items]


def box(kind, text):
    title, color, back = BOXES[kind]
    inner = [P(f'<font name="Sans-B" color="#{color.hexval()[2:]}">{title}</font><br/>{text}',
               ParagraphStyle("b", parent=BODY, fontSize=9, leading=13, spaceAfter=0))]
    t = Table([[inner]], colWidths=[WIDTH], spaceBefore=4, spaceAfter=8)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), HexColor(back)),
                           ("LINEBEFORE", (0, 0), (0, -1), 3.5, color),
                           ("LEFTPADDING", (0, 0), (-1, -1), 11), ("TOPPADDING", (0, 0), (-1, -1), 6),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
    return t


def table(rows, widths=None, pad=4):
    n = len(rows[0])
    widths = [w * WIDTH for w in widths] if widths else [WIDTH / n] * n
    data = [[P(str(c), HEAD if r == 0 else CELL) for c in row] for r, row in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1, spaceBefore=3, spaceAfter=10)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), NAVY), ("GRID", (0, 0), (-1, -1), .5, LINE),
                           ("ROWBACKGROUNDS", (0, 1), (-1, -1), [white, SOFT]),
                           ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                           ("TOPPADDING", (0, 0), (-1, -1), pad), ("BOTTOMPADDING", (0, 0), (-1, -1), pad + 1)]))
    return t


def flow(*steps):
    """Coloured process strip: flow(("Title", "subtitle"), ...)."""
    colors = [NAVY, PURPLE, SKY, ORANGE, GREEN]
    gap = 17
    w = (WIDTH - gap * (len(steps) - 1)) / len(steps)
    st = ParagraphStyle("f", parent=CELL, alignment=1, textColor=white)
    row, widths, style = [], [], []
    for k, (title, sub) in enumerate(steps):
        if k:
            row.append(P("→", ParagraphStyle("a", parent=CELL, alignment=1, fontSize=11)))
            widths.append(gap)
        col = len(row)
        row.append(P(f'<b>{title}</b><br/><font size="6.8">{sub}</font>', st))
        widths.append(w)
        style.append(("BACKGROUND", (col, 0), (col, 0), colors[k % 5]))
    t = Table([row], colWidths=widths, spaceBefore=4, spaceAfter=10)
    t.setStyle(TableStyle(style + [("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                                   ("TOPPADDING", (0, 0), (-1, -1), 10), ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
                                   ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3)]))
    return t


def code(text, title=None, output=False, size=7.2):
    """A listing that may run over pages; the title bar repeats."""
    lines = text.rstrip("\n").split("\n")
    longest = max(len(x) for x in lines)
    if longest * size * .602 > WIDTH - 16:
        size = (WIDTH - 16) / (longest * .602)
    rows = [[x or " "] for x in lines]
    style = [("FONT", (0, 0), (-1, -1), "Mono", size, size * 1.27), ("TEXTCOLOR", (0, 0), (-1, -1), INK),
             ("BACKGROUND", (0, 0), (-1, -1), HexColor("#E8F6EF" if output else "#F1F4F9")),
             ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
             ("LEFTPADDING", (0, 0), (-1, -1), 8), ("BOX", (0, 0), (-1, -1), .5, LINE)]
    first = 0
    if title:
        rows.insert(0, [title])
        first = 1
        style += [("BACKGROUND", (0, 0), (-1, 0), GREEN if output else NAVY),
                  ("FONT", (0, 0), (-1, 0), "Mono-B", 7.6, 10), ("TEXTCOLOR", (0, 0), (-1, 0), white),
                  ("TOPPADDING", (0, 0), (-1, 0), 3), ("BOTTOMPADDING", (0, 0), (-1, 0), 4)]
    style += [("TOPPADDING", (0, first), (-1, first), 5), ("BOTTOMPADDING", (0, -1), (-1, -1), 6)]
    quote = False
    for k, line in enumerate(lines, first):
        s = line.strip()
        marks = s.count('"""')
        if not output and (quote or s.startswith('"""')):
            style.append(("TEXTCOLOR", (0, k), (0, k), HexColor("#047857")))
        elif not output and s.startswith("#"):
            style.append(("TEXTCOLOR", (0, k), (0, k), GREY))
        elif not output and re.match(r"(def|class) ", s):
            style += [("TEXTCOLOR", (0, k), (0, k), PURPLE), ("FONT", (0, k), (0, k), "Mono-B", size, size * 1.27)]
        if marks % 2:
            quote = not quote
    t = Table(rows, colWidths=[WIDTH], repeatRows=first, spaceBefore=3, spaceAfter=9)
    t.setStyle(TableStyle(style))
    return t


def figure(path, width=1.0, caption=None, max_height=430):
    iw, ih = PILImage.open(path).size
    w = WIDTH * width
    h = w * ih / iw
    if h > max_height:
        w, h = w * max_height / h, max_height
    out = [Image(str(path), width=w, height=h)]
    if caption:
        out.append(P(caption, ParagraphStyle("cap", parent=CELL, alignment=1, textColor=GREY, spaceBefore=3, spaceAfter=9)))
    else:
        out.append(Spacer(1, 8))
    return out


class Banner(Flowable):
    """Chapter heading block; also notes the page for the contents list."""

    def __init__(self, number, title, learn, pages):
        super().__init__()
        self.number, self.title, self.learn, self.pages = number, title, learn, pages

    def wrap(self, *_):
        return WIDTH, 96

    def draw(self):
        c = self.canv
        c.setFillColor(NAVY)
        c.rect(0, 8, WIDTH, 88, fill=1, stroke=0)
        c.setFillColor(ORANGE)
        c.rect(0, 5, WIDTH, 3.5, fill=1, stroke=0)
        c.setFont("Sans-B", 9)
        c.drawString(17, 76, f"CHAPTER {self.number}")
        c.setFillColor(white)
        c.setFont("Sans-B", 21)
        c.drawString(17, 47, self.title)
        c.setFont("Sans-B", 8.5)
        c.drawString(17, 25, "You will learn:")
        c.setFont("Sans", 8.5)
        c.drawString(17 + c.stringWidth("You will learn: ", "Sans-B", 8.5), 25, self.learn)
        self.pages[self.number] = c.getPageNumber()
        c.bookmarkPage(f"ch{self.number}")
        c.addOutlineEntry(f"{self.number}. {self.title}", f"ch{self.number}", 0)
        c._current_chapter = f"Chapter {self.number}: {self.title}"


def build(path, story, cover, book_title, author):
    def decorate(c, doc):
        c.saveState()
        c.setFont("Sans", 7.5)
        c.setFillColor(GREY)
        c.drawString(M, H - 40, getattr(c, "_current_chapter", "Welcome"))
        c.drawRightString(W - M, H - 40, book_title)
        c.setStrokeColor(LINE)
        c.line(M, H - 48, W - M, H - 48)
        c.drawCentredString(W / 2, 30, f"- {doc.page} -")
        c.restoreState()

    doc = BaseDocTemplate(str(path), pagesize=letter, title=book_title, author=author)
    frame = Frame(M, 48, WIDTH, H - 48 - 62, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([
        PageTemplate("cover", [frame], onPage=cover),
        # header drawn at page end so that it names the chapter on that page
        PageTemplate("page", [frame], onPageEnd=decorate)])
    doc.build([Spacer(1, 1), NextPageTemplate("page"), PageBreak()] + story)
    return doc.page
