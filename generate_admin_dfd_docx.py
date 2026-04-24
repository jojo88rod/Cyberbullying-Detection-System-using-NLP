from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

doc = Document()

# ── Page Margins ──────────────────────────────────────────────────────────────
for section in doc.sections:
    section.top_margin    = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin   = Cm(3.0)
    section.right_margin  = Cm(2.5)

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
    p = para('Bachelor of Computer Applications\tCyberGuard ADMIN', sa=4)
    border_line(p, 'bottom')

def page_footer(page_num):
    p = para(sb=10, sa=0)
    r1 = p.add_run('JAI BHARATH ARTS AND SCIENCE COLLEGE')
    set_font(r1, size=10)
    r2 = p.add_run(f'\t\t\t\t\t{page_num}')
    set_font(r2, size=10)
    border_line(p, 'top')

# ==============================================================================
# PAGE 1 — Admin DFD (Black & White Style)
# ==============================================================================
page_header()
para()

para('ADMIN DATA FLOW DIAGRAM', size=14, bold=True, sb=4, sa=8)
desc = (
    "The Admin Data Flow Diagram illustrates the management and moderation workflows "
    "of the CyberGuard platform. This diagram encompasses user management, detection log analysis, "
    "reporting moderation, and offensive word cataloging. It represents the administrative "
    "authority over the system's data stores and operational processes."
)
p2 = para(desc, size=11, sa=20)
p2.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

para('ADMIN CONTROL FLOW', size=12, bold=True, sa=4)
para('Process and Data Interaction Table', size=11, italic=True, sa=8)

admin_data = [
    ('5.1', 'User Management',           'Admin Auth',            'READ/UPDATE USERS'),
    ('5.2', 'History Analysis',          'Query Parameters',      'SELECT DETECTION_LOGS'),
    ('5.3', 'Report Moderation',         'Report Action',         'UPDATE REPORTED_MESSAGES'),
    ('5.4', 'Offensive Word Catalog',     'Add/Remove Term',       'C.R.U.D OFFENSIVE_WORDS'),
    ('5.5', 'System Maintenance',        'Maintenance Flag',      'Log System Events'),
]

flow_table(
    ['No.', 'Admin Activity', 'Input Control', 'Target Data Store'],
    admin_data,
    [Cm(1.5), Cm(4.5), Cm(4.5), Cm(5.5)]
)
para()

para('Data Store Interaction (Admin)', size=12, bold=True, sb=10, sa=6)
flow_table(
    ['Store', 'Table Name', 'Admin Permission', 'Description'],
    [
        ('D1', 'users',             'Full Access',  'View profiles, reset accounts, manage roles'),
        ('D2', 'detection_history', 'Read Access',  'Audit AI results, filter by date/sentiment'),
        ('D3', 'reported_messages', 'Admin Action', 'Mark as resolved, initiate user warnings'),
        ('D4', 'offensive_words',   'Full Control', 'Maintain the core trigger word database'),
    ],
    [Cm(1.5), Cm(4), Cm(4), Cm(6.5)]
)

page_footer(48)

# ── Save ──────────────────────────────────────────────────────────────────────
out = 'CyberGuard_Admin_DFD_BW.docx'
doc.save(out)
print(f'[OK] Saved: {out}')
