"""Build the Dec 24 2026 downloads for existing pages:
- downloads/catering-business-plan-template.docx (+ .pdf via LibreOffice): section prompts + Cedar Table example
- downloads/catering-financial-plan.xlsx: startup costs, one-event cost and 12-month forecast with formulas
- downloads/kanban-board-printable.pdf: landscape printable personal Kanban board (Ready / Doing / Done)
- downloads/user-manual-template.pdf and user-manual-example.pdf: PDF copies of the existing Word files
All examples are fictional and match the HTML pages.
"""
import shutil
import subprocess
from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'downloads'
GREY = RGBColor(0x6B, 0x75, 0x78)


def to_pdf(path):
    soffice = shutil.which('soffice') or shutil.which('libreoffice')
    if not soffice:
        print('LibreOffice not found; PDF not rebuilt for', path.name); return
    subprocess.run([soffice, '--headless', '--convert-to', 'pdf', '--outdir', str(OUT), str(path)], check=True, capture_output=True)


def catering_doc():
    d = Document()
    st = d.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(10.5)
    h = d.add_heading('Catering Business Plan Template', 0)
    for r in h.runs: r.font.color.rgb = RGBColor(0x19, 0x3D, 0x48)
    d.add_paragraph('Fill in each section. Grey text is the fictional Cedar Table example (off-site weekday lunch catering for '
                    '50-guest office events). Its prices and costs are illustrations, not typical figures. Check local food safety, '
                    'licensing and insurance rules yourself. Guide: https://nexalyplanner.com/journal/catering-business-plan/')
    secs = [
        ('1. Executive summary', 'The offer, the target client, what you need (funding or a decision) and the result expected.',
         'Cedar Table delivers one fixed lunch menu with setup for 50-guest office events in a set delivery area. $40 per guest. Goal: 8 events a month by month 6.'),
        ('2. Services and menus', 'Event types, guest ranges, menu tiers, price per guest, what is included and excluded.',
         'One lunch menu, 30–80 guests, delivery and setup included. Menu, guest-count or staffing changes are re-quoted.'),
        ('3. Market analysis', 'Who books, how often, current alternatives, and the evidence you have.',
         'Office administrators and event organizers. Evidence: list of 40 offices in the area, 6 conversations, 2 trial bookings.'),
        ('4. Operations', 'Kitchen access, equipment, staff per event size, delivery, food safety and capacity per week.',
         'Licensed shared kitchen, 2 event staff per 50 guests, one van. Capacity: 3 events a week.'),
        ('5. Marketing and sales', 'Channels, repeat clients, the booking and deposit process.',
         'Direct outreach to offices, repeat-booking discount, 50% deposit at booking.'),
        ('6. Cost of one event', 'Food and packaging, event labor, delivery and equipment, contribution per event.',
         'Food $700 + labor $450 + delivery/equipment $150 = $1,300 cost. Revenue $2,000. Contribution $700 (35%).'),
        ('7. Startup costs', 'Equipment, vehicle, licenses and insurance, first ingredients, launch marketing, cash reserve.',
         'Total $40,000 including a $10,000 working capital reserve.'),
        ('8. 12-month financial plan', 'Events per month, average revenue, food and labor %, fixed overhead, operating profit, lowest cash week.',
         '96 events × $2,750 average = $264,000 revenue; operating profit $27,840 after $93,600 fixed overhead.'),
        ('9. Risks and review gates', 'What you will check after the first 10 events and what would change the plan.',
         'Review food cost %, setup time and client feedback after 10 events before adding a second menu.'),
    ]
    for head, prompt, ex in secs:
        d.add_heading(head, 1); d.add_paragraph(prompt)
        p = d.add_paragraph(ex)
        for r in p.runs: r.font.color.rgb = GREY; r.font.italic = True
        d.add_paragraph('Your entry: ' + '_' * 70)
    d.add_heading('Startup costs (example)', 1)
    t = d.add_table(rows=1, cols=3); t.style = 'Light Grid Accent 1'
    for i, x in enumerate(['Item', 'Example', 'Yours']): t.rows[0].cells[i].text = x
    for row in [('Kitchen equipment', '$18,500'), ('Van deposit', '$6,000'), ('Licenses and insurance', '$2,400'),
                ('First ingredients and packaging', '$1,600'), ('Launch marketing', '$1,500'), ('Working capital reserve', '$10,000'), ('Total', '$40,000')]:
        c = t.add_row().cells; c[0].text, c[1].text, c[2].text = row[0], row[1], ''
    p = OUT / 'catering-business-plan-template.docx'; d.save(p); to_pdf(p)


