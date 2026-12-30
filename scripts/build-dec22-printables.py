"""Build the printables for the Dec 22 2026 batch (5 free template pages + 3 journal posts).

- 52-week savings challenge (classic, reverse, $5, custom and pick-a-box), dated for 2027
- Teacher planner 2027 (23 pages) + Excel gradebook
- Password log (A-Z, key accounts, home network) with safety notes
- Car maintenance log (vehicle info, schedule, service, oil, tires, fuel, example) + Excel log with MPG
- Sinking funds tracker (planner, 12 progress bars, balance log, example) + Excel tracker
- Yard sale price guide (printable chart) and adult chore chart (weekly chart, lists, fair split, example)

All artwork is drawn with reportlab primitives; no third-party images.

Usage: python3 scripts/build-dec22-printables.py
"""
import calendar
import datetime as dt
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import letter, landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

pdfmetrics.registerFont(TTFont('NX', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('NXBold', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
pdfmetrics.registerFont(TTFont('NXSerif', '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'))

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/downloads'
XL = ROOT / 'downloads'
NAVY, TEAL, LINE, MUTED, SOFT, TERRA = (HexColor('#193d48'), HexColor('#176d66'), HexColor('#c3d4ce'),
                                        HexColor('#4c6068'), HexColor('#eef4f2'), HexColor('#c56a4a'))
CREDIT = 'Free printable from nexalyplanner.com'
W, H = letter

HOLIDAYS_2027 = {
    (1, 1): "New Year's Day", (1, 18): 'MLK Jr. Day', (2, 15): "Washington's Birthday",
    (5, 31): 'Memorial Day', (6, 19): 'Juneteenth', (7, 4): 'Independence Day',
    (9, 6): 'Labor Day', (10, 11): 'Columbus Day', (11, 11): 'Veterans Day',
    (11, 25): 'Thanksgiving', (12, 25): 'Christmas Day',
}


# ---------- shared drawing helpers ----------

def new(path, title, size=letter):
    c = canvas.Canvas(str(path), pagesize=size)
    c.setTitle(title); c.setAuthor('NexalyPlanner'); c.setCreator('nexalyplanner.com')
    return c


def foot(c, w=W):
    c.setFont('NX', 7); c.setFillColor(MUTED); c.drawCentredString(w / 2, 16, CREDIT)


def header(c, title, sub='', w=W, h=H, color=NAVY):
    c.setFillColor(color); c.rect(0, h - 74, w, 74, fill=1, stroke=0)
    c.setFillColor(white); c.setFont('NXSerif', 21); c.drawString(36, h - 44, title)
    if sub:
        c.setFont('NX', 9); c.drawString(36, h - 61, sub)


def text(c, x, y, s, size=9, font='NX', color=NAVY):
    c.setFont(font, size); c.setFillColor(color); c.drawString(x, y, s)


def ctext(c, x, y, s, size=9, font='NX', color=NAVY):
    c.setFont(font, size); c.setFillColor(color); c.drawCentredString(x, y, s)


def wrap(c, x, y, s, width, size=9, font='NX', color=NAVY, lead=None):
    lead = lead or size + 3
    c.setFont(font, size); c.setFillColor(color)
    line = ''
    for word in s.split():
        trial = (line + ' ' + word).strip()
        if c.stringWidth(trial, font, size) > width:
            c.drawString(x, y, line); y -= lead; line = word
        else:
            line = trial
    if line:
        c.drawString(x, y, line); y -= lead
    return y


def box(c, x, y, w, h, label='', fill=SOFT):
    c.setFillColor(fill); c.setStrokeColor(LINE); c.roundRect(x, y, w, h, 5, fill=1, stroke=1)
    if label:
        text(c, x + 8, y + h - 14, label.upper(), 8, 'NXBold', TEAL)


def lines_in(c, x, y, w, h, gap=20, top=24):
    c.setStrokeColor(LINE)
    yy = y + h - top
    while yy > y + 6:
        c.line(x + 8, yy, x + w - 8, yy); yy -= gap


def table(c, x, top, cols, rows, row_h=18, data=None, head_size=7.5, body_size=8, fill_color=TERRA,
          zebra=True):
    """cols: list of (label, width). Draws header + rows; data: list of row value lists."""
    total = sum(w for _, w in cols)
    c.setFillColor(NAVY); c.rect(x, top - row_h, total, row_h, fill=1, stroke=0)
    cx = x
    for label, w in cols:
        c.setFont('NXBold', head_size); c.setFillColor(white)
        c.drawString(cx + 4, top - row_h + 6, label)
        cx += w
    y = top - row_h
    for r in range(rows):
        y -= row_h
        if zebra and r % 2:
            c.setFillColor(HexColor('#f5f9f7')); c.rect(x, y, total, row_h, fill=1, stroke=0)
        c.setStrokeColor(LINE); c.setLineWidth(0.6); c.rect(x, y, total, row_h, fill=0, stroke=1)
        cx = x
        for i, (_, w) in enumerate(cols):
            c.line(cx, y, cx, y + row_h)
            if data and r < len(data) and i < len(data[r]) and data[r][i] not in (None, ''):
                c.setFont('NX', body_size); c.setFillColor(fill_color)
                c.drawString(cx + 4, y + 5.5, str(data[r][i]))
            cx += w
    c.setLineWidth(1)
    return y


def checkbox(c, x, y, s=8, ticked=False):
    c.setStrokeColor(NAVY); c.setLineWidth(0.8); c.rect(x, y, s, s, fill=0, stroke=1)
    if ticked:
        c.setStrokeColor(TERRA); c.setLineWidth(1.5)
        c.line(x + 1.5, y + s / 2, x + s * .4, y + 1.5); c.line(x + s * .4, y + 1.5, x + s - 1, y + s - 1)
    c.setLineWidth(1)


def month_grid(c, x, y, w, h, year, month, holidays=None, first_weekday=6, label=True, small=False):
    cal = calendar.Calendar(firstweekday=first_weekday)
    weeks = cal.monthdayscalendar(year, month)
    names = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'] if first_weekday == 6 else \
        ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
    cw = w / 7
    head = 12 if small else 18
    rh = (h - head) / len(weeks)
    c.setFillColor(NAVY); c.rect(x, y + h - head, w, head, fill=1, stroke=0)
    for i, n in enumerate(names):
        ctext(c, x + cw * i + cw / 2, y + h - head + (3 if small else 6), n[0] if small else n, 6 if small else 8,
              'NXBold', white)
    for r, week in enumerate(weeks):
        for i, d in enumerate(week):
            cx, cy = x + cw * i, y + h - head - rh * (r + 1)
            c.setStrokeColor(LINE); c.setLineWidth(0.6); c.rect(cx, cy, cw, rh, fill=0, stroke=1)
            if d:
                hol = holidays and (month, d) in holidays
                if hol:
                    c.setFillColor(HexColor('#fbeee8')); c.rect(cx + .5, cy + .5, cw - 1, rh - 1, fill=1, stroke=0)
                if small:
                    ctext(c, cx + cw / 2, cy + rh / 2 - 2.5, str(d), 6.5, 'NXBold' if hol else 'NX',
                          TERRA if hol else NAVY)
                else:
                    text(c, cx + 4, cy + rh - 11, str(d), 9, 'NXBold', TERRA if hol else NAVY)
                    if hol:
                        text(c, cx + 4, cy + 4, holidays[(month, d)][:22], 5.6, 'NX', TERRA)
    c.setLineWidth(1)


# ---------- shared Excel helpers ----------

def print_setup(ws, title_row, area=None, landscape_page=False):
    """Fit every column on one page wide and repeat the header row on each printed page."""
    ws.page_setup.orientation = 'landscape' if landscape_page else 'portrait'
    ws.page_setup.paperSize = ws.PAPERSIZE_LETTER
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
    ws.print_title_rows = f'{title_row}:{title_row}'
    if area:
        ws.print_area = area


def save_calculated(wb, path):
    """Save wb with calculated values stored next to each formula.

    openpyxl writes formulas without results, so phone previews and Excel's Protected View show empty
    cells. LibreOffice calculates a copy; its results are written into our file, which keeps its own styles.
    Excel still recalculates on opening.
    """
    wb.calculation.fullCalcOnLoad = True
    wb.save(path)
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['soffice', f'-env:UserInstallation=file://{tmp}/profile', '--headless', '--convert-to', 'xlsx',
                        '--outdir', tmp, str(path)], check=True, capture_output=True)
        values = load_workbook(Path(tmp) / path.name, data_only=True)
        out = Path(tmp) / 'out.xlsx'
        with zipfile.ZipFile(path) as src, zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as dst:
            for item in src.namelist():
                body = src.read(item)
                m = re.fullmatch(r'xl/worksheets/sheet(\d+)\.xml', item)
                if m:
                    ws = values.worksheets[int(m[1]) - 1]

                    def fill(cell):
                        v = ws[cell[1]].value
                        if isinstance(v, (dt.datetime, dt.date)):
                            v = (v - dt.datetime(1899, 12, 30)).days
                        if v is None or isinstance(v, str):
                            return f'<c r="{cell[1]}"{cell[2]} t="str">{cell[3]}<v>{escape(v or "")}</v></c>'
                        return f'<c r="{cell[1]}"{cell[2]}>{cell[3]}<v>{v}</v></c>'

                    body = re.sub(r'<c r="([A-Z]+\d+)"((?: s="\d+")?)>(<f>[^<]*</f>)<v\s*(?:/>|></v>)</c>', fill,
                                  body.decode()).encode()
                dst.writestr(item, body)
        shutil.copyfile(out, path)


# ---------- 52-week savings challenge ----------

def week_dates(year=2027):
    start = dt.date(year, 1, 1)
    out = []
    for k in range(52):
        a = start + dt.timedelta(days=7 * k); b = a + dt.timedelta(days=6)
        out.append(f"{a.strftime('%b')} {a.day}\u2013{'' if a.month == b.month else b.strftime('%b') + ' '}{b.day}")
    return out


def savings_table_page(c, title, sub, amounts, goal_label):
    header(c, title, sub, color=TEAL)
    dates = week_dates()
    total = sum(amounts) if amounts else None
    text(c, 36, H - 96, 'Start date:', 9, 'NXBold'); c.setStrokeColor(LINE); c.line(92, H - 98, 220, H - 98)
    text(c, 240, H - 96, 'Saving for:', 9, 'NXBold'); c.line(298, H - 98, 440, H - 98)
    text(c, 456, H - 96, goal_label, 9, 'NXBold', TERRA)
    cols = [('Wk', 26), ('Dates 2027', 92), ('Deposit', 58), ('Total', 55), ('\u2713', 26)]
    colw = sum(w for _, w in cols)
    for half in range(2):
        x = 36 + half * (colw + 26)
        data = []
        running = sum(amounts[:half * 26]) if amounts else 0
        for k in range(26):
            i = half * 26 + k
            if amounts:
                running += amounts[i]
                data.append([i + 1, dates[i], f'${amounts[i]:,}', f'${running:,}'])
            else:
                data.append([i + 1, dates[i]])
        y = table(c, x, H - 112, cols, 26, row_h=22.5, data=data, body_size=8, fill_color=NAVY)
        for k in range(26):
            checkbox(c, x + colw - 18, H - 112 - 22.5 * (k + 2) + 6.5, 10)
    if total:
        text(c, 36, 42, f'Year total if every week is done: ${total:,}', 10, 'NXBold', TEAL)
    else:
        text(c, 36, 42, 'Write your weekly amount in the Deposit column, then keep a running total.', 9, 'NX', MUTED)
    foot(c)


def savings_pick_page(c, amounts, title, sub):
    header(c, title, sub, color=TEAL)
    text(c, 36, H - 96, 'Each week, deposit any amount still on the grid and color its circle. Every circle done = '
         f'${sum(amounts):,}.', 9, 'NX', MUTED)
    cols, rows = 8, 7
    gx, gy, cw, rh = 46, 150, (W - 92) / cols, (H - 320) / rows
    k = 0
    for r in range(rows):
        for col in range(cols):
            if k >= len(amounts):
                break
            cx = gx + col * cw + cw / 2; cy = H - 130 - r * rh - rh / 2
            c.setStrokeColor(TEAL); c.setLineWidth(1.4); c.circle(cx, cy, min(cw, rh) / 2 - 6, fill=0, stroke=1)
            ctext(c, cx, cy - 5, f'${amounts[k]}', 13, 'NXBold', NAVY)
            k += 1
    c.setLineWidth(1)
    box(c, 36, 40, W - 72, 92, 'Notes: where the money goes, what you will do with it')
    lines_in(c, 36, 40, W - 72, 92)
    foot(c)


def build_savings():
    c = new(OUT / '52-week-savings-challenge-2027.pdf', '52-week savings challenge 2027 (free printable)')
    classic = list(range(1, 53))
    savings_table_page(c, '52-Week Savings Challenge 2027', 'Classic: save $1 in week 1, $2 in week 2 \u2026 $52 in week 52.',
                       classic, 'Goal: $1,378')
    c.showPage()
    savings_table_page(c, '52-Week Savings Challenge 2027: Reverse', 'Start big while motivation is high: $52 in week 1 down to $1 in December.',
                       classic[::-1], 'Goal: $1,378')
    c.showPage()
    savings_table_page(c, '52-Week Savings Challenge 2027: $5 Version', 'Add $5 each week: $5, $10, $15 \u2026 $260.',
                       [5 * k for k in classic], 'Goal: $6,890')
    c.showPage()
    savings_table_page(c, '52-Week Savings Challenge 2027: Custom', 'Choose your own weekly amount or fill in what you can each week.',
                       None, 'Goal: $________')
    c.showPage()
    order = [17, 3, 44, 29, 8, 52, 21, 36, 12, 47, 1, 33, 25, 40, 6, 19, 50, 14, 38, 27, 9, 45, 31, 4, 23, 42, 15,
             35, 11, 49, 28, 2, 39, 20, 46, 7, 32, 24, 51, 13, 37, 5, 43, 26, 10, 48, 18, 34, 22, 41, 30, 16]
    assert sorted(order) == classic
    savings_pick_page(c, order, '52-Week Challenge: Pick-a-Box', 'Any order you like. Low-cash week? Pick a small number.')
    c.save()


# ---------- teacher planner ----------

def teacher_cover(c):
    c.setFillColor(HexColor('#f4efe8')); c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setFillColor(TEAL); c.rect(0, H * .58, W, H * .42, fill=1, stroke=0)
    ctext(c, W / 2, H - 200, 'Teacher Planner', 44, 'NXSerif', white)
    ctext(c, W / 2, H - 268, '2027', 56, 'NXSerif', HexColor('#ffe9c9'))
    for i, lab in enumerate(['Name', 'School', 'Room', 'Grade / subjects', 'School year']):
        y = H * .5 - i * 46
        text(c, 120, y, lab, 11, 'NXBold', NAVY); c.setStrokeColor(NAVY); c.line(250, y - 2, W - 120, y - 2)
    foot(c)


def teacher_schedule(c):
    header(c, 'Class Schedule and Duties', 'Fill once at the start of the term. Pencil works best.')
    days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri']
    cols = [('Period / time', 90)] + [(d, 90) for d in days]
    table(c, 36, H - 92, cols, 10, row_h=40)
    box(c, 36, 120, 260, 130, 'Bell schedule')
    lines_in(c, 36, 120, 260, 130)
    box(c, 312, 120, W - 348, 130, 'Duties, meetings, clubs')
    lines_in(c, 312, 120, W - 348, 130)
    box(c, 36, 40, W - 72, 70, 'Important numbers: office, nurse, IT, team lead')
    lines_in(c, 36, 40, W - 72, 70)
    foot(c)


def teacher_year(c):
    header(c, '2027 at a Glance', 'US federal holidays shaded. Add your district breaks, PD days and testing windows.')
    gw, gh = (W - 72 - 2 * 16) / 3, (H - 120 - 3 * 14) / 4
    for m in range(1, 13):
        col, row = (m - 1) % 3, (m - 1) // 3
        x = 36 + col * (gw + 16); y = H - 92 - (row + 1) * gh - row * 14
        text(c, x, y + gh - 2, calendar.month_name[m], 9, 'NXBold', TEAL)
        month_grid(c, x, y, gw, gh - 12, 2027, m, HOLIDAYS_2027, small=True)
    foot(c)


def teacher_month(c, m):
    header(c, f'{calendar.month_name[m]} 2027', 'Monthly plan: units, assessments, events, deadlines.')
    month_grid(c, 36, 150, W - 72, H - 92 - 150, 2027, m, HOLIDAYS_2027)
    box(c, 36, 40, (W - 82) / 2, 100, 'Units and assessments')
    lines_in(c, 36, 40, (W - 82) / 2, 100, 18)
    box(c, 46 + (W - 82) / 2, 40, (W - 82) / 2, 100, 'To prepare this month')
    lines_in(c, 46 + (W - 82) / 2, 40, (W - 82) / 2, 100, 18)
    foot(c)


def teacher_weekly(c, filled=False):
    header(c, 'Weekly Lesson Plan' + (' \u2014 example' if filled else ''),
           'One page per week. Print as many as you need.')
    text(c, 36, H - 94, 'Week of:', 9, 'NXBold'); c.setStrokeColor(LINE); c.line(84, H - 96, 220, H - 96)
    text(c, 240, H - 94, 'Focus / standard:', 9, 'NXBold'); c.line(330, H - 96, W - 36, H - 96)
    if filled:
        text(c, 90, H - 93, 'January 11\u201315, 2027', 9, 'NX', TERRA)
        text(c, 336, H - 93, 'Fractions: compare and order (Grade 4 math)', 9, 'NX', TERRA)
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
    rows = ['Objective', 'Activities', 'Materials', 'Homework', 'Notes']
    lw, dw = 70, (W - 72 - 70) / 5
    top, rh = H - 112, (H - 112 - 60) / (len(rows) + 0.4)
    c.setFillColor(NAVY); c.rect(36, top - 18, W - 72, 18, fill=1, stroke=0)
    for i, d in enumerate(days):
        ctext(c, 36 + lw + dw * i + dw / 2, top - 13, d, 8.5, 'NXBold', white)
    ex = {
        (0, 0): 'Compare with', (0, 1): 'Benchmark 1/2', (0, 2): 'Order 3 fractions', (0, 3): 'Equivalent', (0, 4): 'Quiz + review',
        (1, 0): 'Fraction strips', (1, 1): 'Number line', (1, 2): 'Card sort, pairs', (1, 3): 'Area models', (1, 4): '10-question quiz',
        (2, 0): 'Strips, glue', (2, 1): 'Floor tape line', (2, 2): 'Sort cards x15', (2, 3): 'Grid paper', (2, 4): 'Quiz copies x28',
        (3, 0): 'p. 112 #1\u20138', (3, 1): 'p. 114 #1\u20136', (3, 2): 'None', (3, 3): 'p. 118 #2\u201310', (3, 4): 'None',
        (4, 0): 'Sam absent', (4, 2): 'Observe: Ms. Lee', (4, 4): 'Enter quiz scores',
    }
    for r, lab in enumerate(rows):
        y = top - 18 - rh * (r + 1)
        c.setFillColor(SOFT); c.rect(36, y, lw, rh, fill=1, stroke=0)
        text(c, 42, y + rh - 14, lab, 8, 'NXBold', TEAL)
        for i in range(5):
            x = 36 + lw + dw * i
            c.setStrokeColor(LINE); c.rect(x, y, dw, rh, fill=0, stroke=1)
            if filled and (r, i) in ex:
                text(c, x + 5, y + rh - 14, ex[(r, i)], 7.6, 'NX', TERRA)
        c.setStrokeColor(LINE); c.rect(36, y, lw, rh, fill=0, stroke=1)
    foot(c)


def teacher_gradebook(c):
    W2, H2 = landscape(letter)
    c.setPageSize((W2, H2))
    header(c, 'Gradebook', 'Class / period: ____________   Term: ________   Write points possible in the top row.', W2, H2)
    cols = [('#', 20), ('Student', 140)] + [('', 32.8)] * 15 + [('Total', 44), ('%', 36)]
    data = [['', ''], ['', '']] + [[str(k + 1)] for k in range(30)]
    rh = 14.2
    table(c, 30, H2 - 84, cols, 32, row_h=rh, data=data, fill_color=MUTED)
    for k, lab in ((2, 'Assignment / date'), (3, 'Points possible')):
        text(c, 54, H2 - 84 - rh * k + 4.5, lab, 7.5, 'NXBold', TERRA)
    foot(c, W2)
    c.showPage(); c.setPageSize(letter)


def teacher_seating(c):
    header(c, 'Seating Chart', 'Write names in pencil. Front of the room is at the top.')
    c.setFillColor(NAVY); c.rect(W / 2 - 90, H - 120, 180, 26, fill=1, stroke=0)
    ctext(c, W / 2, H - 111, 'FRONT / BOARD', 9, 'NXBold', white)
    cols, rows = 6, 6
    dw, dh, gx, gy = 70, 52, (W - 72 - 6 * 70) / 5, 22
    for r in range(rows):
        for k in range(cols):
            x = 36 + k * (dw + gx); y = H - 170 - r * (dh + gy) - dh
            c.setStrokeColor(TEAL); c.setFillColor(white); c.roundRect(x, y, dw, dh, 5, fill=1, stroke=1)
            c.setStrokeColor(LINE); c.line(x + 6, y + 14, x + dw - 6, y + 14)
    box(c, 36, 40, W - 72, 74, 'Notes: groups, needs near the front, rotation date')
    lines_in(c, 36, 40, W - 72, 74)
    foot(c)


def teacher_roster(c):
    header(c, 'Class Roster and Contacts', 'Keep this page private. Follow your school\u2019s rules for student information.')
    cols = [('#', 20), ('Student', 130), ('Parent / guardian', 120), ('Phone', 90), ('Email', 120), ('Notes', W - 72 - 480)]
    table(c, 36, H - 92, cols, 30, row_h=21.5, data=[[k + 1] for k in range(30)], fill_color=MUTED)
    foot(c)


def teacher_parent_log(c):
    header(c, 'Parent Communication Log', 'Record every call, email and meeting. Note the follow-up date.')
    cols = [('Date', 56), ('Student', 96), ('Who', 80), ('How', 54), ('Reason / summary', 180), ('Follow-up', W - 72 - 466)]
    table(c, 36, H - 92, cols, 24, row_h=26)
    foot(c)


def teacher_sub(c):
    header(c, 'Substitute Teacher Information', 'Keep a copy in your sub folder with tomorrow\u2019s plans.')
    items = [('Class lists and seating charts are', 60), ('Daily schedule and bell times', 80), ('Attendance: how and when to submit', 60),
             ('Students who need extra support or medical attention (see nurse)', 70),
             ('Helpful students and nearby teachers', 60), ('Emergency procedures and exits', 60),
             ('If lessons finish early', 60), ('Notes for me when I return', 80)]
    y = H - 92
    for lab, h in items:
        y -= h + 8
        box(c, 36, y, W - 72, h, lab); lines_in(c, 36, y, W - 72, h, 18)
    foot(c)


def teacher_todo(c):
    header(c, 'To-Do and Meeting Notes', 'Use one page per week or per meeting.')
    box(c, 36, 300, (W - 82) / 2, H - 92 - 300, 'To do')
    y = H - 130
    while y > 310:
        checkbox(c, 46, y - 2, 8); c.setStrokeColor(LINE); c.line(60, y - 3, 36 + (W - 82) / 2 - 10, y - 3); y -= 22
    box(c, 46 + (W - 82) / 2, 300, (W - 82) / 2, H - 92 - 300, 'Waiting on / ask')
    lines_in(c, 46 + (W - 82) / 2, 300, (W - 82) / 2, H - 92 - 300, 22)
    box(c, 36, 40, W - 72, 250, 'Meeting notes: date, who, decisions, actions')
    lines_in(c, 36, 40, W - 72, 250, 22)
    foot(c)


def build_teacher():
    c = new(OUT / 'teacher-planner-2027.pdf', 'Free printable teacher planner 2027')
    pages = [teacher_cover, teacher_schedule, teacher_year]
    for p in pages:
        p(c); c.showPage()
    for m in range(1, 13):
        teacher_month(c, m); c.showPage()
    teacher_weekly(c); c.showPage()
    teacher_weekly(c, True); c.showPage()
    teacher_gradebook(c)
    for p in (teacher_seating, teacher_roster, teacher_parent_log, teacher_sub, teacher_todo):
        p(c); c.showPage()
    c.save()
    build_gradebook_xlsx()


def head_style(ws, row, ncol):
    for col in range(1, ncol + 1):
        cell = ws.cell(row=row, column=col)
        cell.font = Font(bold=True, color='FFFFFF'); cell.fill = PatternFill('solid', fgColor='193D48')
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)


def build_gradebook_xlsx():
    wb = Workbook(); ws = wb.active; ws.title = 'Gradebook'
    ws['A1'] = 'Teacher planner gradebook (free from nexalyplanner.com)'; ws['A1'].font = Font(bold=True, size=13)
    ws['A2'] = 'Enter assignment names in row 4 and points possible in row 5. Scores go in rows 6-35. Totals, % and letter grades calculate automatically.'
    heads = ['#', 'Student'] + [f'Assignment {k}' for k in range(1, 16)] + ['Points earned', 'Points possible', '%', 'Grade']
    for i, h in enumerate(heads, 1):
        ws.cell(row=4, column=i, value=h)
    head_style(ws, 4, len(heads))
    ws.cell(row=5, column=2, value='Points possible').font = Font(bold=True, italic=True)
    for k in range(15):
        ws.cell(row=5, column=3 + k, value=None)
    last = 2 + 15
    from openpyxl.utils import get_column_letter as L
    for r in range(6, 36):
        ws.cell(row=r, column=1, value=r - 5)
        ws.cell(row=r, column=last + 1, value=f'=IF(COUNT({L(3)}{r}:{L(last)}{r})=0,"",SUM({L(3)}{r}:{L(last)}{r}))')
        ws.cell(row=r, column=last + 2,
                value=f'=IF(COUNT({L(3)}{r}:{L(last)}{r})=0,"",SUMPRODUCT(--ISNUMBER({L(3)}{r}:{L(last)}{r}),$C$5:${L(last)}$5))')
        ws.cell(row=r, column=last + 3, value=f'=IF(OR({L(last + 2)}{r}="",{L(last + 2)}{r}=0),"",{L(last + 1)}{r}/{L(last + 2)}{r})')
        ws.cell(row=r, column=last + 3).number_format = '0.0%'
        ws.cell(row=r, column=last + 4,
                value=f'=IF({L(last + 3)}{r}="","",LOOKUP(ROUND({L(last + 3)}{r}*100,6),\'Grade scale\'!$A$2:$A$6,\'Grade scale\'!$B$2:$B$6))')
    ws.column_dimensions['A'].width = 5; ws.column_dimensions['B'].width = 24
    for col in range(3, last + 5):
        ws.column_dimensions[L(col)].width = 12
    ws.freeze_panes = 'C6'
    scale = wb.create_sheet('Grade scale')
    scale.append(['Minimum %', 'Grade']); head_style(scale, 1, 2)
    for p, g in [(0, 'F'), (60, 'D'), (70, 'C'), (80, 'B'), (90, 'A')]:
        scale.append([p, g])
    scale.append([]); scale.append(['Change the minimum % or the letters above to match your school. Keep the lowest % at the top. The Gradebook sheet updates by itself.'])
    print_setup(ws, 4, 'A1:U35', landscape_page=True)
    save_calculated(wb, XL / 'teacher-gradebook-template.xlsx')


# ---------- password log ----------

PW_FIELDS = ['Website / app', 'Username or email', 'Password hint (not the password)', '2-step method', 'Recovery email / phone', 'Updated']


def pw_entry(c, x, y, w, h):
    c.setStrokeColor(LINE); c.setFillColor(white); c.roundRect(x, y, w, h, 4, fill=1, stroke=1)
    fh = (h - 8) / 4
    rows = [(PW_FIELDS[0], PW_FIELDS[5]), (PW_FIELDS[1], None), (PW_FIELDS[2], None), (PW_FIELDS[3], PW_FIELDS[4])]
    for i, (a, b) in enumerate(rows):
        yy = y + h - 4 - fh * (i + 1)
        if b:
            split = w * (0.66 if i == 0 else 0.42)
            text(c, x + 6, yy + fh - 9, a, 6.4, 'NXBold', TEAL); text(c, x + split + 6, yy + fh - 9, b, 6.4, 'NXBold', TEAL)
            c.setStrokeColor(LINE); c.line(x + split, yy + 3, x + split, yy + fh - 2)
        else:
            text(c, x + 6, yy + fh - 9, a, 6.4, 'NXBold', TEAL)
        c.setStrokeColor(LINE); c.line(x + 6, yy + 2, x + w - 6, yy + 2)


def pw_letters(c, a, b):
    header(c, f'Password Log  {a} \u00b7 {b}', 'Write hints, not full passwords, unless this book stays locked away at home.')
    half = (H - 92 - 40) / 2
    for k, letter_ in enumerate((a, b)):
        top = H - 88 - k * half
        c.setFillColor(TEAL); c.circle(52, top - 18, 14, fill=1, stroke=0)
        ctext(c, 52, top - 23, letter_, 14, 'NXBold', white)
        ew, eh = (W - 72 - 12) / 2, (half - 44) / 2
        for i in range(4):
            col, row = i % 2, i // 2
            pw_entry(c, 36 + col * (ew + 12), top - 40 - (row + 1) * eh - row * 4, ew, eh)
    foot(c)


def pw_intro(c):
    header(c, 'Password Log', 'A paper backup for logins, kept somewhere safe.')
    y = H - 110
    tips = [
        ('Use hints instead of full passwords.', 'For example "4 words: first concert + city" instead of the password itself.'),
        ('Keep it at home, out of sight.', 'A locked drawer or fire-safe box. Do not carry it in a laptop bag.'),
        ('Turn on 2-step verification for email and banking.', 'Write which method you use (app, text, key), never the one-time codes.'),
        ('Store backup codes separately.', 'Print recovery codes and keep them in a different place from this log.'),
        ('Consider a password manager too.', 'US cybersecurity agency CISA recommends password managers. This log can hold the master password hint and recovery details.'),
        ('Update the date when you change a password.', 'It shows which entries are old and which accounts you no longer use.'),
    ]
    for t, d in tips:
        text(c, 46, y, '\u2022 ' + t, 10.5, 'NXBold', NAVY); y = wrap(c, 58, y - 15, d, W - 110, 9.2, 'NX', MUTED) - 12
    box(c, 36, 60, W - 72, y - 80, 'If something happens to me, contact (optional)')
    lines_in(c, 36, 60, W - 72, y - 80, 24)
    foot(c)


def pw_key_accounts(c):
    header(c, 'Key Accounts', 'The accounts that unlock everything else. Fill these first.')
    names = ['Main email', 'Second email', 'Phone carrier', 'Apple / Google account', 'Bank', 'Credit card',
             'Password manager', 'Health portal']
    ew, eh = (W - 72 - 12) / 2, (H - 92 - 40 - 3 * 10) / 4
    for i, n in enumerate(names):
        col, row = i % 2, i // 2
        x, y = 36 + col * (ew + 12), H - 90 - (row + 1) * eh - row * 10
        pw_entry(c, x, y, ew, eh - 14)
        text(c, x + 2, y + eh - 10, n.upper(), 8, 'NXBold', TERRA)
    foot(c)


def pw_network(c):
    header(c, 'Home Network and Devices', 'Wi-Fi, router and devices: what you need when something stops working.')
    box(c, 36, H - 250, (W - 82) / 2, 150, 'Wi-Fi')
    for i, lab in enumerate(['Network name', 'Password hint', 'Guest network', 'Guest password hint']):
        y = H - 130 - i * 28; text(c, 46, y, lab, 8, 'NXBold', TEAL); c.setStrokeColor(LINE); c.line(150, y - 2, 36 + (W - 82) / 2 - 10, y - 2)
    box(c, 46 + (W - 82) / 2, H - 250, (W - 82) / 2, 150, 'Router and internet')
    for i, lab in enumerate(['Provider', 'Account #', 'Router admin address', 'Admin login hint']):
        y = H - 130 - i * 28; x0 = 56 + (W - 82) / 2
        text(c, x0, y, lab, 8, 'NXBold', TEAL); c.setStrokeColor(LINE); c.line(x0 + 110, y - 2, W - 46, y - 2)
    cols = [('Device', 120), ('Model', 110), ('Login / PIN hint', 140), ('Serial #', W - 72 - 370)]
    text(c, 36, H - 272, 'DEVICES', 8, 'NXBold', TEAL)
    table(c, 36, H - 280, cols, 12, row_h=22)
    cols = [('Software / subscription', 170), ('License key or account', 190), ('Renews', W - 72 - 360)]
    table(c, 36, 196, cols, 6, row_h=22)
    foot(c)


def build_password():
    c = new(OUT / 'password-log-printable.pdf', 'Free printable password log (A to Z)')
    pw_intro(c); c.showPage(); pw_key_accounts(c); c.showPage()
    abc = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    for i in range(0, 26, 2):
        pw_letters(c, abc[i], abc[i + 1]); c.showPage()
    pw_network(c); c.save()


# ---------- car maintenance log ----------

CAR_SCHEDULE = [
    ('Engine oil and filter', 'Often 5,000\u201310,000 mi'), ('Tire rotation', '5,000\u20137,500 mi'),
    ('Tire pressure check', 'Monthly'), ('Engine air filter', '15,000\u201330,000 mi'), ('Cabin air filter', '15,000\u201330,000 mi'),
    ('Wiper blades', '6\u201312 months'), ('Brake pads and rotors (inspect)', 'Each oil change or rotation'), ('Brake fluid', 'Per manual'),
    ('Coolant', 'Per manual'), ('Transmission fluid', 'Per manual'), ('Spark plugs', 'Per manual'), ('Battery test', 'Yearly after 3 years'),
    ('Registration / inspection', 'Yearly'), ('Insurance renewal', '6 or 12 months'),
]


def car_info(c):
    header(c, 'Car Maintenance Log', 'Vehicle details: fill once, keep in the glove box or at home.')
    fields = ['Year / make / model', 'Trim / engine', 'VIN', 'License plate', 'Purchase date and mileage', 'Tire size and pressure (door jamb)',
              'Oil type and capacity', 'Insurance company and policy #', 'Registration renewal month', 'Warranty ends (date / miles)',
              'Usual repair shop and phone', 'Roadside assistance phone']
    y = H - 110
    for f in fields:
        text(c, 46, y, f, 9, 'NXBold', TEAL); c.setStrokeColor(LINE); c.line(250, y - 2, W - 46, y - 2); y -= 30
    box(c, 36, 40, W - 72, y - 40, 'Notes: recalls, known issues, parts numbers')
    lines_in(c, 36, 40, W - 72, y - 40, 22)
    foot(c)


def car_schedule(c):
    header(c, 'Maintenance Schedule', 'Copy the intervals from your owner\u2019s manual. The ranges below are common, not a rule.')
    cols = [('Service', 150), ('Typical interval', 140), ('Your manual says', 92), ('Last done (date / mi)', 100), ('Next due', W - 72 - 482)]
    data = [[s, i] for s, i in CAR_SCHEDULE] + [[]] * 4
    table(c, 36, H - 92, cols, len(data), row_h=27, data=data, fill_color=NAVY, body_size=7.6)
    foot(c)


def car_log_page(c, title, sub, cols, rows, data=None, rh=26):
    header(c, title, sub)
    table(c, 36, H - 92, cols, rows, row_h=rh, data=data)
    foot(c)


def build_car():
    c = new(OUT / 'car-maintenance-log-printable.pdf', 'Free printable car maintenance log')
    car_info(c); c.showPage(); car_schedule(c); c.showPage()
    svc = [('Date', 56), ('Odometer', 60), ('Service or repair', 170), ('Shop / DIY', 80), ('Cost', 50), ('Next due', W - 72 - 416)]
    car_log_page(c, 'Service and Repair Log', 'Every visit, every receipt. Staple receipts to the back.', svc, 24); c.showPage()
    oil = [('Date', 60), ('Odometer', 66), ('Oil type', 110), ('Filter', 90), ('Shop / DIY', 90), ('Next at', W - 72 - 416)]
    car_log_page(c, 'Oil Change Log', 'Write the next-due mileage on the sticker and here.', oil, 24); c.showPage()
    tire = [('Date', 56), ('Odometer', 60), ('Rotation', 56), ('PSI LF/RF/LR/RR', 110), ('Tread 32nds LF/RF/LR/RR', 140), ('Notes', W - 72 - 422)]
    car_log_page(c, 'Tire Log', 'Check pressure cold. Replace tires at 2/32 in tread at the latest; many experts suggest 4/32.', tire, 24); c.showPage()
    fuel = [('Date', 56), ('Odometer', 66), ('Gallons', 56), ('Price/gal', 60), ('Total', 56), ('Miles since', 66), ('MPG', W - 72 - 360)]
    car_log_page(c, 'Fuel Log', 'Fill the tank each time. MPG = miles since last fill \u00f7 gallons.', fuel, 23); c.showPage()
    ex = [['01/09/27', '48,210', 'Oil + filter, 0W-20 full synthetic', 'Quick Lube', '$79', '55,710 mi'],
          ['01/09/27', '48,210', 'Tire rotation, pressure set 35 psi', 'Quick Lube', '$0', '54,000 mi'],
          ['02/20/27', '50,060', 'Wiper blades (both front)', 'DIY', '$34', 'Feb 2028'],
          ['03/14/27', '51,420', 'Cabin air filter', 'DIY', '$18', '66,000 mi'],
          ['04/02/27', '52,050', 'Front brake pads + rotors', 'Main St Auto', '$486', 'Inspect at oil'],
          ['05/18/27', '54,030', 'Tire rotation', 'Main St Auto', '$25', '60,000 mi']]
    car_log_page(c, 'Service and Repair Log \u2014 example', 'A fictional 2019 compact car. Year-to-date spend: $642.', svc, 12, ex, 30)
    c.save()
    build_car_xlsx()


def build_car_xlsx():
    wb = Workbook(); ws = wb.active; ws.title = 'Service log'
    ws.append(['Car maintenance log (free from nexalyplanner.com)']); ws['A1'].font = Font(bold=True, size=13)
    ws.append(['Date', 'Odometer', 'Service or repair', 'Shop / DIY', 'Cost', 'Next due (miles)', 'Notes'])
    head_style(ws, 2, 7)
    for col, w in zip('ABCDEFG', [12, 12, 36, 18, 10, 16, 30]):
        ws.column_dimensions[col].width = w
    for r in range(3, 103):
        ws[f'A{r}'].number_format = 'mm/dd/yyyy'; ws[f'E{r}'].number_format = '$#,##0.00'; ws[f'B{r}'].number_format = '#,##0'
    ws['I2'] = 'Total spent'; ws['I2'].font = Font(bold=True); ws['J2'] = '=SUM(E3:E102)'; ws['J2'].number_format = '$#,##0.00'
    ws.column_dimensions['I'].width = 14; ws.column_dimensions['J'].width = 12
    ws.freeze_panes = 'A3'
    sc = wb.create_sheet('Schedule')
    sc.append(['Service', 'Interval (miles)', 'Interval (months)', 'Last done (miles)', 'Last done (date)', 'Next due (miles)', 'Next due (date)'])
    head_style(sc, 1, 7)
    for i, (s, _) in enumerate(CAR_SCHEDULE, 2):
        sc.cell(row=i, column=1, value=s)
        sc.cell(row=i, column=6, value=f'=IF(OR(B{i}="",D{i}=""),"",D{i}+B{i})')
        sc.cell(row=i, column=7, value=f'=IF(OR(C{i}="",E{i}=""),"",EDATE(E{i},C{i}))')
        sc.cell(row=i, column=5).number_format = 'mm/dd/yyyy'; sc.cell(row=i, column=7).number_format = 'mm/dd/yyyy'
        sc.cell(row=i, column=6).number_format = '#,##0'; sc.cell(row=i, column=4).number_format = '#,##0'
    sc.cell(row=len(CAR_SCHEDULE) + 3, column=1, value='Fill intervals from your owner\u2019s manual.')
    for col, w in zip('ABCDEFG', [32, 16, 16, 18, 16, 16, 16]):
        sc.column_dimensions[col].width = w
    fu = wb.create_sheet('Fuel log')
    fu.append(['Date', 'Odometer', 'Gallons', 'Price per gallon', 'Total cost', 'Miles since last fill', 'MPG'])
    head_style(fu, 1, 7)
    for r in range(2, 202):
        fu[f'E{r}'] = f'=IF(OR(C{r}="",D{r}=""),"",C{r}*D{r})'
        fu[f'F{r}'] = f'=IF(OR(B{r}="",B{r - 1}="",ROW()=2),"",B{r}-B{r - 1})' if r > 2 else ''
        fu[f'G{r}'] = f'=IF(OR(F{r}="",C{r}="",C{r}=0),"",F{r}/C{r})' if r > 2 else ''
        fu[f'A{r}'].number_format = 'mm/dd/yyyy'; fu[f'D{r}'].number_format = '$0.000'; fu[f'E{r}'].number_format = '$#,##0.00'
        fu[f'G{r}'].number_format = '0.0'
    fu.column_dimensions['I'].width = 14
    fu['I1'] = 'Average MPG'; fu['I1'].font = Font(bold=True); fu['J1'] = '=IFERROR(AVERAGE(G3:G201),"")'; fu['J1'].number_format = '0.0'
    for col, w in zip('ABCDEFG', [12, 12, 10, 16, 12, 20, 8]):
        fu.column_dimensions[col].width = w
    print_setup(ws, 2, landscape_page=True); print_setup(sc, 1, landscape_page=True); print_setup(fu, 1, landscape_page=True)
    save_calculated(wb, XL / 'car-maintenance-log.xlsx')


# ---------- sinking funds ----------

SF_EXAMPLE = [('Car insurance (6-month)', 720, 'Aug 2027', 7), ('Holiday gifts', 600, 'Dec 2027', 11), ('Car repairs', 1200, 'Ongoing', 12),
              ('Annual subscriptions', 240, 'Sep 2027', 8), ('Back to school', 350, 'Aug 2027', 7), ('Vacation', 1500, 'Jul 2027', 6),
              ('Pet vet visit', 300, 'Jun 2027', 5), ('Property tax top-up', 480, 'Nov 2027', 10)]


def sf_planner(c, filled):
    header(c, 'Sinking Funds Planner' + (' \u2014 example' if filled else ''),
           'Monthly amount = (target \u2212 already saved) \u00f7 months left until it is due.', color=TEAL)
    cols = [('Fund', 150), ('Target', 60), ('Due', 70), ('Saved now', 64), ('Months left', 64), ('Monthly', 60), ('Account', W - 72 - 468)]
    data = None
    if filled:
        data = []
        for name, tgt, due, months in SF_EXAMPLE:
            data.append([name, f'${tgt:,}', due, '$0', str(months), f'${tgt / months:,.2f}'])
    y = table(c, 36, H - 92, cols, 14, row_h=30, data=data)
    if filled:
        tot = sum(round(t / m, 2) for _, t, _, m in SF_EXAMPLE)
        text(c, 36, y - 22, f'Total to set aside each month: ${tot:,.2f} (planned from January 2027).', 10, 'NXBold', TEAL)
    else:
        text(c, 36, y - 22, 'Total to set aside each month: $__________', 10, 'NXBold', TEAL)
    foot(c)


def sf_bars(c):
    header(c, 'Sinking Funds Tracker', 'Each bar has 10 boxes. One box = 10% of the target. Color as you save.', color=TEAL)
    bw, bh = (W - 72 - 14) / 2, (H - 92 - 40 - 5 * 12) / 6
    for i in range(12):
        col, row = i % 2, i // 2
        x, y = 36 + col * (bw + 14), H - 90 - (row + 1) * bh - row * 12
        box(c, x, y, bw, bh, '', white)
        text(c, x + 8, y + bh - 16, 'Fund:', 8, 'NXBold', TEAL); c.setStrokeColor(LINE); c.line(x + 40, y + bh - 18, x + bw - 90, y + bh - 18)
        text(c, x + bw - 84, y + bh - 16, 'Goal $', 8, 'NXBold', TEAL); c.line(x + bw - 52, y + bh - 18, x + bw - 8, y + bh - 18)
        sw = (bw - 16) / 10
        for k in range(10):
            c.setStrokeColor(TEAL); c.rect(x + 8 + k * sw, y + 26, sw - 3, bh - 56, fill=0, stroke=1)
            ctext(c, x + 8 + k * sw + (sw - 3) / 2, y + 14, f'{(k + 1) * 10}%', 6.5, 'NX', MUTED)
    foot(c)


def build_sinking():
    c = new(OUT / 'sinking-funds-tracker.pdf', 'Free printable sinking funds tracker')
    sf_planner(c, False); c.showPage(); sf_bars(c); c.showPage()
    cols = [('Date', 60), ('Fund', 150), ('Added', 70), ('Spent', 70), ('Balance', 70), ('Note', W - 72 - 420)]
    header(c, 'Sinking Funds Balance Log', 'One line per deposit or withdrawal. Balance = last balance + added \u2212 spent.', color=TEAL)
    table(c, 36, H - 92, cols, 23, row_h=26); foot(c); c.showPage()
    sf_planner(c, True); c.save()
    wb = Workbook(); ws = wb.active; ws.title = 'Funds'
    ws.append(['Sinking funds tracker (free from nexalyplanner.com)']); ws['A1'].font = Font(bold=True, size=13)
    ws.append(['Today', '=TODAY()']); ws['B2'].number_format = 'mm/dd/yyyy'
    ws.append(['Fund', 'Target', 'Due date', 'Saved so far', 'Months left', 'Save per month', 'Progress'])
    head_style(ws, 3, 7)
    rows = [('Car insurance (6-month)', 720, dt.date(2027, 8, 1)), ('Holiday gifts', 600, dt.date(2027, 12, 1)),
            ('Annual subscriptions', 240, dt.date(2027, 9, 1)), ('Vacation', 1500, dt.date(2027, 7, 1))]
    for i in range(4, 24):
        if i - 4 < len(rows):
            n, t, d = rows[i - 4]; ws.cell(row=i, column=1, value=n); ws.cell(row=i, column=2, value=t)
            ws.cell(row=i, column=3, value=d)
        ws.cell(row=i, column=4, value=f'=IF(A{i}="","",SUMIF(Log!$B$2:$B$500,A{i},Log!$C$2:$C$500)'
                                       f'-SUMIF(Log!$B$2:$B$500,A{i},Log!$D$2:$D$500))')
        # DATEDIF fails when the due date has passed, so a past date counts as 1 month
        ws.cell(row=i, column=5, value=f'=IF(C{i}="","",IF(C{i}<=$B$2,1,MAX(1,DATEDIF($B$2,C{i},"m"))))')
        ws.cell(row=i, column=6, value=f'=IF(OR(B{i}="",E{i}=""),"",MAX(0,(B{i}-N(D{i}))/E{i}))')
        ws.cell(row=i, column=7, value=f'=IF(OR(B{i}="",B{i}=0),"",MAX(0,MIN(1,N(D{i})/B{i})))')
        ws.cell(row=i, column=2).number_format = '$#,##0.00'; ws.cell(row=i, column=4).number_format = '$#,##0.00'
        ws.cell(row=i, column=6).number_format = '$#,##0.00'; ws.cell(row=i, column=7).number_format = '0%'
        ws.cell(row=i, column=3).number_format = 'mm/dd/yyyy'
    ws['E25'] = 'Monthly total'; ws['E25'].font = Font(bold=True); ws['F25'] = '=SUM(F4:F23)'; ws['F25'].number_format = '$#,##0.00'
    ws['A27'] = 'Saved so far comes from the Log sheet. Already have money saved? Add it in the Log as the first deposit for that fund.'
    for col, w in zip('ABCDEFG', [28, 12, 14, 14, 12, 16, 10]):
        ws.column_dimensions[col].width = w
    from openpyxl.formatting.rule import DataBarRule
    ws.conditional_formatting.add('G4:G23', DataBarRule(start_type='num', start_value=0, end_type='num', end_value=1, color='176D66'))
    lg = wb.create_sheet('Log')
    lg.append(['Date', 'Fund', 'Added', 'Spent', 'Note']); head_style(lg, 1, 5)
    dv = DataValidation(type='list', formula1='=Funds!$A$4:$A$23', allow_blank=True); lg.add_data_validation(dv)
    dv.add('B2:B500')
    for r in range(2, 501):
        lg[f'A{r}'].number_format = 'mm/dd/yyyy'; lg[f'C{r}'].number_format = '$#,##0.00'; lg[f'D{r}'].number_format = '$#,##0.00'
    for col, w in zip('ABCDE', [12, 28, 12, 12, 30]):
        lg.column_dimensions[col].width = w
    print_setup(ws, 3); print_setup(lg, 1)
    save_calculated(wb, XL / 'sinking-funds-tracker.xlsx')


# ---------- yard sale ----------

YARD_PRICES = [
    ('Adult clothing (tops, jeans)', '$1\u2013$4', 'Name brands, like new: up to $8'),
    ('Kids clothing', '$0.50\u2013$2', 'Bag deal at the end: $5 a bag'),
    ('Coats and jackets', '$5\u2013$15', 'Winter coats sell best in fall'),
    ('Shoes', '$2\u2013$8', 'Clean them first'),
    ('Books (paperback / hardcover)', '$0.50 / $1\u2013$2', 'Box deal: 5 for $2'),
    ('DVDs, CDs, video games', '$1\u2013$2 / $1 / $3\u2013$15', 'Check games online first'),
    ('Toys and puzzles', '$1\u2013$5', 'Bag small pieces; test batteries'),
    ('Kitchenware and dishes', '$0.50\u2013$3', 'Sets: price as a bundle'),
    ('Small appliances', '$5\u2013$15', 'Have an outlet to show they work'),
    ('Furniture', '$10\u2013$75', 'Solid wood: higher; check listings'),
    ('Tools', '$2\u2013$20', 'Power tools: show they run'),
    ('Home decor, frames, candles', '$0.50\u2013$5', 'Group by color on one table'),
    ('Baby gear', '$5\u2013$25', 'Check recalls; no car seats'),
    ('Sports and outdoor gear', '$3\u2013$25', 'Bikes: $15\u2013$60'),
    ('Jewelry (costume)', '$0.50\u2013$3', 'Real gold/silver: get it appraised'),
]


def build_yard():
    c = new(OUT / 'yard-sale-price-guide.pdf', 'Free printable yard sale price guide')
    header(c, 'Yard Sale Price Guide', 'Starting points for a typical US yard sale. Adjust for your area, condition and brand.')
    cols = [('Item', 190), ('Typical price', 110), ('Tip', W - 72 - 300)]
    y = table(c, 36, H - 92, cols, len(YARD_PRICES), row_h=26, data=[list(r) for r in YARD_PRICES], fill_color=NAVY)
    box(c, 36, 40, W - 72, y - 56, 'Rules of thumb')
    rules = ['Most used items sell for about 10% to 30% of what they cost new.',
             'Price everything before the sale. Unpriced items get skipped.',
             'Round to quarters and whole dollars so change is easy.',
             'After lunch, mark things half price. In the last hour, fill-a-bag deals.',
             'Keep $50 in small bills and coins: ones, fives and quarters.']
    yy = y - 46
    for r in rules:
        text(c, 48, yy, '\u2022 ' + r, 9.2); yy -= 15
    foot(c); c.showPage()
    header(c, 'Price Signs', 'Cut out and tape to tables or boxes. Everything on this table is\u2026')
    signs = ['25\u00a2', '50\u00a2', '$1', '$2', '$5', '$10', 'FREE', '1/2 OFF']
    sw, sh = (W - 72 - 14) / 2, (H - 92 - 40 - 3 * 14) / 4
    for i, s in enumerate(signs):
        col, row = i % 2, i // 2
        x, y = 36 + col * (sw + 14), H - 90 - (row + 1) * sh - row * 14
        c.setDash(4, 3); c.setStrokeColor(MUTED); c.rect(x, y, sw, sh, fill=0, stroke=1); c.setDash()
        ctext(c, x + sw / 2, y + sh - 26, 'EVERYTHING ON THIS TABLE', 10, 'NXBold', TEAL)
        ctext(c, x + sw / 2, y + sh / 2 - 30, s, 56 if len(s) < 5 else 40, 'NXSerif', TERRA if s in ('FREE', '1/2 OFF') else NAVY)
    foot(c); c.save()


# ---------- adult chore chart ----------

CHORES = {
    'Daily': ['Dishes / load dishwasher', 'Wipe kitchen counters', 'Make bed', '10-minute tidy', 'Feed pets'],
    'Weekly': ['Laundry (wash, dry, fold)', 'Vacuum / sweep floors', 'Clean bathroom', 'Change bed sheets', 'Take out trash and recycling',
               'Grocery shop', 'Wipe kitchen appliances', 'Mop floors'],
    'Monthly': ['Clean fridge, toss old food', 'Dust blinds and vents', 'Wash bath mats and towels deep', 'Clean microwave and oven',
                'Check smoke alarms', 'Wipe light switches and handles'],
    'Seasonal': ['Change HVAC filter', 'Wash windows', 'Flip / rotate mattress', 'Clean gutters', 'Declutter closets'],
}
SPLIT_EXAMPLE = [('Dishes / load dishwasher', 140, 'Alex'), ('Cooking (weeknights)', 210, 'Sam'), ('Laundry', 120, 'Alex'),
                 ('Clean bathroom', 40, 'Sam'), ('Vacuum and mop', 45, 'Alex'), ('Grocery shop + plan', 75, 'Sam'),
                 ('Trash and recycling', 15, 'Sam'), ('Bills and admin', 40, 'Alex'), ('Change sheets', 20, 'Sam'),
                 ('Pet care', 70, 'Alex')]


def chore_weekly(c, filled=False):
    W2, H2 = landscape(letter); c.setPageSize((W2, H2))
    header(c, 'Weekly Chore Chart for Adults' + (' \u2014 example' if filled else ''),
           'Write who does each chore. Tick the day it is done. Review on Sunday.', W2, H2)
    days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
    cols = [('Chore', 200), ('Who', 80)] + [(d, 46) for d in days] + [('Mins', W2 - 60 - 280 - 322)]
    rows = 16
    data = None
    if filled:
        data = [[n, who, '', '', '', '', '', '', '', ''] for n, _, who in SPLIT_EXAMPLE]
    y = table(c, 30, H2 - 88, cols, rows, row_h=24, data=data)
    if filled:
        ticks = {0: range(7), 1: [0, 1, 2, 3, 4], 2: [2, 6], 3: [5], 4: [5], 5: [6], 6: [1, 4], 7: [6], 8: [5], 9: range(7)}
        for r, ds in ticks.items():
            for d in ds:
                checkbox(c, 30 + 280 + 46 * d + 19, H2 - 88 - 24 * (r + 2) + 8, 8, True)
        for r, (_, m, _) in enumerate(SPLIT_EXAMPLE):
            text(c, 30 + 280 + 322 + 6, H2 - 88 - 24 * (r + 2) + 8, str(m), 8, 'NX', TERRA)
    foot(c, W2); c.showPage(); c.setPageSize(letter)


def chore_lists(c):
    header(c, 'Adult Chore List by Frequency', 'Cross out what does not apply. Add your own at the bottom of each list.')
    x0, colw = 36, (W - 72 - 14) / 2
    pos = {'Daily': (0, H - 92), 'Weekly': (1, H - 92), 'Monthly': (0, H - 330), 'Seasonal': (1, H - 330)}
    for k, (col, top) in pos.items():
        x = x0 + col * (colw + 14)
        h = 226
        box(c, x, top - h, colw, h, k)
        y = top - 34
        for item in CHORES[k]:
            checkbox(c, x + 10, y - 2, 8); text(c, x + 24, y, item, 9); y -= 19
        while y > top - h + 12:
            checkbox(c, x + 10, y - 2, 8); c.setStrokeColor(LINE); c.line(x + 24, y - 2, x + colw - 10, y - 2); y -= 19
    box(c, 36, 40, W - 72, H - 330 - 226 - 52, 'House rules we agreed on')
    lines_in(c, 36, 40, W - 72, H - 330 - 226 - 52, 20)
    foot(c)


def chore_split(c, filled=False):
    header(c, 'Fair Chore Split' + (' \u2014 example' if filled else ''),
           'Estimate minutes per week for each chore, assign it, then compare the totals.')
    cols = [('Chore', 200), ('Minutes / week', 90), ('Person A', 90), ('Person B', 90), ('Notes', W - 72 - 470)]
    data = None
    if filled:
        data = []
        for n, m, who in SPLIT_EXAMPLE:
            data.append([n, str(m), str(m) if who == 'Alex' else '', str(m) if who == 'Sam' else ''])
    y = table(c, 36, H - 92, cols, 18, row_h=26, data=data)
    if filled:
        a = sum(m for _, m, w in SPLIT_EXAMPLE if w == 'Alex'); b = sum(m for _, m, w in SPLIT_EXAMPLE if w == 'Sam')
        text(c, 36, y - 22, f'Totals: Alex {a} min ({a / 60:.1f} h) \u00b7 Sam {b} min ({b / 60:.1f} h) per week.', 10, 'NXBold', TEAL)
    else:
        text(c, 36, y - 22, 'Totals: Person A ______ min   Person B ______ min per week', 10, 'NXBold', TEAL)
    foot(c)


def build_chores():
    c = new(OUT / 'chore-chart-for-adults.pdf', 'Free printable chore chart for adults')
    chore_weekly(c); chore_lists(c); c.showPage(); chore_split(c); c.showPage(); chore_split(c, True); c.showPage()
    chore_weekly(c, True); c.save()


if __name__ == '__main__':
    XL.mkdir(exist_ok=True)
    build_savings(); build_teacher(); build_password(); build_car(); build_sinking(); build_yard(); build_chores()
    for p in sorted(list(OUT.glob('*2027*.pdf')) + [OUT / n for n in ['password-log-printable.pdf', 'car-maintenance-log-printable.pdf',
                                                                     'sinking-funds-tracker.pdf', 'yard-sale-price-guide.pdf',
                                                                     'chore-chart-for-adults.pdf']]):
        if p.name in ('52-week-savings-challenge-2027.pdf', 'teacher-planner-2027.pdf') or '2027' not in p.name:
            print(p.name, p.stat().st_size)
