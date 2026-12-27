"""Build Excel, Word and PDF versions of the 11 templates that only had CSV files.

Excel: project timeline and roadmap, sales plan, growth plan, business model, event plan, to-do list, wheel of life.
Word + PDF: project charter, individual development plan, personal values worksheet.
PDF: to-do list, event checklist, wheel of life.
Every Excel file has a blank "Template" sheet and a filled "Example" sheet that matches the page.
All examples are fictional.

Usage: python3 scripts/build-dec27-templates.py
"""
import csv
import datetime as dt
import importlib.util
import math
import shutil
import subprocess
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from openpyxl import Workbook
from openpyxl.chart import RadarChart, Reference
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('dec22', HERE / 'build-dec22-printables.py')
d22 = importlib.util.module_from_spec(spec); spec.loader.exec_module(d22)

ROOT = HERE.parent
OUT = ROOT / 'downloads'
CSV = ROOT / 'downloads/templates'
INK = '193D48'
HEAD = PatternFill('solid', fgColor='193D48'); IN = PatternFill('solid', fgColor='FFF7E6'); CALC = PatternFill('solid', fgColor='E6F0ED')
SIDE = Side(style='thin', color='C3D4CE'); BOX = Border(left=SIDE, right=SIDE, top=SIDE, bottom=SIDE)
USD = '"$"#,##0'; DATE = 'mmm d, yyyy'
D = dt.date


def example(name):
    with open(CSV / f'{name}-example.csv', encoding='utf-8-sig', newline='') as f:
        rows = list(csv.reader(f))
    return rows[1:]


def sheet(wb, title, heading, note, widths):
    ws = wb.create_sheet(title)
    ws['A1'] = heading; ws['A1'].font = Font(bold=True, size=15, color=INK)
    ws['A2'] = note; ws['A2'].font = Font(italic=True, color='4C6068')
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=len(widths))
    ws['A2'].alignment = Alignment(wrap_text=True, vertical='top'); ws.row_dimensions[2].height = 32
    for i, w in enumerate(widths): ws.column_dimensions['ABCDEFGHIJKLMNOPQRSTUVWXYZ'[i]].width = w
    ws.sheet_view.showGridLines = False
    return ws


def heads(ws, row, names):
    for i, n in enumerate(names, 1):
        c = ws.cell(row=row, column=i, value=n); c.font = Font(bold=True, color='FFFFFF'); c.fill = HEAD; c.border = BOX
        c.alignment = Alignment(wrap_text=True, vertical='center')
    ws.row_dimensions[row].height = 30


def cell(ws, ref, value=None, fmt=None, calc=False, bold=False):
    c = ws[ref]; c.value = value; c.fill = CALC if calc else IN; c.border = BOX
    c.alignment = Alignment(wrap_text=True, vertical='top', horizontal='center' if fmt else None)
    if fmt: c.number_format = fmt
    if bold: c.font = Font(bold=True, color=INK)
    return c


def pick(ws, area, options):
    v = DataValidation(type='list', formula1='"' + ','.join(options) + '"', allow_blank=True); ws.add_data_validation(v); v.add(area)


def flag(ws, area, formula, color):
    ws.conditional_formatting.add(area, FormulaRule(formula=[formula], fill=PatternFill('solid', bgColor=color)))


def finish(wb, name, header_row, wide=True, pages=1):
    del wb['Sheet']
    for ws in wb:
        d22.print_setup(ws, header_row, landscape_page=wide); ws.page_setup.fitToHeight = pages
    d22.save_calculated(wb, OUT / name)


HOW = 'Yellow cells are for you to fill in. Green cells calculate by themselves.'


