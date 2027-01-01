"""Day 2 of the 30-day plan (1 Jan 2027). Builds:
- assets/downloads/cleaning-schedule-template.pdf  : weekly schedule, daily/weekly/monthly/seasonal checklist, room by room, family chart
- downloads/cleaning-schedule-template.xlsx        : task list with frequency, day, person and 4-week done tracker
- assets/downloads/timesheet-template.pdf           : weekly, biweekly and monthly timesheets + filled weekly example
- downloads/timesheet-template.xlsx                 : weekly / biweekly / monthly sheets with hour, overtime and pay formulas
Usage: python3 scripts/build-jan01-day2.py   (needs LibreOffice for Excel values)
"""
import importlib.util
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation
from reportlab.lib.colors import white
from reportlab.lib.pagesizes import landscape, letter

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('p22', ROOT / 'scripts/build-dec22-printables.py')
p22 = importlib.util.module_from_spec(spec); spec.loader.exec_module(p22)
new, foot, header, text, ctext, wrap, checkbox, table, save_calculated = p22.new, p22.foot, p22.header, p22.text, p22.ctext, p22.wrap, p22.checkbox, p22.table, p22.save_calculated
NAVY, TEAL, LINE, MUTED, SOFT = p22.NAVY, p22.TEAL, p22.LINE, p22.MUTED, p22.SOFT
OUT, XL = p22.OUT, p22.XL
DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

DAILY = ['Make beds', 'Wash dishes / run dishwasher', 'Wipe kitchen counters and stove', 'Quick tidy of living areas (10 min)', 'Sort mail and papers', 'Check and empty full trash']
WEEKLY = [('Monday', 'Kitchen: wipe appliances, clean sink, mop floor'), ('Tuesday', 'Bathrooms: toilet, sink, shower or tub, mirror, floor'),
          ('Wednesday', 'Dust surfaces and vacuum living room'), ('Thursday', 'Bedrooms: dust, vacuum, change sheets'),
          ('Friday', 'Laundry: wash, dry, fold, put away; take out recycling'), ('Saturday', 'Floors in the rest of the house; entry and stairs'),
          ('Sunday', 'Rest day: plan meals, shop, reset for the week')]
MONTHLY = ['Clean inside microwave and oven', 'Wipe cabinet fronts and handles', 'Vacuum sofa and under cushions', 'Clean baseboards and door frames',
           'Wash trash cans', 'Dust ceiling fans and light fixtures', 'Clean windows and mirrors', 'Clean out the fridge', 'Descale kettle / coffee maker']
SEASONAL = ['Wash curtains and pillows', 'Flip or rotate mattress', 'Clean behind appliances', 'Wash walls and switches', 'Clear gutters and clean outdoor areas',
            'Replace HVAC filter (check the label, often 1-3 months)', 'Test smoke and CO alarms', 'Declutter closets and donate']
ROOMS = {'Kitchen': ['Counters and backsplash', 'Sink and faucet', 'Stove top', 'Microwave', 'Fridge handles', 'Floor'],
         'Bathroom': ['Toilet', 'Sink and faucet', 'Shower / tub', 'Mirror', 'Towels', 'Floor'],
         'Living room': ['Dust surfaces', 'Tidy cushions and throws', 'Vacuum or mop', 'Empty trash', 'Wipe remotes and switches'],
         'Bedroom': ['Make bed / change sheets', 'Dust', 'Put clothes away', 'Vacuum', 'Nightstands'],
         'Laundry / entry': ['Wash and fold', 'Shoes and coats away', 'Wipe door handles', 'Sweep entry']}


