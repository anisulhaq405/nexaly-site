"""Build the files for the 4 new pages of 27 Dec 2026 (approved by the user):
- assets/downloads/adhd-visual-calendar-printable.pdf  (undated weekly, daily and monthly visual calendar + filled week)
- downloads/accounts-payable-aging-template.xlsx       (bills, days past due, buckets, by-vendor summary, fictional example)
- assets/downloads/event-logistics-checklist.pdf       (timeline, venue, vendors and deliveries, transport, AV, run of show, load-out)
- downloads/event-logistics-checklist.xlsx             (task list with owner, due date and status + delivery schedule)
Reuses the helpers and save_calculated() from build-dec22-printables.py (needs LibreOffice for the Excel values).
Usage: python3 scripts/build-dec27-new-pages.py
"""
import datetime as dt
import importlib.util
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import landscape, letter

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('p22', ROOT / 'scripts/build-dec22-printables.py')
p22 = importlib.util.module_from_spec(spec); spec.loader.exec_module(p22)
new, foot, header, text, ctext, wrap, save_calculated = p22.new, p22.foot, p22.header, p22.text, p22.ctext, p22.wrap, p22.save_calculated
NAVY, TEAL, LINE, MUTED, SOFT, TERRA = p22.NAVY, p22.TEAL, p22.LINE, p22.MUTED, p22.SOFT, p22.TERRA
OUT, XL = p22.OUT, p22.XL

# ADHD colour key: soft colours that still print in greyscale as different shades
KEY = [('Must do', '#e8907a'), ('Appointment', '#7fb3d5'), ('Routine', '#9bcf9b'), ('Break / fun', '#f2cf73'), ('Travel / buffer', '#c9b3e0')]
DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']


def legend(c, x, y, size=8):
    for name, col in KEY:
        c.setFillColor(HexColor(col)); c.roundRect(x, y - 2, 14, 10, 2, fill=1, stroke=0)
        text(c, x + 18, y, name, size, color=NAVY); x += 18 + len(name) * size * 0.55 + 16