def timeline():
    wb = Workbook(); rows = example('batch-3/project-timeline-template')
    for title, data in (('Template', []), ('Example', rows)):
        ws = sheet(wb, title, 'Project timeline' + (' (fictional example)' if data else ''), HOW + ' Finish dates skip Saturdays and Sundays. Holidays are not skipped.', (7, 34, 14, 15, 12, 15, 16, 14))
        heads(ws, 4, ['ID', 'Task', 'Waits for', 'Start', 'Workdays', 'Finish', 'Owner', 'Status'])
        done = {'A': 'Done'}
        for r in range(5, 30):
            x = data[r - 5] if r - 5 < len(data) else None
            s, f = (D.fromisoformat(x[3]), D.fromisoformat(x[4])) if x else (None, None)
            days = sum((s + dt.timedelta(i)).weekday() < 5 for i in range((f - s).days + 1)) if x else None
            for col, v, fm in (('A', x and x[0], None), ('B', x and x[1], None), ('C', x and x[2], None), ('D', s, DATE), ('E', days, '0'), ('G', x and x[5], None), ('H', x and 'Not started', None)):
                cell(ws, f'{col}{r}', v or None, fm)
            cell(ws, f'F{r}', f'=IF(OR(D{r}="",E{r}=""),"",WORKDAY(D{r}-1,E{r}))', DATE, calc=True)
        pick(ws, 'H5:H29', ['Not started', 'In progress', 'Blocked', 'Done'])
        flag(ws, 'A5:H29', '$H5="Done"', 'DDEFE3'); flag(ws, 'A5:H29', '$H5="Blocked"', 'F8DDD3')
        cell(ws, 'F31', '=IF(COUNT(F5:F29)=0,"",MAX(F5:F29))', DATE, calc=True, bold=True); ws['E31'] = 'Project ends'; ws['E31'].font = Font(bold=True, color=INK)
        ws.freeze_panes = 'C5'
    finish(wb, 'project-timeline-template.xlsx', 4)


def roadmap():
    wb = Workbook(); rows = example('batch-3/project-roadmap-template')
    for title, data in (('Template', []), ('Example', rows)):
        ws = sheet(wb, title, 'Project roadmap' + (' (fictional example)' if data else ''), 'One clear outcome per row. On the decision date, decide to continue, change or stop.', (10, 32, 30, 30, 16, 18, 14))
        heads(ws, 4, ['Quarter', 'Outcome', 'How you will measure it', 'What it depends on', 'Decision date', 'Owner', 'Decision'])
        for r in range(5, 17):
            x = data[r - 5] if r - 5 < len(data) else None
            q = x[0] if x else (f'Q{(r - 5) // 3 + 1}' if not data else None)
            for col, v, fm in zip('ABCDEFG', (q, x and x[1], x and x[2], x and x[3], x and D.fromisoformat(x[4]), x and x[5], None), (None, None, None, None, DATE, None, None)):
                cell(ws, f'{col}{r}', v, fm)
            ws.row_dimensions[r].height = 32
        pick(ws, 'A5:A16', ['Q1', 'Q2', 'Q3', 'Q4']); pick(ws, 'G5:G16', ['Continue', 'Change', 'Stop'])
        ws.freeze_panes = 'B5'
    finish(wb, 'project-roadmap-template.xlsx', 4)


def sales():
    wb = Workbook()
    for title, v in (('Template', None), ('Example', (12000, 1500, .25, 6))):
        ws = sheet(wb, title, 'Monthly sales plan' + (' (fictional example)' if v else ''), HOW, (38, 18, 52))
        heads(ws, 4, ['Your numbers', 'Value', 'Where to find it'])
        for r, (a, b, fm, n) in enumerate((('Monthly revenue target', 0, USD, 'The target you agreed for the month'), ('Average deal value', 1, USD, 'Average of recent paid deals of the same type'), ('Win rate', 2, '0%', 'Won deals ÷ qualified opportunities in the same period'), ('New clients you can serve', 3, '0', 'Free delivery or onboarding slots this month')), 5):
            cell(ws, f'A{r}', a).fill = PatternFill(); cell(ws, f'B{r}', v[b] if v else None, fm); cell(ws, f'C{r}', n).fill = PatternFill()
        heads(ws, 10, ['Your plan', 'Result', 'What it means'])
        for r, (a, f, fm, n) in enumerate((('Deals to win', '=IF(OR(B5="",N(B6)<=0),"",ROUNDUP(B5/B6,0))', '0', 'Target ÷ average deal value, rounded up'),
                ('Qualified opportunities needed', '=IF(OR(B11="",N(B7)<=0),"",ROUNDUP(B11/B7,0))', '0', 'Deals to win ÷ win rate, rounded up'),
                ('Clients over capacity', '=IF(OR(B11="",B8=""),"",MAX(B11-B8,0))', '0', 'Above 0 means you cannot serve every win this month'),
                ('Revenue you can deliver', '=IF(OR(B11="",B8=""),"",MIN(B11,B8)*B6)', USD, 'Deals you can serve × average deal value'),
                ('Gap to target', '=IF(B14="","",MAX(B5-B14,0))', USD, 'Close it with capacity, price or timing')), 11):
            cell(ws, f'A{r}', a).fill = PatternFill(); cell(ws, f'B{r}', f, fm, calc=True, bold=True); cell(ws, f'C{r}', n).fill = PatternFill()
        flag(ws, 'B13', 'N(B13)>0', 'F8DDD3')
        heads(ws, 18, ['Action', 'Due date', 'Owner and next step'])
        acts = [('Agree two extra onboarding slots', D(2026, 12, 11), 'Operations lead: check staff hours'), ('Review open opportunities', D(2026, 12, 14), 'Sales lead: remove deals with no next step')] if v else []
        for r in range(19, 29):
            x = acts[r - 19] if r - 19 < len(acts) else (None,) * 3
            cell(ws, f'A{r}', x[0]); cell(ws, f'B{r}', x[1], DATE); cell(ws, f'C{r}', x[2])
    finish(wb, 'sales-plan-template.xlsx', 4, wide=False)