def cleaning_pdf():
    W, H = landscape(letter)
    c = new(OUT / 'cleaning-schedule-template.pdf', 'Weekly Cleaning Schedule Printable | NexalyPlanner', size=(W, H))
    # p1 weekly grid blank
    header(c, 'Weekly cleaning schedule', 'Week of: __________   Household: __________', w=W, h=H)
    cw = (W - 60) / 7; top = H - 90
    for i, d in enumerate(DAYS):
        x = 30 + i * cw
        c.setFillColor(NAVY); c.rect(x, top - 20, cw - 4, 20, fill=1, stroke=0); ctext(c, x + cw / 2 - 2, top - 14, d, 9, 'NXBold', white)
        y = top - 38
        for k in range(14):
            checkbox(c, x + 4, y - 1, 7); c.setStrokeColor(LINE); c.line(x + 15, y - 1, x + cw - 8, y - 1); y -= 22
    c.setStrokeColor(LINE); c.roundRect(30, 30, W - 60, 40, 5, fill=0, stroke=1); text(c, 40, 58, 'THIS WEEK ALSO (monthly / seasonal job):', 7.5, 'NXBold', TEAL)
    foot(c, w=W); c.showPage()
    # p2 filled weekly example
    header(c, 'Weekly cleaning schedule: filled example', 'One focus area per day plus the same 6 daily tasks, about 20-30 minutes a day', w=W, h=H)
    for i, (d, task) in enumerate(WEEKLY):
        x = 30 + i * cw
        c.setFillColor(NAVY); c.rect(x, top - 20, cw - 4, 20, fill=1, stroke=0); ctext(c, x + cw / 2 - 2, top - 14, d, 9, 'NXBold', white)
        c.setFillColor(SOFT); c.rect(x, top - 100, cw - 4, 78, fill=1, stroke=0)
        text(c, x + 6, top - 34, 'FOCUS', 6.5, 'NXBold', TEAL); wrap(c, x + 6, top - 46, task, cw - 16, 8)
        y = top - 116; text(c, x + 6, y, 'DAILY', 6.5, 'NXBold', TEAL); y -= 14
        for t in DAILY:
            checkbox(c, x + 6, y - 1, 7); y = wrap(c, x + 17, y, t, cw - 26, 7.2) - 6
    foot(c, w=W); c.showPage()
    # p3 checklist by frequency
    header(c, 'Housework checklist: daily, weekly, monthly, seasonal', 'Tick each job when done. Copy what matters to your household into the weekly schedule', w=W, h=H)
    cols = [('DAILY', DAILY), ('WEEKLY', [t for _, t in WEEKLY[:6]]), ('MONTHLY', MONTHLY), ('SEASONAL (every 3-6 months)', SEASONAL)]
    colw = (W - 60) / 4
    for i, (h, items) in enumerate(cols):
        x = 30 + i * colw; y = H - 96
        text(c, x, y, h, 8.5, 'NXBold', TEAL); y -= 18
        for it in items:
            checkbox(c, x, y - 1, 8); y = wrap(c, x + 13, y, it, colw - 24, 8.5) - 9
    foot(c, w=W); c.showPage()
    # p4 room by room
    header(c, 'Room-by-room cleaning checklist', 'Use it for a deep clean or to hand one room to one person', w=W, h=H)
    colw = (W - 60) / 5
    for i, (room, items) in enumerate(ROOMS.items()):
        x = 30 + i * colw; y = H - 96
        c.setFillColor(SOFT); c.roundRect(x, y - 8, colw - 8, 20, 4, fill=1, stroke=0); text(c, x + 6, y - 1, room.upper(), 8, 'NXBold', TEAL); y -= 28
        for it in items + ['', '', '']:
            checkbox(c, x + 4, y - 1, 8)
            if it:
                text(c, x + 17, y, it, 8.5)
            else:
                c.setStrokeColor(LINE); c.line(x + 17, y - 1, x + colw - 14, y - 1)
            y -= 20
    foot(c, w=W); c.showPage()
    # p5 family chart
    header(c, 'Family cleaning chart', 'Write each person across the top and a job in each row. Tick or add a sticker when it is done', w=W, h=H)
    table(c, 30, H - 92, [('Job', 160)] + [(d[:3], 76) for d in DAYS], 16, row_h=26, data=[[''] * 8 for _ in range(16)])
    foot(c, w=W); c.showPage(); c.save()


