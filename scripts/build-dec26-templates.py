"""Build the Dec 26 2026 downloads for existing pages:
- downloads/ar-aging-report-example.xlsx: the five-invoice fictional ledger with days-overdue and bucket formulas
- downloads/executive-summary-template.docx (+ .pdf): one-page Cedar Table sample + fill-in outline
- downloads/appointment-schedule-template.xlsx: weekly availability grid + booking log with conflict check
All examples are fictional and match the HTML pages.
"""
import datetime as dt
import shutil
import subprocess
from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'downloads'
NAVY = '193D48'
HEAD = PatternFill('solid', fgColor='E6F0ED'); IN = PatternFill('solid', fgColor='FFF7E6')
B = Font(bold=True, color=NAVY); TH = Side(style='thin', color='C3D4CE'); BOX = Border(left=TH, right=TH, top=TH, bottom=TH)
USD = '"$"#,##0'


def head_row(ws, row, heads):
    for i, h in enumerate(heads, 1):
        c = ws.cell(row=row, column=i, value=h); c.font = B; c.fill = HEAD; c.border = BOX; c.alignment = Alignment(wrap_text=True)


def ar_aging():
    wb = Workbook(); ws = wb.active; ws.title = 'Aging report'
    ws['A1'] = 'Accounts receivable aging report example (fictional customers)'; ws['A1'].font = Font(bold=True, size=13, color=NAVY)
    ws['A2'] = 'Report date'; ws['B2'] = dt.date(2026, 11, 27); ws['B2'].fill = IN; ws['B2'].number_format = 'yyyy-mm-dd'
    ws['D2'] = 'Change the report date to re-age every invoice. Yellow cells are inputs.'
    head_row(ws, 4, ['Customer', 'Invoice', 'Due date', 'Open balance', 'Days overdue', 'Current', '1-30', '31-60', '61-90', '91+'])
    data = [('North', 'N-100', dt.date(2026, 11, 27), 600), ('East', 'E-101', dt.date(2026, 10, 28), 750), ('East', 'E-102', dt.date(2026, 10, 27), 400),
            ('West', 'W-103', dt.date(2026, 8, 28), 250), ('South', 'S-104', dt.date(2026, 9, 27), 210)] + [('', '', None, None)] * 10
    for r, (cu, inv, due, bal) in enumerate(data, 5):
        for col, v in enumerate((cu, inv, due, bal), 1):
            c = ws.cell(row=r, column=col, value=v); c.fill = IN; c.border = BOX
        ws.cell(row=r, column=3).number_format = 'yyyy-mm-dd'; ws.cell(row=r, column=4).number_format = USD
        ws.cell(row=r, column=5, value=f'=IF(C{r}="","",MAX($B$2-C{r},0))').border = BOX
        rules = [f'=IF(OR(D{r}="",E{r}=""),"",IF(E{r}=0,D{r},0))', f'=IF(OR(D{r}="",E{r}=""),"",IF(AND(E{r}>=1,E{r}<=30),D{r},0))',
                 f'=IF(OR(D{r}="",E{r}=""),"",IF(AND(E{r}>=31,E{r}<=60),D{r},0))', f'=IF(OR(D{r}="",E{r}=""),"",IF(AND(E{r}>=61,E{r}<=90),D{r},0))',
                 f'=IF(OR(D{r}="",E{r}=""),"",IF(E{r}>90,D{r},0))']
        for k, f in enumerate(rules, 6):
            c = ws.cell(row=r, column=k, value=f); c.number_format = USD; c.border = BOX
    ws['A21'] = 'Total'; ws['A21'].font = B
    for col in 'DFGHIJ':
        c = ws[f'{col}21']; c.value = f'=SUM({col}5:{col}20)'; c.number_format = USD; c.font = B
    ws['A22'] = '% of total'; ws['A22'].font = B
    for col in 'FGHIJ':
        c = ws[f'{col}22']; c.value = f'=IF($D$21=0,"",{col}21/$D$21)'; c.number_format = '0%'
    ws['A24'] = 'Example check: on Nov 27 the total is $2,210. Set the date to 2026-12-04 and E-101 to $500 after the $250 payment: total $1,960.'
    for col, w in zip('ABCDEFGHIJ', (12, 10, 12, 13, 12, 11, 11, 11, 11, 11)): ws.column_dimensions[col].width = w
    s = wb.create_sheet('By customer')
    s['A1'] = 'Summary by customer (sums from the Aging report sheet)'; s['A1'].font = Font(bold=True, size=13, color=NAVY)
    head_row(s, 3, ['Customer', 'Current', '1-30', '31-60', '61-90', '91+', 'Total'])
    for r, cu in enumerate(['North', 'East', 'South', 'West'] + [''] * 6, 4):
        c = s.cell(row=r, column=1, value=cu); c.fill = IN; c.border = BOX
        for k, col in enumerate('FGHIJ', 2):
            c = s.cell(row=r, column=k, value=f"=IF($A{r}=\"\",\"\",SUMIF('Aging report'!$A$5:$A$20,$A{r},'Aging report'!{col}$5:{col}$20))"); c.number_format = USD; c.border = BOX
        c = s.cell(row=r, column=7, value=f'=IF($A{r}="","",SUM(B{r}:F{r}))'); c.number_format = USD; c.border = BOX
    for col, w in zip('ABCDEFG', (12, 11, 11, 11, 11, 11, 12)): s.column_dimensions[col].width = w
    wb.save(OUT / 'ar-aging-report-example.xlsx')