def growth():
    wb = Workbook()
    for title, v in (('Template', None), ('Example', (40, 250, 48, 250, 48, 0))):
        ws = sheet(wb, title, '90-day business growth plan' + (' (fictional example)' if v else ''), HOW, (34, 16, 16, 16, 40))
        heads(ws, 4, ['Monthly numbers', 'Now', 'Day 90 target', 'Change', 'Note'])
        cell(ws, 'A5', 'Jobs or orders per month'); cell(ws, 'A6', 'Average price'); cell(ws, 'A7', 'Revenue per month'); cell(ws, 'A8', 'Jobs you have capacity for'); cell(ws, 'A9', 'Slots kept for urgent work'); cell(ws, 'A10', 'Jobs over capacity')
        for r in range(5, 11): ws[f'A{r}'].fill = PatternFill()
        for ref, i, fm in (('B5', 0, '0'), ('B6', 1, USD), ('C5', 2, '0'), ('C6', 3, USD), ('C8', 4, '0'), ('C9', 5, '0')): cell(ws, ref, v[i] if v else None, fm)
        for c in 'BC': cell(ws, f'{c}7', f'=IF(OR({c}5="",{c}6=""),"",{c}5*{c}6)', USD, calc=True, bold=True)
        cell(ws, 'C10', '=IF(OR(C5="",C8=""),"",MAX(C5-(C8-N(C9)),0))', '0', calc=True, bold=True)
        for r in (5, 6, 7): cell(ws, f'D{r}', f'=IF(OR(N(B{r})=0,C{r}=""),"",C{r}/B{r}-1)', '0%', calc=True)
        for r, n in ((5, 'Use one normal month as your starting point'), (6, 'Use the price after discounts'), (7, 'Jobs × average price'), (8, 'Staff hours or slots available'), (9, 'Leave some room so one bad week does not break the plan'), (10, 'Above 0 means you need more slots, a higher price or a later date')): cell(ws, f'E{r}', n).fill = PatternFill()
        flag(ws, 'C10', 'N(C10)>0', 'F8DDD3')
        heads(ws, 13, ['Action', 'Owner', 'Due', 'Status', 'Proof it worked'])
        acts = [('Open 8 more booking slots', 'Operations lead', D(2027, 1, 8), 'In progress', 'Slots visible in the booking calendar'), ('Follow up quotes after 3 days', 'Owner', D(2027, 1, 15), 'Not started', 'Quotes answered, by week'), ('Compare results with this plan', 'Owner', D(2027, 3, 31), 'Not started', 'Completed jobs × real price')] if v else []
        for r in range(14, 24):
            x = acts[r - 14] if r - 14 < len(acts) else (None,) * 5
            for col, val, fm in zip('ABCDE', x, (None, None, DATE, None, None)): cell(ws, f'{col}{r}', val, fm)
        pick(ws, 'D14:D23', ['Not started', 'In progress', 'Blocked', 'Done'])
    finish(wb, 'business-growth-plan-template.xlsx', 4)