def cleaning_xlsx():
    wb = Workbook(); ws = wb.active; ws.title = 'Cleaning schedule'
    thin = Side(style='thin', color='C3D4CE'); bd = Border(left=thin, right=thin, top=thin, bottom=thin)
    ws['A1'] = 'Cleaning schedule'; ws['A1'].font = Font(bold=True, size=18, color='193D48')
    ws['A2'] = 'Pick how often and which day. Type x under a week when done. The Done % column fills in by itself.'; ws['A2'].font = Font(italic=True, size=9, color='4C6068')
    hd = ['Task', 'Room', 'How often', 'Day', 'Who', 'Week 1', 'Week 2', 'Week 3', 'Week 4', 'Done %']
    for i, h in enumerate(hd, 1):
        cl = ws.cell(row=4, column=i, value=h); cl.font = Font(bold=True, color='FFFFFF'); cl.fill = PatternFill('solid', fgColor='193D48')
    freq = DataValidation(type='list', formula1='"Daily,Weekly,Every 2 weeks,Monthly,Seasonal"', allow_blank=True)
    day = DataValidation(type='list', formula1='"Monday,Tuesday,Wednesday,Thursday,Friday,Saturday,Sunday,Any day"', allow_blank=True)
    ws.add_data_validation(freq); ws.add_data_validation(day)
    rows = [(t, 'Whole home', 'Daily', 'Any day', '') for t in DAILY] + [(t.split(': ', 1)[-1], t.split(':')[0] if ':' in t else 'Whole home', 'Weekly', d, '') for d, t in WEEKLY[:6]] + \
           [(t, 'Whole home', 'Monthly', 'Saturday', '') for t in MONTHLY] + [(t, 'Whole home', 'Seasonal', 'Saturday', '') for t in SEASONAL]
    for r, row in enumerate(rows, 5):
        for j, v in enumerate(row, 1):
            ws.cell(row=r, column=j, value=v)
    last = 4 + len(rows) + 15
    for r in range(5, last + 1):
        freq.add(f'C{r}'); day.add(f'D{r}')
        ws[f'J{r}'] = f'=IF(A{r}="","",COUNTIF(F{r}:I{r},"x")/4)'; ws[f'J{r}'].number_format = '0%'
        for col in 'ABCDEFGHIJ':
            ws[f'{col}{r}'].border = bd
    for col, w in zip('ABCDEFGHIJ', [44, 16, 14, 12, 12, 9, 9, 9, 9, 9]):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = 'A5'
    wk = wb.create_sheet('Weekly plan')
    wk['A1'] = 'Weekly plan'; wk['A1'].font = Font(bold=True, size=14, color='193D48')
    for i, d in enumerate(DAYS, 1):
        cl = wk.cell(row=3, column=i, value=d); cl.font = Font(bold=True, color='FFFFFF'); cl.fill = PatternFill('solid', fgColor='193D48'); wk.column_dimensions[cl.column_letter].width = 24
    for i, (d, t) in enumerate(WEEKLY, 1):
        cl = wk.cell(row=4, column=i, value=t); cl.alignment = Alignment(wrap_text=True, vertical='top')
    wk.row_dimensions[4].height = 60
    save_calculated(wb, XL / 'cleaning-schedule-template.xlsx')