def adhd_pdf():
    W, H = landscape(letter)
    c = new(OUT / 'adhd-visual-calendar-printable.pdf', 'ADHD Visual Calendar Printable | NexalyPlanner', size=(W, H))
    # page 1: how to use
    header(c, 'ADHD visual calendar', 'Undated printable · weekly, daily and monthly pages · colour key', w=W, h=H)
    y = H - 110
    tips = ['Pick one colour for each kind of time and use the same colours on every page. Colour pencils or highlighters work.',
            'Block appointments and fixed times first, then add travel or buffer time before and after each one.',
            'Draw tasks as boxes sized to how long they take. Seeing a 2-hour task as a big box helps with time blindness.',
            'Keep the weekly page where you will see it: on the fridge, next to the door or by your desk.',
            'Each evening, look at tomorrow on the daily page and circle the one thing that must happen.',
            'Missed a day? Do not rewrite the week. Cross out what passed and start from now.']
    text(c, 40, y, 'How to use it', 14, 'NXBold'); y -= 24
    for i, t in enumerate(tips, 1):
        c.setFillColor(TEAL); c.circle(48, y + 3, 8, fill=1, stroke=0); ctext(c, 48, y, str(i), 8, 'NXBold', white)
        wrap(c, 64, y, t, W - 110, 10); y -= 30
    y -= 6; text(c, 40, y, 'Colour key', 14, 'NXBold'); y -= 22; legend(c, 40, y, 10)
    y -= 34; text(c, 40, y, 'Pages', 14, 'NXBold'); y -= 20
    for t in ['2. Weekly visual planner (Monday to Sunday, 7 am to 9 pm)', '3. Daily visual timeline with Now / Next / Later',
              '4. Monthly visual calendar (write in the month and dates)', '5. Filled example week']:
        text(c, 48, y, t, 10, color=MUTED); y -= 16
    foot(c, W); c.showPage()

    def week(example=False):
        header(c, 'Weekly visual planner' + (' · example' if example else ''), 'Week of: ______________   Colour the blocks using the key', w=W, h=H)
        legend(c, 40, H - 92, 8)
        left, top, bottom = 70, H - 108, 40
        cw = (W - left - 30) / 7; hours = list(range(7, 22)); rh = (top - bottom - 22) / len(hours)
        for i, d in enumerate(DAYS):
            x = left + i * cw
            c.setFillColor(SOFT); c.rect(x, top - 22, cw, 22, fill=1, stroke=0); ctext(c, x + cw / 2, top - 15, d, 9, 'NXBold')
        for k, hr in enumerate(hours):
            y = top - 22 - (k + 1) * rh
            lab = f'{(hr - 1) % 12 + 1} {"am" if hr < 12 else "pm"}'
            text(c, 30, y + rh - 10, lab, 7.5, color=MUTED)
            c.setStrokeColor(LINE); c.setLineWidth(0.5); c.line(left, y, W - 30, y)
        for i in range(8):
            c.line(left + i * cw, top, left + i * cw, bottom)
        c.rect(left, bottom, W - left - 30, top - bottom, fill=0, stroke=1)
        if example:
            col = dict(KEY)
            blocks = [(0, 7, 1, 'Routine', 'Morning routine'), (0, 9, 3, 'Must do', 'Report draft'), (0, 12, 1, 'Break / fun', 'Lunch + walk'),
                      (1, 8.5, 0.5, 'Travel / buffer', 'Leave 8:30'), (1, 9, 1, 'Appointment', 'Dentist 9:00'), (1, 14, 2, 'Must do', 'Pay bills'),
                      (2, 7, 1, 'Routine', 'Morning routine'), (2, 18, 1, 'Routine', 'Laundry'), (3, 10, 2, 'Must do', 'Client call prep'),
                      (3, 12, 1, 'Appointment', 'Call 12:00'), (4, 16, 1, 'Must do', 'Weekly reset'), (5, 10, 3, 'Break / fun', 'Park + friends'),
                      (6, 17, 1, 'Routine', 'Plan next week')]
            for d, start, length, kind, label in blocks:
                x = left + d * cw + 3; y = top - 22 - (start - 7 + length) * rh + 2
                c.setFillColor(HexColor(col[kind])); c.roundRect(x, y, cw - 6, length * rh - 4, 4, fill=1, stroke=0)
                text(c, x + 4, y + length * rh - 14, label, 7.5, 'NXBold')
        foot(c, W); c.showPage()

    week()
    # daily
    header(c, 'Daily visual timeline', 'Date: ______________   Today\'s one must-do: ________________________________', w=W, h=H)
    legend(c, 40, H - 92, 8)
    left, top, bottom = 80, H - 112, 40
    hours = list(range(7, 22)); rh = (top - bottom) / len(hours); tw = 330
    for k, hr in enumerate(hours):
        y = top - (k + 1) * rh
        text(c, 40, y + rh - 11, f'{(hr - 1) % 12 + 1} {"am" if hr < 12 else "pm"}', 8, color=MUTED)
        c.setStrokeColor(LINE); c.rect(left, y, tw, rh, fill=0, stroke=1)
        c.setDash(2, 2); c.line(left, y + rh / 2, left + tw, y + rh / 2); c.setDash()
    x2 = left + tw + 30; bw = W - x2 - 30
    for i, (t, sub) in enumerate([('NOW', 'The one thing I am doing'), ('NEXT', 'What comes after'), ('LATER', 'Not today: park it here')]):
        y = top - (i + 1) * 120 + 10
        c.setFillColor(HexColor(['#e8907a', '#7fb3d5', '#c9b3e0'][i])); c.roundRect(x2, y, bw, 104, 8, fill=1, stroke=0)
        text(c, x2 + 12, y + 84, t, 14, 'NXBold'); text(c, x2 + 12, y + 70, sub, 8, color=NAVY)
        c.setFillColor(white); c.roundRect(x2 + 10, y + 8, bw - 20, 56, 4, fill=1, stroke=0)
    y = top - 380
    text(c, x2, y, 'Done today (tick as you go)', 10, 'NXBold')
    for k in range(5):
        c.setStrokeColor(NAVY); c.rect(x2, y - 22 - k * 20, 11, 11, fill=0, stroke=1); c.setStrokeColor(LINE); c.line(x2 + 18, y - 22 - k * 20, x2 + bw, y - 22 - k * 20)
    foot(c, W); c.showPage()
    # monthly
    header(c, 'Monthly visual calendar', 'Month: ______________   Write the dates in the small boxes', w=W, h=H)
    legend(c, 40, H - 92, 8)
    left, top, bottom = 30, H - 108, 40
    cw = (W - 60) / 7; rows = 6; rh = (top - 22 - bottom) / rows
    for i, d in enumerate(['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']):
        x = left + i * cw; c.setFillColor(SOFT); c.rect(x, top - 22, cw, 22, fill=1, stroke=0); ctext(c, x + cw / 2, top - 15, d, 9, 'NXBold')
    c.setStrokeColor(LINE)
    for r in range(rows):
        for i in range(7):
            x = left + i * cw; y = top - 22 - (r + 1) * rh
            c.rect(x, y, cw, rh, fill=0, stroke=1); c.rect(x + 4, y + rh - 18, 16, 14, fill=0, stroke=1)
    foot(c, W); c.showPage()
    week(example=True)
    c.save()


