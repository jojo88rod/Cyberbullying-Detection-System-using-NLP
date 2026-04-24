from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

doc = Document()

# ── Page Margins ──────────────────────────────────────────────────────────────
for section in doc.sections:
    section.top_margin    = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin   = Cm(3.0)
    section.right_margin  = Cm(2.5)

# ── Helpers ───────────────────────────────────────────────────────────────────
def set_font(run, size=12, bold=False, italic=False, color=None):
    run.font.name   = 'Times New Roman'
    run.font.size   = Pt(size)
    run.font.bold   = bold
    run.font.italic = italic
    if color:
        run.font.color.rgb = RGBColor(*color)

def add_paragraph(text='', align=WD_ALIGN_PARAGRAPH.LEFT, size=12,
                  bold=False, italic=False, space_before=0, space_after=6):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after  = Pt(space_after)
    if text:
        r = p.add_run(text)
        set_font(r, size=size, bold=bold, italic=italic)
    return p

def add_border_to_table(table):
    """Add thin borders to every cell in a table using python-docx cell API."""
    for row in table.rows:
        for cell in row.cells:
            tc  = cell._tc
            tcp = tc.get_or_add_tcPr()
            tcb = OxmlElement('w:tcBorders')
            for side in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
                el = OxmlElement(f'w:{side}')
                el.set(qn('w:val'),   'single')
                el.set(qn('w:sz'),    '4')
                el.set(qn('w:space'), '0')
                el.set(qn('w:color'), '000000')
                tcb.append(el)
            tcp.append(tcb)

def shade_cell(cell, hex_color):
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'),   'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'),  hex_color)
    cell._tc.get_or_add_tcPr().append(shd)

