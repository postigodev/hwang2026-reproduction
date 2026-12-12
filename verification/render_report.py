"""Typeset the Markdown report in a single-column journal layout."""
from pathlib import Path
from xml.sax.saxutils import escape
import re
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parent
W, H, M = 612, 792, 76
WIDTH = W - 2*M
roman, italic, bold = "Times-Roman", "Times-Italic", "Times-Bold"


def page(c, text, number, size):
    y = H - 65
    if number > 1:
        c.setFont(italic, 9)
        c.drawString(M, H-42, "Household ordering in a multilayer ERGM")
        c.drawRightString(W-M, H-42, "P. Postigo")
    c.setFont(roman, 10)
    c.drawCentredString(W/2, 35, str(number))

    def paragraph(value, font=roman, pt=size, inset=0, center=False, hanging=0, after=5):
        nonlocal y
        value = escape(value).replace("10⁻⁷", "10<super>−7</super>")
        value = re.sub(r"[*]([^*]+)[*]", r"<i>\1</i>", value)
        value = re.sub(r"https://[^ ]+", r'<link href="\g<0>">\g<0></link>', value)
        style = ParagraphStyle("body", fontName=font, fontSize=pt, leading=pt*(2 if hanging else 1.30),
                               leftIndent=hanging, firstLineIndent=-hanging,
                               alignment=TA_CENTER if center else (TA_LEFT if hanging else TA_JUSTIFY))
        p = Paragraph(value,style)
        _, height = p.wrap(WIDTH-2*inset, H)
        y -= height
        p.drawOn(c, M+inset, y)
        y -= after

    def table(block):
        nonlocal y
        data = [[s.strip() for s in row.strip("|").split("|")] for row in block.splitlines()]
        data.pop(1)
        pt = size-.6
        widths = [max(stringWidth(cell,roman,pt) for cell in col) for col in zip(*data)]
        gap = min(27, (WIDTH-sum(widths))/(len(widths)-1))
        if gap < 7:
            raise ValueError("Table exceeds column width")
        span = sum(widths)+gap*(len(widths)-1)
        left = (W-span)/2
        for i,row in enumerate(data):
            if i < 2:
                c.setLineWidth(.8 if i == 0 else .4)
                c.line(left-4,y,left+span+4,y)
                y -= 2
            y -= pt
            c.setFont(roman,pt)
            x = left
            for j,cell in enumerate(row):
                if j == 0:
                    c.drawString(x,y,cell)
                else:
                    c.drawRightString(x+widths[j],y,cell)
                x += widths[j]+gap
            y -= 4
        c.setLineWidth(.8)
        c.line(left-4,y,left+span+4,y)
        y -= 9

    references = False
    abstract = False
    for block in text.strip().split("\n\n"):
        if block.startswith("# "):
            title, subtitle = block.splitlines()
            paragraph(title[2:],roman,22,center=True,after=4)
            paragraph(subtitle.strip("*"),italic,13,center=True,after=14)
        elif block.startswith("Piero Postigo"):
            author,affiliation,url,kind,date = block.replace("<br>", "").splitlines()
            paragraph(author,roman,13,center=True,after=3)
            paragraph(affiliation.strip("*"),italic,10,center=True,after=3)
            paragraph(url,roman,10,center=True,after=3)
            paragraph(kind,roman,10,center=True,after=2)
            paragraph(date,roman,10,center=True,after=12)
        elif block.startswith("## "):
            references = block == "## References"
            abstract = block=="## Abstract"
            if y < H-65:
                y -= 6
            paragraph(block[3:],bold,11 if abstract else 14,center=abstract or references,after=6)
        elif block.startswith("### "):
            y -= 4
            paragraph(block[4:],italic,12,after=4)
        elif block.startswith("|"):
            table(block)
        elif block.startswith("Table "):
            y -= 3
            paragraph(block,roman,size-.6,center=True,after=5)
        elif block.startswith("*"):
            paragraph(block.strip("*"),italic,size-1,after=7)
        elif references:
            paragraph(block, hanging=36, after=0)
        elif abstract:
            paragraph(block,roman,size-.7,inset=23,after=8)
        else:
            paragraph(block)
    return y


def main():
    src=(ROOT/"TECHNICAL_REPORT.md").read_text(encoding="utf-8-sig")
    pages=src.split("<!-- page -->")
    c=Canvas(str(ROOT/"TECHNICAL_REPORT.pdf"),pagesize=(W,H),invariant=1)
    c.setTitle("Household ordering in a multilayer ERGM")
    c.setAuthor("Piero Postigo")
    for i,body in enumerate(pages,1):
        title=re.search(r"^#+ (.+)",body.strip(),re.M)[1]
        c.bookmarkPage(str(i))
        c.addOutlineEntry(title,str(i))
        bottom=page(c,body,i,11.5)
        print("Page",i,"remaining bottom margin",round(bottom))
        if bottom < 48:
            raise ValueError(f"Overflow on page {i}")
        c.showPage()
    c.save()


if __name__=="__main__":
    main()