# ---------- Excel helpers ----------
HEAD = PatternFill('solid', fgColor='E6F0ED'); IN = PatternFill('solid', fgColor='FFF7E6')
B = Font(bold=True, color='193D48'); TH = Side(style='thin', color='C3D4CE'); BOX = Border(left=TH, right=TH, top=TH, bottom=TH)
USD = '"$"#,##0.00'


def head_row(ws, row, heads):
    for i, h in enumerate(heads, 1):
        c = ws.cell(row=row, column=i, value=h); c.font = B; c.fill = HEAD; c.border = BOX; c.alignment = Alignment(wrap_text=True, vertical='top')


def ap_xlsx():
    wb = Workbook(); ws = wb.active; ws.title = 'AP aging'
    ws['A1'] = 'Accounts payable aging report (fictional example: replace with your bills)'; ws['A1'].font = Font(bold=True, size=13, color='193D48')
    ws['A2'] = 'Report date'; ws['B2'] = dt.date(2027, 1, 31); ws['B2'].fill = IN; ws['B2'].number_format = 'yyyy-mm-dd'
    ws['D2'] = 'Yellow cells are inputs. Change the report date and every bill re-ages.'
    heads = ['Vendor', 'Bill number', 'Bill date', 'Due date', 'Amount due', 'Days past due', 'Current', '1-30', '31-60', '61-90', '90+', 'Status / note']
    head_row(ws, 4, heads)
    bills = [('Harbor Paper Co.', 'HP-2207', dt.date(2027, 1, 10), dt.date(2027, 2, 9), 640.00, 'Scheduled Feb 5'),
             ('Northline Utilities', 'NU-0131', dt.date(2027, 1, 3), dt.date(2027, 1, 23), 312.40, 'Pay this week'),
             ('Greenfield Packaging', 'GF-1180', dt.date(2026, 12, 1), dt.date(2026, 12, 31), 1450.00, 'Partial paid, $1,450 left'),
             ('Metro Courier', 'MC-5521', dt.date(2026, 11, 12), dt.date(2026, 12, 12), 230.00, 'Disputed: missing delivery'),
             ('Sunrise Print Shop', 'SP-0907', dt.date(2026, 10, 1), dt.date(2026, 10, 31), 185.00, 'Call vendor'),
             ('Harbor Paper Co.', 'HP-2190', dt.date(2026, 12, 20), dt.date(2027, 1, 19), 420.00, 'Pay this week')] + [('', '', None, None, None, '')] * 14
    for r, (v, n, bd, due, amt, note) in enumerate(bills, 5):
        for col, val in ((1, v), (2, n), (3, bd), (4, due), (5, amt), (12, note)):
            c = ws.cell(row=r, column=col, value=val); c.fill = IN; c.border = BOX
        ws.cell(row=r, column=3).number_format = 'yyyy-mm-dd'; ws.cell(row=r, column=4).number_format = 'yyyy-mm-dd'; ws.cell(row=r, column=5).number_format = USD
        ws.cell(row=r, column=6, value=f'=IF(D{r}="","",MAX($B$2-D{r},0))').border = BOX
        rules = [f'IF(F{r}=0,E{r},0)', f'IF(AND(F{r}>=1,F{r}<=30),E{r},0)', f'IF(AND(F{r}>=31,F{r}<=60),E{r},0)',
                 f'IF(AND(F{r}>=61,F{r}<=90),E{r},0)', f'IF(F{r}>90,E{r},0)']
        for k, f in enumerate(rules, 7):
            c = ws.cell(row=r, column=k, value=f'=IF(OR(E{r}="",F{r}=""),"",{f})'); c.number_format = USD; c.border = BOX
    ws['A25'] = 'Total'; ws['A25'].font = B
    for col in 'EGHIJK':
        c = ws[f'{col}25']; c.value = f'=SUM({col}5:{col}24)'; c.number_format = USD; c.font = B
    ws['A26'] = '% of total'; ws['A26'].font = B
    for col in 'GHIJK':
        c = ws[f'{col}26']; c.value = f'=IF($E$25=0,"",{col}25/$E$25)'; c.number_format = '0%'
    for col, w in zip('ABCDEFGHIJKL', (22, 11, 11, 11, 12, 10, 11, 11, 11, 11, 11, 26)): ws.column_dimensions[col].width = w
    ws.freeze_panes = 'A5'
    s = wb.create_sheet('By vendor')
    s['A1'] = 'AP aging summary by vendor (sums from the AP aging sheet)'; s['A1'].font = Font(bold=True, size=13, color='193D48')
    head_row(s, 3, ['Vendor', 'Current', '1-30', '31-60', '61-90', '90+', 'Total owed'])
    vendors = ['Harbor Paper Co.', 'Northline Utilities', 'Greenfield Packaging', 'Metro Courier', 'Sunrise Print Shop'] + [''] * 7
    for r, v in enumerate(vendors, 4):
        c = s.cell(row=r, column=1, value=v); c.fill = IN; c.border = BOX
        for k, col in enumerate('GHIJK', 2):
            c = s.cell(row=r, column=k, value=f"=IF($A{r}=\"\",\"\",SUMIF('AP aging'!$A$5:$A$24,$A{r},'AP aging'!{col}$5:{col}$24))"); c.number_format = USD; c.border = BOX
        c = s.cell(row=r, column=7, value=f'=IF($A{r}="","",SUM(B{r}:F{r}))'); c.number_format = USD; c.border = BOX
    for col, w in zip('ABCDEFG', (22, 12, 12, 12, 12, 12, 13)): s.column_dimensions[col].width = w
    save_calculated(wb, XL / 'accounts-payable-aging-template.xlsx')