def catering_xlsx():
    NAVY = '193D48'; HEAD = PatternFill('solid', fgColor='E6F0ED'); IN = PatternFill('solid', fgColor='FFF7E6')
    B = Font(bold=True, color=NAVY); th = Side(style='thin', color='C3D4CE'); BOX = Border(left=th, right=th, top=th, bottom=th)
    USD = '"$"#,##0'
    wb = Workbook()
    s = wb.active; s.title = 'Startup costs'
    s['A1'] = 'Catering startup costs (fictional Cedar Table example; replace with your quotes)'; s['A1'].font = Font(bold=True, size=13, color=NAVY)
    items = [('Kitchen equipment', 18500), ('Van deposit', 6000), ('Licenses and insurance', 2400), ('First ingredients and packaging', 1600),
             ('Launch marketing', 1500), ('Working capital reserve', 10000)] + [('', None)] * 4
    for i, h in enumerate(['Item', 'Amount'], 1):
        c = s.cell(row=3, column=i, value=h); c.font = B; c.fill = HEAD; c.border = BOX
    for r, (k, v) in enumerate(items, 4):
        a = s.cell(row=r, column=1, value=k); a.fill = IN; a.border = BOX
        b = s.cell(row=r, column=2, value=v); b.fill = IN; b.border = BOX; b.number_format = USD
    s['A14'] = 'Total'; s['A14'].font = B; s['B14'] = '=SUM(B4:B13)'; s['B14'].number_format = USD; s['B14'].font = B
    s.column_dimensions['A'].width = 34; s.column_dimensions['B'].width = 14

    e = wb.create_sheet('One event')
    e['A1'] = 'Cost and contribution of one event'; e['A1'].font = Font(bold=True, size=13, color=NAVY)
    rows = [('Guests', 50, '0'), ('Price per guest', 40, USD), ('Food and packaging', 700, USD), ('Event labor', 450, USD), ('Delivery and equipment', 150, USD)]
    for r, (k, v, f) in enumerate(rows, 3):
        e.cell(row=r, column=1, value=k).border = BOX
        c = e.cell(row=r, column=2, value=v); c.fill = IN; c.border = BOX; c.number_format = f
    calc = [('Event revenue', '=B3*B4', USD), ('Event cost', '=SUM(B5:B7)', USD), ('Contribution', '=B8-B9', USD), ('Contribution %', '=IF(B8=0,"",B10/B8)', '0.0%')]
    for r, (k, f, n) in enumerate(calc, 8):
        e.cell(row=r, column=1, value=k).font = B
        c = e.cell(row=r, column=2, value=f); c.number_format = n; c.border = BOX
    e.column_dimensions['A'].width = 26; e.column_dimensions['B'].width = 14

    f = wb.create_sheet('12-month forecast')
    f['A1'] = '12-month catering forecast'; f['A1'].font = Font(bold=True, size=13, color=NAVY)
    f['A2'] = 'Yellow cells are inputs. Example: 8 events a month at a $2,750 average.'
    inputs = [('Food and packaging % of revenue', 0.32, '0%'), ('Event labor % of revenue', 0.22, '0%'), ('Fixed overhead per month', 7800, USD)]
    for r, (k, v, n) in enumerate(inputs, 3):
        f.cell(row=r, column=1, value=k)
        c = f.cell(row=r, column=2, value=v); c.fill = IN; c.number_format = n; c.border = BOX
    heads = ['Month', 'Events', 'Average revenue per event', 'Revenue', 'Food and packaging', 'Event labor', 'Gross profit', 'Fixed overhead', 'Operating profit']
    for i, h in enumerate(heads, 1):
        c = f.cell(row=7, column=i, value=h); c.font = B; c.fill = HEAD; c.border = BOX; c.alignment = Alignment(wrap_text=True)
    for m in range(1, 13):
        r = 7 + m
        f.cell(row=r, column=1, value=m).border = BOX
        for col, v in ((2, 8), (3, 2750)):
            c = f.cell(row=r, column=col, value=v); c.fill = IN; c.border = BOX
            if col == 3: c.number_format = USD
        for col, formula in ((4, f'=B{r}*C{r}'), (5, f'=D{r}*$B$3'), (6, f'=D{r}*$B$4'), (7, f'=D{r}-E{r}-F{r}'), (8, '=$B$5'), (9, f'=G{r}-H{r}')):
            c = f.cell(row=r, column=col, value=formula); c.number_format = USD; c.border = BOX
    f.cell(row=20, column=1, value='Total').font = B
    f.cell(row=20, column=2, value='=SUM(B8:B19)').font = B
    for col in range(4, 10):
        L = 'ABCDEFGHI'[col - 1]
        c = f.cell(row=20, column=col, value=f'=SUM({L}8:{L}19)'); c.number_format = USD; c.font = B
    f['A22'] = 'Deposits arrive before events, but food and staff are paid around the event date: also check the lowest cash week.'
    for col, w in zip('ABCDEFGHI', (32, 9, 14, 12, 14, 12, 12, 12, 14)): f.column_dimensions[col].width = w
    wb.save(OUT / 'catering-financial-plan.xlsx')