def timesheet_pdf():
    W, H = letter
    c = new(OUT / 'timesheet-template.pdf', 'Timesheet Template: Weekly, Biweekly, Monthly | NexalyPlanner')
    info = 'Employee: ____________  ID: ______  Department: ____________  Manager: ____________'
    cols = [('Date', 64), ('Day', 46), ('Time in', 62), ('Lunch out', 62), ('Lunch in', 62), ('Time out', 62), ('Regular hrs', 64), ('Overtime hrs', 64), ('Notes', 54)]
    # weekly
    header(c, 'Weekly timesheet', 'Week starting: __________   Pay rate: $______ /hr')
    text(c, 36, H - 92, info, 8.5)
    table(c, 36, H - 104, cols, 8, row_h=28, data=[['', d[:3], '', '', '', '', '', '', ''] for d in DAYS] + [['Total', '', '', '', '', '', '', '', '']])
    y = H - 104 - 28 * 9 - 30
    wrap(c, 36, y, 'US federal rule (FLSA): non-exempt employees earn at least 1.5 times their regular rate for hours over 40 in a workweek. Some states, such as California, also count daily overtime. Check your state rules.', W - 72, 8.5, color=MUTED)
    y -= 60
    for lab in ['Employee signature: ______________________  Date: ________', 'Manager approval: ______________________  Date: ________']:
        text(c, 36, y, lab, 9); y -= 26
    foot(c); c.showPage()
    # biweekly
    header(c, 'Biweekly timesheet (2 weeks)', 'Pay period: __________ to __________   Pay rate: $______ /hr')
    text(c, 36, H - 92, info, 8.5)
    data = []
    for w in (1, 2):
        data += [['', d[:3], '', '', '', '', '', '', ''] for d in DAYS] + [[f'Week {w} total', '', '', '', '', '', '', '', '']]
    table(c, 36, H - 104, cols, 16, row_h=22, data=data, body_size=7.5)
    y = H - 104 - 22 * 17 - 24
    text(c, 36, y, 'Pay period total: Regular ______ hrs   Overtime ______ hrs   Gross pay $________', 9, 'NXBold'); y -= 30
    wrap(c, 36, y, 'Overtime is counted per workweek, not per pay period: add up each week on its own before you pay overtime.', W - 72, 8.5, color=MUTED)
    foot(c); c.showPage()
    # monthly
    header(c, 'Monthly timesheet', 'Month: __________   Employee: ____________   Pay rate: $______ /hr')
    mcols = [('Date', 46), ('Day', 40), ('Start', 56), ('End', 56), ('Break (min)', 62), ('Hours', 52), ('Project / task', 168)]
    table(c, 36, H - 92, mcols, 31, row_h=19.5, data=[[str(d), '', '', '', '', '', ''] for d in range(1, 32)], body_size=7.5)
    text(c, 36, 60, 'Month total: ______ hrs      Signature: ____________________', 9, 'NXBold')
    foot(c); c.showPage()
    # example
    header(c, 'Filled example: weekly timesheet', 'Fictional employee, $18.00 an hour, 30-minute unpaid lunch')
    ex = [('Jan 4', 'Mon', '8:00', '12:00', '12:30', '4:30', '8.0', '0', ''), ('Jan 5', 'Tue', '8:00', '12:00', '12:30', '4:30', '8.0', '0', ''),
          ('Jan 6', 'Wed', '8:00', '12:00', '12:30', '6:00', '9.5', '0', 'Inventory'), ('Jan 7', 'Thu', '8:00', '12:00', '12:30', '4:30', '8.0', '0', ''),
          ('Jan 8', 'Fri', '8:00', '12:00', '12:30', '4:30', '6.5', '1.5', 'Over 40'), ('Jan 9', 'Sat', '9:00', '', '', '1:00', '0', '4.0', 'Over 40'),
          ('Jan 10', 'Sun', '', '', '', '', '0', '0', ''), ('Total', '', '', '', '', '', '40.0', '5.5', '')]
    table(c, 36, H - 96, cols, len(ex), row_h=24, data=[list(r) for r in ex])
    y = H - 96 - 24 * 9 - 26
    for line in ['Hours worked: 8 + 8 + 9.5 + 8 + 8 + 4 = 45.5 hours. The first 40 are regular, the other 5.5 are overtime.',
                 'Regular pay: 40 x $18.00 = $720.00.  Overtime pay: 5.5 x $27.00 (1.5 x $18) = $148.50.  Gross pay: $868.50.',
                 'Lunch breaks of 30 minutes or more are usually unpaid; short breaks (5-20 minutes) are paid work time under federal rules.']:
        y = wrap(c, 36, y, line, W - 72, 9) - 8
    foot(c); c.showPage(); c.save()


