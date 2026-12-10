"""regenerate_response_docx.py — Convert a point-by-point response MD to DOCX.

Documented formatting contract (matches the previous DOCX generation):
- ``# Title``            -> 14 pt bold, its own paragraph
- ``**...**`` full line  -> bold, its own paragraph (title-page metadata)
- ``## Heading``         -> Calibri 12 bold, its own paragraph
- body text              -> Calibri 12, single-spaced, black
- inline ``**...**``     -> bold runs within a body paragraph
- ``---``                -> skipped (no paragraph)
- consecutive body lines -> merged into ONE paragraph (soft line wrapping)
- "Manuscript amendments" section bodies -> red (FF0000), the amended-text convention
- footer                 -> centered page-number field

Usage: python regenerate_response_docx.py INPUT.md OUTPUT.docx
"""
import re
import sys

import docx
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


def add_page_number(paragraph):
    run = paragraph.add_run()
    fldChar1 = OxmlElement('w:fldChar'); fldChar1.set(qn('w:fldCharType'), 'begin')
    instrText = OxmlElement('w:instrText'); instrText.set(qn('xml:space'), 'preserve'); instrText.text = 'PAGE'
    fldChar2 = OxmlElement('w:fldChar'); fldChar2.set(qn('w:fldCharType'), 'end')
    run._r.append(fldChar1); run._r.append(instrText); run._r.append(fldChar2)


def set_run(run, bold=False, red=False):
    run.font.name = 'Calibri'
    run.font.size = Pt(12)
    run.bold = bold
    if red:
        run.font.color.rgb = RGBColor(0xFF, 0x00, 0x00)
    else:
        run.font.color.rgb = RGBColor(0x00, 0x00, 0x00)


def add_body(paragraph, text, red=False):
    # split inline **bold**
    parts = re.split(r'(\*\*.*?\*\*)', text)
    for part in parts:
        if not part:
            continue
        if part.startswith('**') and part.endswith('**') and len(part) >= 4:
            run = paragraph.add_run(part[2:-2])
            set_run(run, bold=True, red=red)
        else:
            run = paragraph.add_run(part)
            set_run(run, bold=False, red=red)


def convert(md_path, docx_path):
    doc = docx.Document()
    style = doc.styles['Normal']
    style.font.name = 'Calibri'
    style.font.size = Pt(12)
    style.paragraph_format.space_after = Pt(0)
    style.paragraph_format.line_spacing = 1.0

    in_manuscript_amendments = False
    body_lines = []
    seen_first_heading = False

    def flush_body():
        if body_lines:
            text = " ".join(body_lines)
            p = doc.add_paragraph()
            # title-page metadata is tight (0); body paragraphs get 6 pt
            p.paragraph_format.space_after = Pt(0) if not seen_first_heading else Pt(6)
            add_body(p, text, red=in_manuscript_amendments)
            body_lines.clear()

    with open(md_path, encoding='utf-8') as f:
        for raw in f:
            line = raw.rstrip('\n')
            s = line.strip()
            if not s:
                flush_body()
                continue
            if s == '---':
                flush_body()
                if not seen_first_heading:
                    # title-block separator -> blank paragraph (matches the
                    # spacing of the reference full-response DOCX)
                    doc.add_paragraph()
                continue
            if s.startswith('# '):
                flush_body()
                p = doc.add_paragraph()
                run = p.add_run(s[2:])
                run.font.name = 'Calibri'; run.font.size = Pt(14); run.bold = True
                run.font.color.rgb = RGBColor(0, 0, 0)
                in_manuscript_amendments = False
                continue
            if s.startswith('## '):
                flush_body()
                seen_first_heading = True
                in_manuscript_amendments = (s[3:] == 'Manuscript amendments')
                p = doc.add_paragraph()
                p.paragraph_format.space_after = Pt(8)
                run = p.add_run(s[3:])
                set_run(run, bold=True)
                continue
            if s.startswith('**') and s.endswith('**') and len(s) >= 4 and s.count('**') == 2:
                flush_body()
                p = doc.add_paragraph()
                run = p.add_run(s[2:-2])
                set_run(run, bold=True)
                continue
            # body line: accumulate (hard-wrapped paragraphs are merged on flush)
            body_lines.append(line)

    flush_body()

    # footer page number
    footer = doc.sections[0].footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_page_number(fp)

    doc.save(docx_path)
    print('saved', docx_path)


if __name__ == '__main__':
    convert(sys.argv[1], sys.argv[2])