def to_pdf(path):
    soffice = shutil.which('soffice') or shutil.which('libreoffice')
    if soffice:
        subprocess.run([soffice, '--headless', '--convert-to', 'pdf', '--outdir', str(OUT), str(path)], check=True, capture_output=True)


def exec_summary():
    d = Document(); st = d.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(10.5)
    t = d.add_heading('Executive Summary: Cedar Table Catering (sample)', 0)
    for r in t.runs: r.font.color.rgb = RGBColor(0x19, 0x3D, 0x48)
    d.add_paragraph('Fictional one-page sample. All figures are assumptions, not operating results or market rates. '
                    'Guide: https://nexalyplanner.com/journal/business-plan-executive-summary-example/')
    rows = [
        ('Business and stage', 'Cedar Table is a proposed off-site catering business serving small weekday office events in a defined local service area.'),
        ('Customer and problem', 'Office administrators who need a reliable delivered lunch for about 50 guests without managing several suppliers.'),
        ('Offer and delivery', 'One fixed lunch menu for 50 guests, delivered and set up. Capacity: 120 preparation hours a month, about five events.'),
        ('Evidence so far', 'Buyer interviews and paid pilot proposals in progress. No booked events are claimed yet.'),
        ('Economics', '$40 per guest = $2,000 per event. Food $700, labor $450, delivery and equipment $150: $700 contribution. '
                      'Five events = $3,500 contribution; minus $2,000 monthly overhead = $1,500 before tax, financing and owner pay.'),
        ('Funding', '$18,000: $9,000 equipment, $3,000 setup and deposits, $2,000 launch working cash, $4,000 reserve. '
                    '$10,000 owner funding confirmed in plan; $8,000 external funding requested, not yet approved.'),
        ('Next decision', 'Run a timed pilot before accepting a full calendar. Pause expansion if service, contribution or cash timing fails the check.'),
    ]
    tb = d.add_table(rows=0, cols=2); tb.style = 'Light Grid Accent 1'
    for k, v in rows:
        c = tb.add_row().cells; c[0].text = k; c[1].text = v
    d.add_page_break()
    d.add_heading('Your executive summary (one page)', 1)
    d.add_paragraph('[Business] is a [stage] business that sells [offer] to [specific buyer] in [market]. We earn [price or pricing model] per '
                    '[sales unit], with [evidence] supporting the plan so far. Our base case assumes [sales volume and period] and [main costs]. '
                    'We need [total funding] for [uses], with [confirmed funding] available and [remaining funding] still to secure. '
                    'Our next decision is [action] after we verify [milestone or constraint].')
    for k, _ in rows:
        d.add_heading(k, 2); d.add_paragraph('_' * 85)
    p = OUT / 'executive-summary-template.docx'; d.save(p); to_pdf(p)