def add_table(rows_data, col_headers, col_widths):
    """rows_data: list of tuples, col_headers: list of str, col_widths: list of Cm"""
    table = doc.add_table(rows=1 + len(rows_data), cols=len(col_headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    # Header row
    hrow = table.rows[0]
    for i, (hdr, w) in enumerate(zip(col_headers, col_widths)):
        cell = hrow.cells[i]
        cell.width = w
        shade_cell(cell, 'FFFFFF')
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        r = p.add_run(hdr)
        set_font(r, size=11, bold=True)
    # Data rows
    for ri, row_values in enumerate(rows_data):
        row = table.rows[ri + 1]
        for ci, (val, w) in enumerate(zip(row_values, col_widths)):
            cell = row.cells[ci]
            cell.width = w
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(str(val))
            set_font(r, size=10.5)
    add_border_to_table(table)
    return table

def header_footer(header_text='Bachelor of Computer Applications',
                  right_text='CyberGuard',
                  footer_left='JAI BHARATH ARTS AND SCIENCE COLLEGE',
                  footer_right=''):
    pass  # Word headers handled via section; kept for note

# ==============================================================================
# PAGE HEADER (manual paragraph acting as a top strip)
# ==============================================================================
def page_strip(left, right):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(4)
    # Left text
    r1 = p.add_run(left)
    set_font(r1, size=10)
    # Tab to right
    r2 = p.add_run('\t' + right)
    set_font(r2, size=10, italic=True, bold=True)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    # Add a bottom border
    pPr  = p._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bot  = OxmlElement('w:bottom')
    bot.set(qn('w:val'), 'single')
    bot.set(qn('w:sz'), '6')
    bot.set(qn('w:space'), '1')
    bot.set(qn('w:color'), '000000')
    pBdr.append(bot)
    pPr.append(pBdr)
    return p

# ==============================================================================
# DOCUMENT CONTENT
# ==============================================================================

# ── Page 1 ────────────────────────────────────────────────────────────────────
page_strip('Bachelor of Computer Applications', 'CyberGuard')

add_paragraph()

# Section heading
p = add_paragraph('5.4 DATABASE DESIGN', size=14, bold=True, space_before=6, space_after=8)
p.alignment = WD_ALIGN_PARAGRAPH.LEFT

body_text = (
    "Table is a collection of complete details about a particular subject. "
    "These data are saved in rows and Columns. The data of each Row are different units. "
    "Hence, rows are called RECORDS and Columns of each row are called FIELDS. "
    "Data is stored in tables, which is available in the backend — the items and data entered through "
    "the input form are directly stored in this table using the linking of the database. "
    "We can link more than one table to input forms. We can collect the details from the "
    "different tables to display on the output."
)
p2 = add_paragraph(body_text, size=11, space_after=16)
p2.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

add_paragraph('Table Design', size=12, bold=True, space_after=10)

# TABLE 1 — users
add_paragraph('1) Table Name : users', size=11, space_after=4)
users_data = [
    ('id',               'INTEGER',           'PRIMARY KEY, AUTO INCREMENT'),
    ('username',         'varchar(80)',        'NOT NULL, UNIQUE'),
    ('password',         'varchar(200)',       'NOT NULL'),
    ('email',            'varchar(120)',       ''),
    ('display_name',     'varchar(100)',       ''),
    ('role',             'varchar(20)',        "DEFAULT 'user'"),
    ('youtube_handle',   'varchar(100)',       'NULLABLE'),
    ('instagram_handle', 'varchar(100)',       'NULLABLE'),
    ('facebook_handle',  'varchar(100)',       'NULLABLE'),
    ('tiktok_handle',    'varchar(100)',       'NULLABLE'),
    ('is_connected',     'tinyint(1)',         'DEFAULT 0 (0=false, 1=true)'),
    ('created_at',       'Timestamp',         'DEFAULT CURRENT_TIMESTAMP'),
]
add_table(users_data,
          ['Field Name', 'Data Type', 'Constraints'],
          [Cm(5), Cm(4.5), Cm(6.5)])
add_paragraph()

# TABLE 2 — detection_history
add_paragraph('2) Table Name : detection_history', size=11, space_after=4)
dh_data = [
    ('id',         'INTEGER',         'PRIMARY KEY, AUTO INCREMENT'),
    ('user_id',    'int(10) UNSIGNED', 'FOREIGN KEY (users.id), NULLABLE'),
    ('text',       'text',             'NOT NULL'),
    ('result',     'varchar(50)',      'NOT NULL'),
    ('confidence', 'decimal(5,4)',     ''),
    ('sentiment',  'varchar(50)',      ''),
    ('language',   'varchar(50)',      ''),
    ('timestamp',  'Timestamp',        'DEFAULT CURRENT_TIMESTAMP'),
]
add_table(dh_data,
          ['Field Name', 'Data Type', 'Constraints'],
          [Cm(5), Cm(4.5), Cm(6.5)])

# Page break
doc.add_page_break()

# ── Page 2 ────────────────────────────────────────────────────────────────────
page_strip('Bachelor of Computer Applications', 'CyberGuard')
add_paragraph()

# TABLE 3 — reported_messages
add_paragraph('3) Table Name : reported_messages', size=11, space_after=4)
rm_data = [
    ('id',        'INTEGER',         'PRIMARY KEY, AUTO INCREMENT'),
    ('user_id',   'int(10) UNSIGNED', 'FOREIGN KEY (users.id), NULLABLE'),
    ('text',      'text',             'NOT NULL'),
    ('result',    'varchar(50)',      ''),
    ('timestamp', 'Timestamp',        'DEFAULT CURRENT_TIMESTAMP'),
]
add_table(rm_data,
          ['Field Name', 'Data Type', 'Constraints'],
          [Cm(5), Cm(4.5), Cm(6.5)])
add_paragraph()

# TABLE 4 — offensive_words
add_paragraph('4) Table Name : offensive_words', size=11, space_after=4)
ow_data = [
    ('id',    'INTEGER',      'PRIMARY KEY, AUTO INCREMENT'),
    ('word',  'varchar(100)', 'NOT NULL, UNIQUE'),
    ('count', 'int(11)',      'DEFAULT 0'),
]
add_table(ow_data,
          ['Field Name', 'Data Type', 'Constraints'],
          [Cm(5), Cm(4.5), Cm(6.5)])
add_paragraph()

# Entity Relationships
add_paragraph('Entity Relationships', size=12, bold=True, space_before=10, space_after=4)
er_data = [
    ('users',          'detection_history',  'One-to-Many', 'users.id → detection_history.user_id'),
    ('users',          'reported_messages',  'One-to-Many', 'users.id → reported_messages.user_id'),
    ('offensive_words', '-',                 'Independent', 'Aggregated from detection_history'),
]
add_table(er_data,
          ['Table', 'Related Table', 'Relationship Type', 'Key'],
          [Cm(3.5), Cm(4), Cm(3.5), Cm(5)])

# Footer strip
add_paragraph()
p_foot = add_paragraph(space_before=10)
r_left  = p_foot.add_run('JAI BHARATH ARTS AND SCIENCE COLLEGE')
set_font(r_left, size=10)
r_right = p_foot.add_run('\t\t\t\t\t34')
set_font(r_right, size=10)
pPr  = p_foot._p.get_or_add_pPr()
pBdr = OxmlElement('w:pBdr')
top  = OxmlElement('w:top')
top.set(qn('w:val'), 'single')
top.set(qn('w:sz'), '6')
top.set(qn('w:space'), '1')
top.set(qn('w:color'), '000000')
pBdr.append(top)
pPr.append(pBdr)

# ── Save ──────────────────────────────────────────────────────────────────────
output = 'CyberGuard_Database_Design.docx'
doc.save(output)
print(f'[OK] Saved: {output}')