LOGI = {
    '8+ weeks before': ['Confirm date, guest count range and budget', 'Book venue; get floor plan, capacity and access rules in writing',
                        'Check permits, insurance and venue certificate of insurance requirements', 'Shortlist catering, AV, rentals and transport vendors'],
    '4 to 6 weeks before': ['Sign vendor contracts; note deposit and cancellation dates', 'Draft the run of show (minute by minute)',
                            'Plan accessibility: step-free routes, seating, restrooms, signage', 'Book shuttles or parking; send directions to guests'],
    '1 to 2 weeks before': ['Confirm final guest count with caterer', 'Send delivery and load-in times to every vendor', 'Print signage, badges and seating chart',
                            'Make the event-day contact sheet (name, role, phone)'],
    'Event day': ['Arrive before first delivery; check room setup against the floor plan', 'Test microphones, screens, Wi-Fi and power',
                  'Walk the guest route from parking to seat', 'Keep the run of show and contact sheet on you'],
    'After the event': ['Check rentals out against the delivery list', 'Confirm load-out is complete and the room is handed back', 'Pay final invoices; note issues for next time'],
}
SECTIONS = {
    'Venue and site': ['Floor plan and room capacity', 'Load-in door, lift and loading time', 'Power outlets and Wi-Fi details', 'Restrooms, first aid and exits',
                       'Storage room for boxes and coats'],
    'Vendors and deliveries': ['Caterer: arrival time, setup area, service style', 'Rentals: tables, chairs, linens, counts', 'AV: equipment list and tech contact',
                               'Florist and decor: delivery and removal time', 'Who signs for each delivery'],
    'Transport and parking': ['Guest parking or shuttle times', 'Vendor parking and unloading spot', 'Accessible drop-off point', 'Directions sent to guests'],
    'Audio, video and tech': ['Microphones and spare batteries', 'Screen, projector and cables', 'Slides tested on the venue laptop', 'Music and volume plan'],
}


def logistics_pdf():
    W, H = letter
    c = new(OUT / 'event-logistics-checklist.pdf', 'Event Logistics Checklist | NexalyPlanner')

    def checklist_page(title, sub, groups):
        header(c, title, sub)
        y = H - 104
        for g, items in groups.items():
            if y < 120: foot(c); c.showPage(); header(c, title + ' (continued)', sub); y = H - 104
            c.setFillColor(SOFT); c.rect(36, y - 6, W - 72, 20, fill=1, stroke=0); text(c, 44, y, g, 11, 'NXBold'); y -= 24
            for it in items:
                c.setStrokeColor(NAVY); c.rect(44, y - 2, 10, 10, fill=0, stroke=1); text(c, 62, y, it, 9.5)
                c.setStrokeColor(LINE); c.line(380, y - 2, 460, y - 2); c.line(470, y - 2, W - 40, y - 2); y -= 19
            text(c, 380, y + 8, 'Owner', 6.5, color=MUTED); text(c, 470, y + 8, 'Done date', 6.5, color=MUTED); y -= 10
        foot(c); c.showPage()

    checklist_page('Event logistics checklist: timeline', 'Event: ______________________   Date: ____________   Venue: ____________________', LOGI)
    checklist_page('Event logistics checklist: by area', 'Tick each item when it is confirmed in writing', SECTIONS)
    # delivery + run of show
    header(c, 'Load-in, deliveries and run of show', 'One row per arrival or moment. Share this page with every vendor.')
    y = H - 104
    for title, cols, rows in [('Deliveries and load-in', ['Time', 'Vendor / item', 'Entrance', 'Contact', 'Signed by'], 9),
                              ('Run of show', ['Time', 'What happens', 'Who leads', 'Tech cue', 'Notes'], 11)]:
        text(c, 36, y, title, 12, 'NXBold'); y -= 18
        widths = [60, 170, 100, 110, 100]; x = 36
        c.setFillColor(SOFT); c.rect(36, y - 6, sum(widths), 18, fill=1, stroke=0)
        for wdt, name in zip(widths, cols): text(c, x + 4, y, name, 8.5, 'NXBold'); x += wdt
        y -= 6; c.setStrokeColor(LINE)
        for _ in range(rows):
            c.rect(36, y - 20, sum(widths), 20, fill=0, stroke=1); x = 36
            for wdt in widths[:-1]: x += wdt; c.line(x, y, x, y - 20)
            y -= 20
        y -= 26
    foot(c); c.showPage(); c.save()