def ts_sheet(wb, title, ndays, start_row=7):
    ws = wb.create_sheet(title)
    thin = Side(style='thin', color='C3D4CE'); bd = Border(left=thin, right=thin, top=thin, bottom=thin)
    ws['A1'] = f'{title} timesheet'; ws['A1'].font = Font(bold=True, size=16, color='193D48')
    for r, (k, v) in enumerate([('Employee', 'Jordan Lee (example)'), ('Start date', None), ('Pay rate ($/hr)', 18), ('Overtime multiplier', 1.5)], 2):
        ws[f'A{r}'] = k; ws[f'A{r}'].font = Font(bold=True)
        if v is not None:
            ws[f'B{r}'] = v
    ws['B3'] = '=DATE(2027,1,4)'; ws['B3'].number_format = 'mmm d, yyyy'
    hd = ['Date', 'Day', 'Time in', 'Lunch out', 'Lunch in', 'Time out', 'Hours worked', 'Week #', 'Notes']
    for i, h in enumerate(hd, 1):
        cl = ws.cell(row=start_row - 1, column=i, value=h); cl.font = Font(bold=True, color='FFFFFF'); cl.fill = PatternFill('solid', fgColor='193D48')
    end = start_row + ndays - 1
    sample = [('8:00', '12:00', '12:30', '16:30'), ('8:00', '12:00', '12:30', '16:30'), ('8:00', '12:00', '12:30', '18:00'), ('8:00', '12:00', '12:30', '16:30'),
              ('8:00', '12:00', '12:30', '16:30'), ('9:00', '', '', '13:00'), ('', '', '', '')]
    for k in range(ndays):
        r = start_row + k
        ws[f'A{r}'] = f'=$B$3+{k}'; ws[f'A{r}'].number_format = 'mmm d'
        ws[f'B{r}'] = f'=TEXT(A{r},"ddd")'
        if title == 'Weekly':
            for col, v in zip('CDEF', sample[k % 7]):
                if v:
                    h, m = map(int, v.split(':')); ws[f'{col}{r}'] = __import__('datetime').time(h, m)
        for col in 'CDEF':
            ws[f'{col}{r}'].number_format = 'h:mm AM/PM'
        ws[f'G{r}'] = f'=IF(OR(C{r}="",F{r}=""),0,ROUND(((F{r}-C{r})-IF(OR(D{r}="",E{r}=""),0,E{r}-D{r}))*24,2))'
        ws[f'G{r}'].number_format = '0.00'
        ws[f'H{r}'] = f'=INT((A{r}-$B$3)/7)+1'
        for col in 'ABCDEFGHI':
            ws[f'{col}{r}'].border = bd
    r = end + 2
    nweeks = (ndays + 6) // 7
    ws[f'A{r}'] = 'Week'; ws[f'B{r}'] = 'Total hours'; ws[f'C{r}'] = 'Regular'; ws[f'D{r}'] = 'Overtime'; ws[f'E{r}'] = 'Pay ($)'
    for col in 'ABCDE':
        ws[f'{col}{r}'].font = Font(bold=True, color='FFFFFF'); ws[f'{col}{r}'].fill = PatternFill('solid', fgColor='1F6F63')
    for w in range(1, nweeks + 1):
        rr = r + w
        ws[f'A{rr}'] = w; ws[f'B{rr}'] = f'=SUMIF($H${start_row}:$H${end},A{rr},$G${start_row}:$G${end})'
        ws[f'C{rr}'] = f'=MIN(40,B{rr})'; ws[f'D{rr}'] = f'=MAX(0,B{rr}-40)'
        ws[f'E{rr}'] = f'=C{rr}*$B$4+D{rr}*$B$4*$B$5'; ws[f'E{rr}'].number_format = '$#,##0.00'
    tr = r + nweeks + 1
    ws[f'A{tr}'] = 'Total'; ws[f'A{tr}'].font = Font(bold=True)
    for col in 'BCDE':
        ws[f'{col}{tr}'] = f'=SUM({col}{r + 1}:{col}{r + nweeks})'; ws[f'{col}{tr}'].font = Font(bold=True)
    ws[f'E{tr}'].number_format = '$#,##0.00'
    ws[f'A{tr + 2}'] = 'Overtime = hours over 40 in each week (US federal FLSA rule). Check your state for daily overtime rules.'
    ws[f'A{tr + 2}'].font = Font(italic=True, size=9, color='4C6068')
    for col, wdt in zip('ABCDEFGHI', [14, 10, 12, 12, 12, 12, 14, 9, 28]):
        ws.column_dimensions[col].width = wdt
    ws.freeze_panes = f'A{start_row}'


def timesheet_xlsx():
    wb = Workbook(); wb.remove(wb.active)
    ts_sheet(wb, 'Weekly', 7); ts_sheet(wb, 'Biweekly', 14); ts_sheet(wb, 'Monthly', 31)
    save_calculated(wb, XL / 'timesheet-template.xlsx')


if __name__ == '__main__':
    cleaning_pdf(); cleaning_xlsx(); timesheet_pdf(); timesheet_xlsx()