def model():
    wb = Workbook(); rows = example('batch-1/business-model-template')
    asks = [('Customer', 'Who buys, and how often?'), ('Problem', 'What do they need fixed?'), ('Offer', 'What do you sell, and at what price?'), ('How they find you', 'Which one or two channels?'), ('How you deliver', 'Who does what, and how long does it take?'), ('Costs', 'What does each sale cost, and what do you pay every month?')]
    filled = {'Customer': (rows[0][1], rows[0][2], rows[0][3]), 'Problem': ('Cafés run out of cups and napkins midweek', 'Ask when they last ran out', 'Week 1'), 'Offer': (rows[1][1], rows[1][2], rows[1][3]), 'How they find you': ('Visits to local cafés', 'Count visits, trials and orders', 'Week 2'), 'How you deliver': ('One weekly delivery route', 'Time two real routes', 'Week 3'), 'Costs': (rows[2][1] + '; $600 a month fixed', rows[2][2], rows[2][3])}
    for title, ex in (('Template', False), ('Example', True)):
        ws = sheet(wb, title, 'One-page business model' + (' (fictional example)' if ex else ''), HOW, (24, 34, 40, 34, 14))
        heads(ws, 4, ['Area', 'Question', 'Your answer', 'How you will check it', 'Check by'])
        for r, (a, q) in enumerate(asks, 5):
            x = filled[a] if ex else (None,) * 3
            cell(ws, f'A{r}', a, bold=True).fill = PatternFill(); cell(ws, f'B{r}', q).fill = PatternFill()
            for col, val in zip('CDE', x): cell(ws, f'{col}{r}', val)
            ws.row_dimensions[r].height = 34
        heads(ws, 13, ['Do the numbers work?', 'Per sale or month', 'What it means'])
        inp = [('Price per sale', 80, 'What one customer pays'), ('Cost of the item', 38, 'Materials or contents'), ('Packing and other cost', 4, 'Per sale'), ('Delivery cost', 8, 'Per sale'), ('Fixed cost per month', 600, 'Rent, software, insurance'), ('Sales you expect per month', 24, 'Use a careful guess')]
        for r, (a, n, m) in enumerate(inp, 14):
            cell(ws, f'A{r}', a).fill = PatternFill(); cell(ws, f'B{r}', n if ex else None, '0' if r == 19 else USD); cell(ws, f'C{r}', m).fill = PatternFill()
        for r, (a, f, fm, m) in enumerate((('Left over from each sale', '=IF(B14="","",B14-SUM(B15:B17))', USD, 'Price minus the cost of that sale'), ('Sales needed to break even', '=IF(OR(B20="",B18=""),"",IF(B20<=0,"Not possible",ROUNDUP(B18/B20,0)))', '0', 'Fixed cost ÷ left over, rounded up'), ('Profit at expected sales', '=IF(OR(B20="",B18="",B19=""),"",B20*B19-B18)', '"$"#,##0;-"$"#,##0', 'Before tax and your own pay')), 20):
            cell(ws, f'A{r}', a, bold=True).fill = PatternFill(); cell(ws, f'B{r}', f, fm, calc=True, bold=True); cell(ws, f'C{r}', m).fill = PatternFill()
    finish(wb, 'business-model-template.xlsx', 4)


def event():
    wb = Workbook(); rows = example('batch-3/event-planning-template')
    for title, data in (('Template', []), ('Example', rows)):
        ws = sheet(wb, title, 'Event plan and budget' + (' (fictional example)' if data else ''), HOW + ' Leave the actual cost empty until you know it.', (24, 16, 15, 14, 13, 13, 13, 34))
        heads(ws, 4, ['Item', 'Owner', 'Due', 'Status', 'Estimate', 'Actual', 'Over / under', 'Next step'])
        for r in range(5, 30):
            x = data[r - 5] if r - 5 < len(data) else None
            vals = (x[0], x[1], D.fromisoformat(x[2]), x[3], int(x[4]), int(x[5]), x[6]) if x else (None,) * 7
            if not data and r < 15: vals = (('Venue', 'Catering', 'Invitations', 'Decorations', 'Music or speaker', 'Equipment', 'Printing', 'Transport', 'Permits or insurance', 'Clean-up')[r - 5],) + (None,) * 6
            for col, val, fm in zip('ABCDEFH', vals, (None, None, DATE, None, USD, USD, None)): cell(ws, f'{col}{r}', val, fm)
            cell(ws, f'G{r}', f'=IF(OR(E{r}="",F{r}=""),"",F{r}-E{r})', '"$"#,##0;-"$"#,##0', calc=True)
        pick(ws, 'D5:D29', ['To do', 'Asked', 'Confirmed', 'Paid', 'Done'])
        ws['A31'] = 'Total'; ws['A31'].font = Font(bold=True, color=INK)
        for c in 'EFG': cell(ws, f'{c}31', f'=SUM({c}5:{c}29)', '"$"#,##0;-"$"#,##0', calc=True, bold=True)
        cell(ws, 'H31', '=IF(COUNT(E5:E29)=0,"",IF(COUNT(F5:F29)<COUNT(E5:E29),"Some actual costs are still missing","All costs entered"))', calc=True)
        flag(ws, 'G5:G29', 'N(G5)>0', 'F8DDD3'); ws.freeze_panes = 'B5'
    finish(wb, 'event-planning-template.xlsx', 4)