def kanban_pdf():
    pdfmetrics.registerFont(TTFont('NX', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
    pdfmetrics.registerFont(TTFont('NXBold', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
    NAVY, TEAL, LINE, MUTED, SOFT = HexColor('#193d48'), HexColor('#176d66'), HexColor('#c3d4ce'), HexColor('#4c6068'), HexColor('#eef4f2')
    w, h = 792, 612
    c = canvas.Canvas(str(OUT / 'kanban-board-printable.pdf'), pagesize=(w, h))
    c.setTitle('Printable Kanban Board | NexalyPlanner'); c.setAuthor('NexalyPlanner')
    c.setFillColor(NAVY); c.setFont('NXBold', 20); c.drawString(40, h - 50, 'Personal Kanban board')
    c.setFont('NX', 9); c.setFillColor(MUTED)
    c.drawString(40, h - 66, 'Write one task per sticky note or box. Move it left to right. Keep Doing to 2 cards: finish one before starting another.')
    cols = [('Ready', 'Next tasks, each with a first action'), ('Doing  (limit: 2)', 'Only what you are working on now'), ('Waiting', 'Blocked: note who or what you need'), ('Done', 'Finished this week')]
    cw, top, bottom = (w - 80 - 30) / 4, h - 84, 50
    for i, (t, sub) in enumerate(cols):
        x = 40 + i * (cw + 10)
        c.setFillColor(SOFT); c.rect(x, top - 40, cw, 40, stroke=0, fill=1)
        c.setStrokeColor(LINE); c.rect(x, bottom, cw, top - bottom, stroke=1, fill=0)
        c.setFillColor(TEAL); c.setFont('NXBold', 12); c.drawString(x + 8, top - 18, t)
        c.setFillColor(MUTED); c.setFont('NX', 7.5); c.drawString(x + 8, top - 32, sub)
        n = 2 if i == 1 else 6
        bh = (top - 50 - bottom - 10) / n - 8
        for k in range(n):
            y = top - 50 - (k + 1) * (bh + 8)
            c.setStrokeColor(HexColor('#dbe5e1')); c.roundRect(x + 8, y, cw - 16, bh, 4, stroke=1, fill=0)
            c.setFillColor(MUTED); c.setFont('NX', 6.5); c.drawString(x + 13, y + bh - 10, 'Task')
            c.drawString(x + 13, y + 8, 'First action / note')
    c.setStrokeColor(LINE); c.line(40, 34, w - 40, 34)
    c.setFont('NX', 7.5); c.setFillColor(MUTED); c.drawString(40, 22, 'Printable Kanban board · US Letter landscape, prints on A4')
    c.drawRightString(w - 40, 22, 'Free printable from nexalyplanner.com/tools/free-kanban-board/')
    c.showPage(); c.save()


if __name__ == '__main__':
    catering_doc(); catering_xlsx(); kanban_pdf()
    for n in ('user-manual-template.docx', 'user-manual-example.docx'):
        to_pdf(OUT / n)
    print('built')