def logistics_xlsx():
    wb = Workbook(); ws = wb.active; ws.title = 'Logistics checklist'
    ws['A1'] = 'Event logistics checklist (edit tasks, owners and dates)'; ws['A1'].font = Font(bold=True, size=13, color='193D48')
    ws['A2'] = 'Event date'; ws['B2'] = dt.date(2027, 3, 20); ws['B2'].fill = IN; ws['B2'].number_format = 'yyyy-mm-dd'
    ws['D2'] = 'Due dates count back from the event date. Status: To do, Confirmed, Done.'
    head_row(ws, 4, ['Phase', 'Task', 'Owner', 'Days before event', 'Due date', 'Status', 'Days left', 'Notes'])
    offsets = {'8+ weeks before': 56, '4 to 6 weeks before': 35, '1 to 2 weeks before': 10, 'Event day': 0, 'After the event': -2}
    dv = DataValidation(type='list', formula1='"To do,Confirmed,Done"', allow_blank=True); ws.add_data_validation(dv)
    r = 5
    for phase, items in LOGI.items():
        for it in items:
            for col, val in ((1, phase), (2, it), (3, ''), (4, offsets[phase]), (6, 'To do'), (8, '')):
                c = ws.cell(row=r, column=col, value=val); c.border = BOX
                if col in (3, 4, 6, 8): c.fill = IN
            dv.add(ws.cell(row=r, column=6))
            c = ws.cell(row=r, column=5, value=f'=IF(D{r}="","",$B$2-D{r})'); c.number_format = 'yyyy-mm-dd'; c.border = BOX
            ws.cell(row=r, column=7, value=f'=IF(OR(E{r}="",F{r}="Done"),"",E{r}-TODAY())').border = BOX
            r += 1
    ws.cell(row=r + 1, column=1, value='Open tasks').font = B
    ws.cell(row=r + 1, column=2, value=f'=COUNTIF(F5:F{r - 1},"<>Done")')
    for col, w in zip('ABCDEFGH', (20, 58, 14, 11, 12, 11, 10, 26)): ws.column_dimensions[col].width = w
    ws.freeze_panes = 'A5'
    d = wb.create_sheet('Deliveries')
    d['A1'] = 'Deliveries and load-in schedule'; d['A1'].font = Font(bold=True, size=13, color='193D48')
    head_row(d, 3, ['Time', 'Vendor', 'Item', 'Entrance / dock', 'Contact name', 'Phone', 'Signed by', 'Pick-up time'])
    rows = [('07:30', 'Rental company', 'Tables, chairs, linens', 'Dock B', '', '', '', '22:00'), ('08:30', 'AV company', 'Mics, screen, projector', 'Dock B', '', '', '', '21:30'),
            ('10:00', 'Caterer', 'Lunch for 120', 'Kitchen door', '', '', '', '15:00'), ('11:00', 'Florist', 'Table centerpieces', 'Main lobby', '', '', '', '21:00')] + [('',) * 8] * 12
    for r, row in enumerate(rows, 4):
        for col, val in enumerate(row, 1):
            c = d.cell(row=r, column=col, value=val); c.fill = IN; c.border = BOX
    for col, w in zip('ABCDEFGH', (8, 18, 24, 15, 16, 14, 12, 12)): d.column_dimensions[col].width = w
    save_calculated(wb, XL / 'event-logistics-checklist.xlsx')


if __name__ == '__main__':
    adhd_pdf(); ap_xlsx(); logistics_pdf(); logistics_xlsx(); print('built')