def todo():
    wb = Workbook(); rows = example('batch-2/to-do-list-template')
    for title, data in (('Template', []), ('Example', rows)):
        ws = sheet(wb, title, 'To-do list' + (' (fictional example)' if data else ''), 'Set the status to Done and the row turns green. Use Waiting when someone else has to act first.', (30, 42, 15, 11, 13, 12))
        heads(ws, 6, ['Task', 'Next step', 'Due date', 'Minutes', 'Status', 'Priority'])
        ws['A4'] = 'Minutes of work ready to start'; ws['A4'].font = Font(bold=True, color=INK); cell(ws, 'B4', '=SUMIF(E7:E46,"Ready",D7:D46)', '0', calc=True, bold=True)
        for r in range(7, 47):
            x = data[r - 7] if r - 7 < len(data) else None
            vals = (x[0], x[1], D.fromisoformat(x[2]), int(x[3]), x[4], 'High' if r == 7 else 'Normal') if x else (None,) * 6
            for col, val, fm in zip('ABCDEF', vals, (None, None, DATE, '0', None, None)): cell(ws, f'{col}{r}', val, fm)
        pick(ws, 'E7:E46', ['Ready', 'Waiting', 'Done']); pick(ws, 'F7:F46', ['High', 'Normal', 'Low'])
        flag(ws, 'A7:F46', '$E7="Done"', 'DDEFE3'); flag(ws, 'A7:F46', '$E7="Waiting"', 'ECECEC')
        ws.auto_filter.ref = 'A6:F46'; ws.freeze_panes = 'A7'
    finish(wb, 'to-do-list-template.xlsx', 6, pages=0)


AREAS = ['Work', 'Rest', 'Relationships', 'Learning', 'Finances', 'Home', 'Community', 'Recreation']


def wheel_xlsx():
    wb = Workbook(); ex = {x[0]: x for x in example('batch-3/wheel-of-life-worksheet')}
    more = {'Learning': ('5', 'One class, no practice time', 'Practice 20 minutes on Saturday', '6'), 'Finances': ('6', 'Bills paid, no savings plan', 'Set one automatic transfer', '7'), 'Home': ('7', 'Tidy, but repairs are waiting', 'Book the tap repair', '8'), 'Community': ('3', 'No contact with neighbors', 'Join one local event', '4'), 'Recreation': ('5', 'Hobby only once a month', 'Plan one hobby evening', '6')}
    for a, x in more.items(): ex[a] = (a, *x)
    for title, on in (('Template', False), ('Example', True)):
        ws = sheet(wb, title, 'Wheel of life' + (' (fictional example)' if on else ''), 'Score each area from 1 (not happy) to 10 (very happy). The chart draws your wheel. Score again at your next review.', (18, 12, 36, 36, 12, 11))
        heads(ws, 4, ['Area', 'Score now', 'Why this score?', 'One next step', 'Score later', 'Change'])
        for r, a in enumerate(AREAS, 5):
            x = ex[a] if on else (a, None, None, None, None)
            for col, val in zip('ABCDE', (a, on and int(x[1]) or None, x[2], x[3], on and int(x[4]) or None)): cell(ws, f'{col}{r}', val, '0' if col in 'BE' else None)
            cell(ws, f'F{r}', f'=IF(OR(B{r}="",E{r}=""),"",E{r}-B{r})', '+0;-0;0', calc=True)
        v = DataValidation(type='whole', operator='between', formula1='1', formula2='10', allow_blank=True, showErrorMessage=True, error='Enter a whole number from 1 to 10'); ws.add_data_validation(v); v.add('B5:B12'); v.add('E5:E12')
        ws['A14'] = 'Average'; ws['A14'].font = Font(bold=True, color=INK)
        for c in 'BE': cell(ws, f'{c}14', f'=IF(COUNT({c}5:{c}12)=0,"",AVERAGE({c}5:{c}12))', '0.0', calc=True, bold=True)
        ch = RadarChart(); ch.style = 26; ch.title = 'Your wheel'; ch.height = 11; ch.width = 17
        for col in (2, 5): ch.add_data(Reference(ws, min_col=col, min_row=4, max_row=12), titles_from_data=True)
        ch.type = 'marker'; ch.set_categories(Reference(ws, min_col=1, min_row=5, max_row=12)); ch.y_axis.scaling.min = 0; ch.y_axis.scaling.max = 10; ch.y_axis.delete = False; ch.x_axis.delete = False
        ws.add_chart(ch, 'A17')
    finish(wb, 'wheel-of-life-worksheet.xlsx', 4)


