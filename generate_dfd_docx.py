from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

doc = Document()

# ── Page Margins (Academic Standard) ──────────────────────────────────────────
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

def page_header(tagline="CyberGuard"):
    p = para(f'Bachelor of Computer Applications\t{tagline}', sa=4)
    border_line(p, 'bottom')

def page_footer(page_num):
    p = para(sb=10, sa=0)
    r1 = p.add_run('JAI BHARATH ARTS AND SCIENCE COLLEGE')
    set_font(r1, size=10)
    r2 = p.add_run(f'\t\t\t\t\t{page_num}')
    set_font(r2, size=10)
    border_line(p, 'top')

# ==============================================================================
# PAGE 1 — Context Diagram & Level 1 DFD
# ==============================================================================
page_header()
para()

para('CONTEXT DIAGRAM', size=16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, sb=10, sa=4)
para('LEVEL 0 :- Overall System Flow', size=12, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, sa=12)

flow_table(
    ['Source / Entity', 'Direction', 'Process 0.0 (CyberGuard)', 'Data Flow Description'],
    [
        ('USER',      '→', 'CyberGuard System', 'Input Text, Login Auth, Registration Request'),
        ('CyberGuard','→', 'USER',             'Detection Results, Reports, Dashboard Data'),
        ('ADMIN',     '→', 'CyberGuard System', 'Management Control, System Stats Request'),
        ('CyberGuard','→', 'ADMIN',            'System Stats, User Activity Logs, Reports'),
    ],
    [Cm(3), Cm(1.5), Cm(4), Cm(7.5)]
)
para(sa=24)

para('LEVEL 1 DFD', size=16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, sb=10, sa=4)
para('Functional Overview', size=12, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, sa=12)

flow_table(
    ['Process No.', 'Process Name', 'Input Data', 'Output / Data Store Connection'],
    [
        ('1.0', 'Auth & Registration', 'username, password, email', 'User_info → [USERS] Store'),
        ('2.0', 'AI Analysis',         'Raw text input',            'Scan_logs → [DETECTIONS] Store'),
        ('3.0', 'Dashboards',          'Auth Token, User_id',       'History, Stats → [USER] View'),
        ('4.0', 'Support Hub',         'Distress message',          'AI Empathetic Response → [USER]'),
        ('5.0', 'Sys Admin',           'Admin credentials',         'Aggregate Stats → [ADMIN] View'),
    ],
    [Cm(2.5), Cm(4), Cm(4.5), Cm(6.5)]
)

page_footer(44)
doc.add_page_break()

# ==============================================================================
# PAGE 2 — Level 2 Deep Dives (Dashboard & AI)
# ==============================================================================
page_header()
para()

para('DETAILED DFD', size=16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, sb=10, sa=4)
para('LEVEL 2 :- User Interaction Dashboard', size=12, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, sa=12)

flow_table(
    ['Sub-Process', 'Process Name', 'Input Data', 'Data Store / Flow Action'],
    [
        ('3.1', 'Profile Management', 'User details (Email, Name)', 'UPDATE [USERS] Store'),
        ('3.2', 'History View',      'User_id request',             'SELECT FROM [DETECTION_LOGS]'),
        ('3.3', 'Analytics',         'All scan records',            'Fetch_logs → Activity Summary'),
        ('3.4', 'Support Chat',      'User query',                  'Crisis Detect → Help Hub'),
    ],
    [Cm(2.5), Cm(4.5), Cm(4.5), Cm(5.5)]
)
para(sa=24)

para('LEVEL 2 :- AI Analysis Logic', size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, sb=10, sa=4)
para('Detailed Detection Process', size=11, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, sa=12)

flow_table(
    ['Sub-Process', 'Process Name', 'Input Data', 'Connection / Data Store'],
    [
        ('2.1', 'Tokenization',  'Raw User Text',   'Tokens list → NB Classifier'),
        ('2.2', 'NB Classifier', 'Token list',      'Vectors → [TRAINING_DATA] Sync'),
    ],
    [Cm(2.5), Cm(4), Cm(4), Cm(6.5)]
)

page_footer(45)
doc.add_page_break()

# ==============================================================================
# PAGE 3 — Level 2: Activity & Report Logs
# ==============================================================================
page_header("FinBiz / CyberGuard")
para()

para('DETAILED DFD', size=16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, sb=10, sa=4)
para('LEVEL 2 :- Activity & Report Logs', size=12, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, sa=12)

flow_table(
    ['Sub-Process', 'Process Name', 'Input (Control)', 'Target Data Store'],
    [
        ('6.1', 'Login History Logs', 'User_id, Timestamp', 'INSERT → [USERS] Audit'),
        ('6.2', 'Service Update Logs','Update info, files', 'INSERT → [SERVICES] Store'),
        ('6.3', 'System Event Logs',  'File_name, Sysinfo',  'INSERT → [COMMISSION_LOGS]'),
    ],
    [Cm(2.5), Cm(4.5), Cm(4), Cm(6)]
)
para(sa=24)

para('Data Stores Summary', size=12, bold=True, sb=10, sa=8)
flow_table(
    ['Store ID', 'Table name', 'Primary Data Held / Use Case'],
    [
        ('D1', 'USERS',           'Account profiles, roles, login history timestamps'),
        ('D2', 'DETECTIONS',      'Raw scan text, AI result, confidence, sentiment'),
        ('D3', 'SERVICES',        'Cloud configuration logs, maintenance timestamps'),
        ('D4', 'TRAINING_DATA',   'Pre-processed word vectors for Naive Bayes'),
        ('D5', 'COMMISSION_LOGS', 'System audit trail, event history, admin actions'),
    ],
    [Cm(2), Cm(3.5), Cm(11.5)]
)

page_footer(46)

# ── Save ──────────────────────────────────────────────────────────────────────
out = 'CyberGuard_DFD_Exact.docx'
doc.save(out)
print(f'[OK] Saved: {out}')