def appointments():
    wb = Workbook(); a = wb.active; a.title = 'Weekly availability'
    a['A1'] = 'Weekly availability grid: mark each 30-minute slot (fictional example for Room A)'; a['A1'].font = Font(bold=True, size=13, color=NAVY)
    a['A2'] = 'Use: Open = can be booked, Booked = taken, Hold = tentative, Off = not available.'
    days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
    head_row(a, 4, ['Time'] + days)
    times = [f'{h:02d}:{m:02d}' for h in range(8, 18) for m in (0, 30)]
    sample = {('09:00', 'Mon'): 'Booked', ('09:30', 'Mon'): 'Booked', ('10:00', 'Mon'): 'Hold', ('13:00', 'Wed'): 'Booked', ('15:30', 'Fri'): 'Booked'}
    for r, t in enumerate(times, 5):
        a.cell(row=r, column=1, value=t).border = BOX
        for k, dname in enumerate(days, 2):
            v = 'Off' if dname in ('Sat', 'Sun') or t == '12:00' or t == '12:30' else sample.get((t, dname), 'Open')
            c = a.cell(row=r, column=k, value=v); c.fill = IN; c.border = BOX; c.alignment = Alignment(horizontal='center')
    last = 4 + len(times)
    a.cell(row=last + 2, column=1, value='Open slots').font = B
    for k in range(2, 9):
        L = 'ABCDEFGH'[k - 1]
        a.cell(row=last + 2, column=k, value=f'=COUNTIF({L}5:{L}{last},"Open")')
    a.column_dimensions['A'].width = 10
    for L in 'BCDEFGH': a.column_dimensions[L].width = 10
    b = wb.create_sheet('Booking log')
    b['A1'] = 'Booking log: one row per appointment. Conflict = starts before the previous booking (plus buffer) in the same location ends.'; b['A1'].font = Font(bold=True, size=12, color=NAVY)
    b['A2'] = 'Keep rows sorted by Location, Date and Start.'
    head_row(b, 4, ['Date', 'Start', 'End', 'Buffer after (min)', 'Client / meeting', 'Location', 'Status', 'Free from', 'Conflict?'])
    rows = [(dt.date(2026, 12, 7), dt.time(9, 0), dt.time(9, 30), 15, 'Client intake', 'Room A', 'Confirmed'),
            (dt.date(2026, 12, 7), dt.time(9, 45), dt.time(10, 15), 10, 'Follow-up', 'Room A', 'Confirmed'),
            (dt.date(2026, 12, 7), dt.time(10, 25), dt.time(11, 0), 0, 'Review', 'Room A', 'Tentative'),
            (dt.date(2026, 12, 7), dt.time(10, 50), dt.time(11, 20), 0, 'New request', 'Room A', 'Requested')] + [(None,) * 7] * 16
    for r, row in enumerate(rows, 5):
        for col, v in enumerate(row, 1):
            c = b.cell(row=r, column=col, value=v); c.fill = IN; c.border = BOX
        b.cell(row=r, column=1).number_format = 'yyyy-mm-dd'
        for col in (2, 3): b.cell(row=r, column=col).number_format = 'hh:mm'
        c = b.cell(row=r, column=8, value=f'=IF(C{r}="","",C{r}+D{r}/1440)'); c.number_format = 'hh:mm'; c.border = BOX
        f = ('=IF(B{r}="","",IF(AND(A{r}=A{p},F{r}=F{p},B{r}<H{p}),"Conflict","OK"))' if r > 5 else '=IF(B{r}="","","OK")').format(r=r, p=r - 1)
        b.cell(row=r, column=9, value=f).border = BOX
    for L, w in zip('ABCDEFGHI', (12, 8, 8, 10, 18, 10, 11, 10, 10)): b.column_dimensions[L].width = w
    wb.save(OUT / 'appointment-schedule-template.xlsx')


if __name__ == '__main__':
    ar_aging(); exec_summary(); appointments(); print('built')