# ---------- PDFs ----------

def todo_pdf():
    c = d22.new(OUT / 'to-do-list-template.pdf', 'To-do list printable')
    for title, sub, groups in (('To-Do List', 'Write the next step, not just the task name.', None), ('Daily To-Do List', 'Three must-do tasks first. Everything else can wait.', ('Must do today', 'Do if there is time', 'Waiting for someone'))):
        d22.header(c, title, sub); d22.text(c, 36, d22.H - 98, 'Date: ____________________', 10)
        def lines(y, n, gap):
            for _ in range(n):
                d22.checkbox(c, 38, y, 11); c.setStrokeColor(d22.LINE); c.line(58, y - 2, 420, y - 2); c.line(430, y - 2, 500, y - 2); c.line(510, y - 2, 576, y - 2); y -= gap
            return y
        def cols(y):
            for x, t in ((58, 'Task and next step'), (430, 'Due'), (510, 'Minutes')): d22.text(c, x, y, t, 8, 'NXBold', d22.TEAL)
        if not groups: cols(d22.H - 124); lines(d22.H - 150, 25, 24)
        else:
            y = d22.H - 126
            for g, n in zip(groups, (3, 12, 5)):
                d22.text(c, 36, y, g, 12, 'NXSerif'); cols(y - 18); y = lines(y - 42, n, 24) - 14
        d22.foot(c); c.showPage()
    c.save()


def wheel_pdf():
    c = d22.new(OUT / 'wheel-of-life-worksheet.pdf', 'Wheel of life worksheet')
    names = ['Health', 'Work', 'Money', 'Family', 'Friends', 'Learning', 'Home', 'Fun']
    for title, sub, labels in (('Wheel of Life', 'Color each slice from the center out to your score. 1 = not happy, 10 = very happy.', names), ('Wheel of Life: your own areas', 'Write your own eight areas on the lines, then color each slice.', None)):
        d22.header(c, title, sub); cx, cy, R = d22.W / 2, 455, 190
        c.setStrokeColor(d22.LINE)
        for k in range(1, 11):
            c.setLineWidth(1.2 if k == 10 else .5); c.circle(cx, cy, R * k / 10)
        c.setStrokeColor(d22.NAVY); c.setLineWidth(1)
        for i in range(8):
            a = math.radians(90 - 45 * i); c.line(cx, cy, cx + R * math.cos(a), cy + R * math.sin(a))
            m = math.radians(90 - 45 * i - 22.5); x, y = cx + (R + 34) * math.cos(m), cy + (R + 16) * math.sin(m)
            d22.ctext(c, x, y, labels[i] if labels else '____________', 11 if labels else 8, 'NXBold')
        for k in (2, 4, 6, 8, 10): d22.text(c, cx + 2, cy + R * k / 10 - 8, str(k), 6.5, 'NX', d22.MUTED)
        y = 208
        for q in ('Which area matters most to you right now?', 'Why did you give it this score?', 'One small step I will take this week:', 'I will score my wheel again on:'):
            d22.text(c, 48, y, q, 9.5, 'NXBold'); c.setStrokeColor(d22.LINE); c.line(48, y - 24, d22.W - 48, y - 24); y -= 44
        d22.foot(c); c.showPage()
    c.save()


