from docx import Document
from docx.shared import Pt, Cm, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

doc = Document()

# ── Page Margins ──────────────────────────────────────────────────────────────
for section in doc.sections:
    section.top_margin    = Cm(1.5)
    section.bottom_margin = Cm(1.5)
    section.left_margin   = Cm(2.0)
    section.right_margin  = Cm(2.0)

# ── Helpers ───────────────────────────────────────────────────────────────────
def set_font(run, size=12, bold=False, italic=False):
    run.font.name  = 'Times New Roman'
    run.font.size  = Pt(size)
    run.font.bold  = bold
    run.font.italic = italic

def para(text='', align=WD_ALIGN_PARAGRAPH.LEFT, size=12,
         bold=False, italic=False, sb=0, sa=6):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(sb)
    p.paragraph_format.space_after  = Pt(sa)
    if text:
        r = p.add_run(text)
        set_font(r, size=size, bold=bold, italic=italic)
    return p

def border_line(p, side='bottom'):
    pPr  = p._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    el   = OxmlElement(f'w:{side}')
    el.set(qn('w:val'),   'single')
    el.set(qn('w:sz'),    '6')
    el.set(qn('w:space'), '1')
    el.set(qn('w:color'), '000000')
    pBdr.append(el)
    pPr.append(pBdr)

def shade_cell(cell, hex_color='D9D9D9'):
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'),   'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'),  hex_color)
    cell._tc.get_or_add_tcPr().append(shd)

def add_borders(table):
    for row in table.rows:
        for cell in row.cells:
            tc  = cell._tc
            tcp = tc.get_or_add_tcPr()
            tcb = OxmlElement('w:tcBorders')
            for side in ('top','left','bottom','right','insideH','insideV'):
                el = OxmlElement(f'w:{side}')
                el.set(qn('w:val'),   'single')
                el.set(qn('w:sz'),    '4')
                el.set(qn('w:space'), '0')
                el.set(qn('w:color'), '000000')
                tcb.append(el)
            tcp.append(tcb)

def flow_table(headers, rows, col_widths):
    t = doc.add_table(rows=1+len(rows), cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    # header
    for i,(h,w) in enumerate(zip(headers, col_widths)):
        c = t.rows[0].cells[i]
        c.width = w
        shade_cell(c, 'E8E8E8')
        p = c.paragraphs[0]
        r = p.add_run(h)
        set_font(r, size=10, bold=True)
    # data
    for ri, row_vals in enumerate(rows):
        for ci,(v,w) in enumerate(zip(row_vals, col_widths)):
            c = t.rows[ri+1].cells[ci]
            c.width = w
            p = c.paragraphs[0]
            r = p.add_run(str(v))
            set_font(r, size=10)
    add_borders(t)
    return t

def page_header():
    p = para('Bachelor of Computer Applications\tCyberGuard', sa=4)
    border_line(p, 'bottom')

def page_footer(page_num):
    p = para(sb=10, sa=0)
    r1 = p.add_run('JAI BHARATH ARTS AND SCIENCE COLLEGE')
    set_font(r1, size=10)
    r2 = p.add_run(f'\t\t\t\t\t{page_num}')
    set_font(r2, size=10)
    border_line(p, 'top')

def add_image_centered(image_path, width_inches=6.0):
    if os.path.exists(image_path):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run()
        r.add_picture(image_path, width=Inches(width_inches))
    else:
        para(f"[Image Missing: {image_path}]", align=WD_ALIGN_PARAGRAPH.CENTER, color=RGBColor(255,0,0))

# ==============================================================================
# PAGE 1  — Context Diagram + Level 1
# ==============================================================================
page_header()
para()

para('5.3 DATA FLOW DIAGRAM', size=14, bold=True, sb=4, sa=8)
para("CONTEXT DIAGRAM - LEVEL 0", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
add_image_centered('context_dfd.png', width_inches=6.5)
para()

para("LEVEL 1 DFD - Functional Overview", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
add_image_centered('level1_dfd.png', width_inches=6.5)

page_footer(44)
doc.add_page_break()

# ==============================================================================
# PAGE 2  — Level 2 Deep Dives (Dashboard & AI)
# ==============================================================================
page_header()
para()

para('DETAILED DFD', size=12, bold=True, sa=4)
para('LEVEL 2 :- User Interaction Dashboard', size=11, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)
add_image_centered('level2_dashboard.png', width_inches=6.0)
para()

para('LEVEL 2 :- AI Analysis Logic', size=11, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)
add_image_centered('level2_ai.png', width_inches=6.0)

page_footer(45)
doc.add_page_break()

# ==============================================================================
# PAGE 3  — Level 2: Activity & Report Logs
# ==============================================================================
page_header()
para()

para('LEVEL 2 :- Activity & Report Logs', size=11, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)
add_image_centered('level2_logs.png', width_inches=6.0)
para()

# Data Stores Summary
para('Data Stores Summary', size=12, bold=True, sb=10, sa=6)
flow_table(
    ['Data Store', 'Table Name', 'Primary Data Held'],
    [
        ('D1', 'users',             'User accounts, credentials, social links, roles'),
        ('D2', 'detection_history', 'All AI scan records with result, sentiment, confidence'),
        ('D3', 'reported_messages', 'User-submitted reports of suspected bullying'),
        ('D4', 'offensive_words',   'Aggregated offensive terms and frequency counts'),
        ('D5', 'services',          'System service configurations and update logs'),
        ('D6', 'commission_logs',   'Audit trails and system event history'),
    ],
    [Cm(2), Cm(4.5), Cm(10.5)]
)

page_footer(46)

# ── Save ──────────────────────────────────────────────────────────────────────
out = 'CyberGuard_DFD_Visual.docx'
doc.save(out)
print(f'[OK] Saved: {out}')