def event_pdf():
    c = d22.new(OUT / 'event-planning-checklist.pdf', 'Event planning checklist')
    d22.header(c, 'Event Planning Checklist', 'Work back from the event date. Change the timing to fit your event.')
    d22.text(c, 36, d22.H - 98, 'Event: ______________________________   Date: ______________   Guests: ________', 10)
    parts = [('8 or more weeks before', ['Agree the purpose, budget and guest number', 'Book the venue and get written confirmation', 'Ask two or three caterers for quotes', 'Check permits and insurance']),
             ('4 to 7 weeks before', ['Send invitations with a reply-by date', 'Confirm caterer, music or speaker', 'List equipment to rent or borrow', 'Pay deposits and save the receipts']),
             ('1 to 3 weeks before', ['Count replies and tell the caterer the final number', 'Write a timetable for the day', 'Give every job one named person', 'Collect signs and printed items']),
             ('The day before and the day', ['Call each supplier to confirm arrival time', 'Pack chargers, tape, scissors and a first aid kit', 'Set up, then test sound and screens', 'Keep a contact list on paper']),
             ('After the event', ['Clean up and return rented items', 'Pay final bills and compare with the budget', 'Send thank-you messages', 'Write down what to change next time'])]
    y = d22.H - 128
    for g, items in parts:
        d22.text(c, 36, y, g, 12, 'NXSerif', d22.TEAL); y -= 21
        for t in items: d22.checkbox(c, 40, y - 1, 10); d22.text(c, 58, y, t, 10); y -= 20
        y -= 14
    d22.foot(c); c.showPage(); c.save()


# ---------- Word ----------

def shade(tc, color):
    e = OxmlElement('w:shd'); e.set(qn('w:val'), 'clear'); e.set(qn('w:color'), 'auto'); e.set(qn('w:fill'), color); tc._tc.get_or_add_tcPr().append(e)


def doc(name, title, intro, parts, wide=False):
    """parts: list of (heading, note, columns, blank rows, example rows, widths in inches)."""
    w = Document(); s = w.sections[0]
    s.page_width, s.page_height = Inches(8.5), Inches(11)
    if wide: s.orientation = WD_ORIENT.LANDSCAPE; s.page_width, s.page_height = s.page_height, s.page_width
    s.left_margin = s.right_margin = Inches(.75); s.top_margin = s.bottom_margin = Inches(.7)
    st = w.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(11)
    for n in ('Title', 'Heading 1', 'Heading 2'): w.styles[n].font.color.rgb = RGBColor(0x19, 0x3D, 0x48); w.styles[n].font.name = 'Calibri'
    w.core_properties.title = title; w.core_properties.author = 'NexalyPlanner'
    for ex in (False, True):
        top = w.add_heading(title + (' (fictional example)' if ex else ''), 1 if ex else 0); top.paragraph_format.page_break_before = ex; w.add_paragraph(intro)
        for h, note, cols, blank, rows, widths in parts:
            if h: w.add_heading(h, 2)
            if note and not ex: w.add_paragraph(note)
            data = rows if ex else blank; t = w.add_table(rows=1, cols=len(cols)); t.style = 'Table Grid'; t.autofit = False
            for i, k in enumerate(cols):
                x = t.rows[0].cells[i]; x.text = ''; r = x.paragraphs[0].add_run(k); r.bold = True; shade(x, 'E6F0ED')
            for row in data:
                cs = t.add_row(); cs.height = Inches(.28 if ex else .37)
                for i, k in enumerate(row):
                    cs.cells[i].text = ''; r = cs.cells[i].paragraphs[0].add_run(k); r.bold = i == 0 and not str(k).startswith(('1.', '2.')) and len(cols) > 1
            for i, k in enumerate(widths):
                t.columns[i].width = Inches(k)
                for row in t.rows: row.cells[i].width = Inches(k)
        f = s.footer.paragraphs[0]; f.text = 'Free template from nexalyplanner.com'
    w.save(OUT / f'{name}.docx')
    if not shutil.which('soffice'): raise SystemExit('LibreOffice (soffice) is needed for the PDF copies')
    subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', str(OUT), str(OUT / f'{name}.docx')], check=True, capture_output=True)


def charter():
    ex = {x[0]: x for x in example('batch-3/project-charter-template')}
    info = ['Project name', 'Sponsor (approves the project)', 'Project lead', 'Start and target finish date']
    sec = ['Purpose', 'In scope', 'Out of scope', 'Acceptance: how we know it is done', 'Budget and limits', 'Main risks', 'Decision rights: who approves changes']
    val = lambda k: ex[k][1]
    doc('project-charter-template', 'Project Charter', 'Fill this in before work starts. Keep it to one or two pages, and get it approved.', [
        ('Project details', '', ['Item', 'Details'], [(i, '') for i in info], list(zip(info, ['Online booking form', 'Business owner', 'Project lead', 'December 7 to December 14, 2026'])), (2.6, 4.4)),
        ('What we agree', '', ['Section', 'Agreed detail'], [(i, '') for i in sec], list(zip(sec, [val('Purpose'), val('In scope'), val('Out of scope'), val('Acceptance'), 'Existing website and staff time only', 'Form text arrives late; test emails land in spam', val('Decision rights')])), (2.6, 4.4)),
        ('Milestones', '', ['Milestone', 'Date', 'Owner'], [('', '', '')] * 3, [('Scope approved', 'December 8, 2026', 'Sponsor'), ('Draft layout ready', 'December 11, 2026', 'Designer'), ('Draft reviewed', 'December 14, 2026', 'Project lead')], (3.4, 1.8, 1.8)),
        ('Approval', '', ['Name and role', 'Decision', 'Date'], [('', '', '')] * 2, [('Business owner, sponsor', 'Approved', 'December 7, 2026')], (3.4, 1.8, 1.8))])


def idp():
    ex = example('batch-2/individual-development-plan-template')
    info = ['Name and role', 'Manager or reviewer', 'Skill I want to build', 'Where I am now', 'Where I want to be in 90 days', 'Support I need']
    doc('individual-development-plan-template', 'Individual Development Plan', 'Choose one or two skills. Agree the proof with your manager before you start.', [
        ('My goal', '', ['Question', 'Answer'], [(i, '') for i in info], list(zip(info, ['Project team member', 'Team lead', 'Planning and reporting project work', 'I do the work well, but updates are irregular', 'I can estimate, report and run a status review alone', 'Thirty minutes with the team lead every two weeks'])), (2.6, 4.4)),
        ('30-60-90 day plan', '', ['Checkpoint', 'Skill', 'Practice', 'Proof', 'Reviewer'], [(f'Day {d}', '', '', '', '') for d in (30, 60, 90)], ex, (1.0, 1.4, 1.7, 1.8, 1.1)),
        ('Review notes', '', ['Checkpoint', 'What went well', 'What to change', 'Date'], [(f'Day {d}', '', '', '') for d in (30, 60, 90)], [('Day 30', 'Four updates sent on time', 'Add blockers earlier in the week', 'January 6, 2027')], (1.0, 2.4, 2.4, 1.2))])


def values():
    ex = example('batch-3/personal-values-worksheet')
    words = 'Honesty · Reliability · Kindness · Family · Friendship · Health · Learning · Creativity · Independence · Security · Fairness · Courage · Faith · Patience · Growth · Simplicity · Generosity · Adventure · Respect · Responsibility · Humor · Community · Achievement · Peace'
    doc('personal-values-worksheet', 'Personal Values Worksheet', 'Choose what matters most to you, then turn it into something you can do this week.', [
        ('Step 1: Circle up to ten words, then cut to three', words, ['My top three values'], [('1.',), ('2.',), ('3.',)], [('1. Reliability',), ('2. Learning',), ('3. Time with family',)], (7.0,)),
        ('Step 2: Turn each value into an action', '', ['Value', 'When did I live it recently?', 'One action this week', 'What I will give up for it'], [('', '', '', '')] * 3, [x[:4] for x in ex], (1.4, 1.9, 1.9, 1.8)),
        ('Step 3: When two values conflict', '', ['The choice I face', 'Values on each side', 'What I will do first'], [('', '', '')] * 2, [('Friday hour: finish the report or practice editing', 'Reliability and learning', 'Send the short progress note, then practice on Saturday')], (2.5, 2.1, 2.4)),
        ('Step 4: Review', '', ['Question', 'My answer'], [('Did my actions match my values?', ''), ('What will I change next week?', '')], [('Did my actions match my values?', 'Two of three. I skipped the practice.'), ('What will I change next week?', 'Move practice to Saturday morning.')], (2.8, 4.2))])


if __name__ == '__main__':
    for f in (timeline, roadmap, sales, growth, model, event, todo, wheel_xlsx, todo_pdf, wheel_pdf, event_pdf, charter, idp, values): f(); print('built', f.__name__)
