"""Build the Dec 12 2026 printables: 2027 yearly calendars (Sunday/Monday start, lined year planner,
Monday-Friday calendar), 2027 A5 planner inserts, 2027 teacher planner and an undated two-page-per-day planner.

US federal holidays reuse the statutory dates in build-2027-planner-pdfs.py (5 U.S.C. 6103).
Weekend holidays are observed under the OPM rule (Saturday -> Friday before, Sunday -> Monday after).
"""
import calendar
import importlib.util
from datetime import date, timedelta
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A5
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

pdfmetrics.registerFont(TTFont('NX', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('NXBold', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('p2027', ROOT / 'scripts/build-2027-planner-pdfs.py')
p2027 = importlib.util.module_from_spec(spec); spec.loader.exec_module(p2027)
YEAR, HOL = 2027, p2027.HOL
NAVY, TEAL, LINE, MUTED, SOFT, FAINT = (HexColor('#193d48'), HexColor('#176d66'), HexColor('#c3d4ce'),
                                         HexColor('#4c6068'), HexColor('#eef4f2'), HexColor('#e2ebe8'))
OUT = ROOT / 'assets/downloads'


def observed(d):
    if d.weekday() == 5: return d - timedelta(days=1)
    if d.weekday() == 6: return d + timedelta(days=1)
    return d


OBS = {observed(d): n for d, n in HOL.items()}
OBS[date(2027, 12, 31)] = "New Year's Day 2028 (observed)"
SHORT = {"New Year's Day": "New Year", 'Martin Luther King Jr. Day': 'MLK Day', "Washington's Birthday": "Presidents' Day",
         'Memorial Day': 'Memorial Day', 'Juneteenth': 'Juneteenth', 'Independence Day': 'July 4th', 'Labor Day': 'Labor Day',
         'Columbus Day': 'Columbus Day', 'Veterans Day': 'Veterans Day', 'Thanksgiving Day': 'Thanksgiving', 'Christmas Day': 'Christmas'}


def foot(c, w, left, right='Free printable from nexalyplanner.com', m=36, y=19, size=7):
    c.setStrokeColor(LINE); c.line(m, y + 11, w - m, y + 11)
    c.setFont('NX', size); c.setFillColor(MUTED); c.drawString(m, y, left); c.drawRightString(w - m, y, right)


def lines(c, x1, x2, ytop, ybot, gap, color=FAINT):
    c.setStrokeColor(color); y = ytop
    while y >= ybot:
        c.line(x1, y, x2, y); y -= gap


def mini(c, x0, y0, m, first, bw, cell=None, weeknums=False, title_size=11, num_size=8.5):
    cal = calendar.Calendar(firstweekday=first)
    cell = cell or bw / (8 if weeknums else 7)
    ox = x0 + (cell if weeknums else 0)
    c.setFillColor(TEAL); c.setFont('NXBold', title_size); c.drawString(x0, y0, calendar.month_name[m])
    names = 'SMTWTFS' if first == 6 else 'MTWTFSS'
    c.setFont('NXBold', num_size - 1.5); c.setFillColor(MUTED)
    if weeknums: c.drawCentredString(x0 + cell / 2, y0 - 15, 'Wk')
    for i, dn in enumerate(names): c.drawCentredString(ox + cell * i + cell / 2, y0 - 15, dn)
    for wi, week in enumerate(cal.monthdatescalendar(YEAR, m)):
        cy = y0 - 29 - wi * (cell * 0.78)
        if weeknums:
            c.setFont('NX', num_size - 2); c.setFillColor(LINE.clone(alpha=1) if False else MUTED)
            c.drawCentredString(x0 + cell / 2, cy, str(week[0].isocalendar()[1]))
        for di, d in enumerate(week):
            if d.month != m: continue
            cx = ox + cell * di + cell / 2
            if d in HOL:
                c.setFillColor(HexColor('#d6ebe5')); c.circle(cx, cy + num_size * 0.35, num_size * 0.95, stroke=0, fill=1)
            c.setFillColor(NAVY); c.setFont('NXBold' if d in HOL else 'NX', num_size); c.drawCentredString(cx, cy, str(d.day))


def hol_lines(sep=' · '):
    return [f'{d:%a %b} {d.day} {SHORT[n]}' for d, n in sorted(HOL.items())]


def yearly(path, first, weeknums=False):
    w, h = 792, 612
    c = canvas.Canvas(str(path), pagesize=(w, h))
    start = 'Sunday' if first == 6 else 'Monday'
    c.setTitle(f'{YEAR} Yearly Calendar, One Page ({start} start) | NexalyPlanner'); c.setAuthor('NexalyPlanner')
    c.setFillColor(NAVY); c.setFont('NXBold', 30); c.drawString(36, h - 56, f'{YEAR} Calendar')
    c.setFont('NX', 9); c.setFillColor(MUTED)
    c.drawRightString(w - 36, h - 44, f'{start}-start · US federal holidays shaded (statutory date)')
    if weeknums: c.drawRightString(w - 36, h - 56, 'Wk = ISO 8601 week number (weeks start Monday; week 1 contains Jan 4)')
    bw, gapx = (w - 72 - 3 * 18) / 4, 18
    for m in range(1, 13):
        col, row = (m - 1) % 4, (m - 1) // 4
        mini(c, 36 + col * (bw + gapx), h - 84 - row * 142, m, first, bw, weeknums=weeknums)
    c.setFont('NXBold', 8); c.setFillColor(TEAL); c.drawString(36, 98, f'US federal holidays {YEAR}')
    c.setFont('NX', 7.4); c.setFillColor(NAVY)
    items = hol_lines()
    for r in range(3): c.drawString(36, 86 - r * 10.5, '   ·   '.join(items[r * 4:r * 4 + 4]))
    c.setFillColor(MUTED); c.setFont('NX', 7)
    c.drawString(36, 46, 'Observed (OPM rule): Juneteenth Fri Jun 18 · Independence Day Mon Jul 5 · Christmas Fri Dec 24 · New Year 2028 Fri Dec 31')
    foot(c, w, f'{YEAR} one-page yearly calendar · {start} start · 365 days, not a leap year', y=14)
    c.showPage(); c.save()


def year_planner_lined(path):
    """Linear 12-column year planner: one ruled line per date."""
    w, h = 792, 612
    c = canvas.Canvas(str(path), pagesize=(w, h))
    c.setTitle(f'{YEAR} Year Planner with Lines | NexalyPlanner'); c.setAuthor('NexalyPlanner')
    c.setFillColor(NAVY); c.setFont('NXBold', 20); c.drawString(30, h - 40, f'{YEAR} year planner with lines')
    c.setFont('NX', 8); c.setFillColor(MUTED)
    c.drawRightString(w - 30, h - 38, 'One ruled line per day · weekends shaded · US federal holidays in bold teal')
    top, rh, x0 = h - 62, 16.3, 30
    cw = (w - 60 - 18) / 12
    c.setFont('NXBold', 8.5)
    for m in range(12):
        x = x0 + 18 + m * cw
        c.setFillColor(NAVY); c.rect(x, top - 14, cw, 14, stroke=0, fill=1)
        c.setFillColor(HexColor('#ffffff')); c.drawCentredString(x + cw / 2, top - 10, calendar.month_name[m + 1][:3].upper())
    for d in range(1, 32):
        y = top - 14 - d * rh
        c.setFillColor(MUTED); c.setFont('NXBold', 7); c.drawRightString(x0 + 14, y + 5, str(d))
        for m in range(12):
            x = x0 + 18 + m * cw
            if d > calendar.monthrange(YEAR, m + 1)[1]:
                c.setFillColor(HexColor('#f4f6f6')); c.rect(x, y, cw, rh, stroke=0, fill=1); continue
            day = date(YEAR, m + 1, d)
            if day.weekday() >= 5:
                c.setFillColor(SOFT); c.rect(x, y, cw, rh, stroke=0, fill=1)
            c.setStrokeColor(LINE); c.rect(x, y, cw, rh, stroke=1, fill=0)
            hol = day in HOL
            c.setFillColor(TEAL if hol else MUTED); c.setFont('NXBold' if hol else 'NX', 5.6)
            c.drawString(x + 2, y + rh - 7, 'SMTWTFS'[(day.weekday() + 1) % 7])
            if hol:
                c.setFont('NXBold', 5); c.drawString(x + 9, y + rh - 7, SHORT[HOL[day]][:15])
    foot(c, w, f'{YEAR} lined year planner · 1 page · print landscape, Fit to page', m=30, y=12)
    c.showPage(); c.save()


def weekdays_calendar(path):
    """Monday-Friday monthly calendar, 12 landscape pages with ruled day boxes."""
    w, h = 792, 612
    c = canvas.Canvas(str(path), pagesize=(w, h))
    c.setTitle(f'{YEAR} Monday to Friday Calendar | NexalyPlanner'); c.setAuthor('NexalyPlanner')
    for m in range(1, 13):
        weeks = [wk for wk in calendar.Calendar(0).monthdatescalendar(YEAR, m) if any(d.month == m for d in wk[:5])]
        c.setFillColor(NAVY); c.setFont('NXBold', 24); c.drawString(36, h - 52, f'{calendar.month_name[m]} {YEAR}')
        wd = sum(1 for d in range(1, calendar.monthrange(YEAR, m)[1] + 1) if date(YEAR, m, d).weekday() < 5)
        hol_wd = sum(1 for d in OBS if d.year == YEAR and d.month == m and d.weekday() < 5)
        c.setFont('NX', 9); c.setFillColor(MUTED)
        c.drawRightString(w - 36, h - 44, f'{wd} weekdays · {hol_wd} federal holiday weekday(s) observed · {wd - hol_wd} working days')
        c.drawRightString(w - 36, h - 56, 'Weekends are listed in the side column')
        gx, top, gw = 36, h - 70, w - 72 - 150
        cw = gw / 5; rh = (top - 52 - 18) / len(weeks)
        c.setFillColor(SOFT); c.rect(gx, top - 18, gw, 18, stroke=0, fill=1)
        c.setFillColor(TEAL); c.setFont('NXBold', 9)
        for i, dn in enumerate(['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']):
            c.drawCentredString(gx + cw * i + cw / 2, top - 13, dn)
        for wi, wk in enumerate(weeks):
            y = top - 18 - (wi + 1) * rh
            for di, d in enumerate(wk[:5]):
                x = gx + di * cw
                c.setStrokeColor(LINE); c.rect(x, y, cw, rh, stroke=1, fill=0)
                if d.month != m: continue
                c.setFillColor(NAVY); c.setFont('NXBold', 10); c.drawString(x + 5, y + rh - 13, str(d.day))
                label = HOL.get(d) or OBS.get(d)
                if label:
                    txt = SHORT.get(label, label) + ('' if d in HOL else ' (obs.)')
                    if label.startswith("New Year's Day 2028"): txt = 'New Year 2028 (obs.)'
                    c.setFillColor(TEAL); c.setFont('NXBold', 6.5); c.drawString(x + 22, y + rh - 12, txt[:28])
                lines(c, x + 5, x + cw - 5, y + rh - 26, y + 6, 13)
            # weekend column
            sx = gx + gw + 12
            sat, sun = wk[5], wk[6]
            c.setStrokeColor(LINE); c.rect(sx, y, 138, rh, stroke=1, fill=0)
            c.setFillColor(MUTED); c.setFont('NX', 7.5)
            txt = []
            for d in (sat, sun):
                if d.month == m:
                    t = f'{d:%a} {d.day}'
                    if d in HOL: t += f' · {SHORT[HOL[d]]}'
                    txt.append(t)
            for k, t in enumerate(txt): c.drawString(sx + 5, y + rh - 12 - k * 10, t)
            lines(c, sx + 5, sx + 133, y + rh - 34, y + 6, 13)
        c.setFillColor(TEAL); c.setFont('NXBold', 9); c.drawString(gx + gw + 12, top - 13, 'Weekend')
        foot(c, w, f'{YEAR} Monday–Friday calendar · page {m} of 12 · holidays: statutory date, "(obs.)" = OPM observed day')
        c.showPage()
    c.save()


# ---------- A5 inserts ----------
def a5_inserts(path):
    w, h = A5  # 419.5 x 595.3 pt = 148 x 210 mm
    c = canvas.Canvas(str(path), pagesize=A5)
    c.setTitle(f'{YEAR} A5 Planner Inserts | NexalyPlanner'); c.setAuthor('NexalyPlanner')
    ml, mr = 34, 22  # wider inside margin for 6-ring / disc punching on odd pages
    page = [0]

    def margins():
        page[0] += 1
        return (ml, mr) if page[0] % 2 else (mr, ml)

    def f(label):
        l, r = (ml, mr) if page[0] % 2 else (mr, ml)
        c.setStrokeColor(LINE); c.line(l, 24, w - r, 24)
        c.setFont('NX', 5.8); c.setFillColor(MUTED); c.drawString(l, 15, label); c.drawRightString(w - r, 15, 'nexalyplanner.com · A5 148×210 mm')
        c.showPage()

    # cover
    l, r = margins()
    c.setFillColor(NAVY); c.rect(0, 0, w, h, stroke=0, fill=1)
    c.setFillColor(HexColor('#ffffff')); c.setFont('NXBold', 40); c.drawString(l + 6, h - 150, str(YEAR))
    c.setFont('NX', 14); c.drawString(l + 6, h - 175, 'A5 planner inserts')
    c.setFont('NX', 9); c.setFillColor(HexColor('#cfe3dd'))
    for i, t in enumerate(['Year at a glance', '12 month-on-one-page calendars', '53 week-on-one-page layouts (Monday start)',
                           'Goals, habit tracker, notes and contacts', 'Inside margin widened for 6-ring and disc punching']):
        c.drawString(l + 6, h - 215 - i * 15, '•  ' + t)
    c.drawString(l + 6, 60, 'Print at 100% (Actual size) on A5 paper,')
    c.drawString(l + 6, 47, 'or 2 per sheet on A4 and cut in half.')
    c.showPage()
    # year at a glance
    l, r = margins()
    c.setFillColor(NAVY); c.setFont('NXBold', 16); c.drawString(l, h - 40, f'{YEAR} at a glance')
    bw = (w - l - r - 12) / 3
    for m in range(1, 13):
        col, row = (m - 1) % 3, (m - 1) // 3
        mini(c, l + col * (bw + 6), h - 66 - row * 120, m, 0, bw, title_size=8.5, num_size=6.6)
    c.setFont('NX', 5.8); c.setFillColor(MUTED)
    items = hol_lines()
    for r_ in range(4): c.drawString(l, 64 - r_ * 8.5, ' · '.join(items[r_ * 3:r_ * 3 + 3]))
    f(f'{YEAR} year at a glance · Monday start · US federal holidays shaded')
    # goals page
    l, r = margins()
    c.setFillColor(NAVY); c.setFont('NXBold', 16); c.drawString(l, h - 40, f'{YEAR} goals')
    y = h - 66
    for label in ['Goal 1', 'Goal 2', 'Goal 3']:
        c.setFillColor(TEAL); c.setFont('NXBold', 8.5); c.drawString(l, y, label + ' · finish line (measurable):')
        lines(c, l, w - r, y - 16, y - 70, 18, LINE)
        c.setFillColor(MUTED); c.setFont('NX', 6.8); c.drawString(l, y - 84, 'First action:                                       Review date:')
        y -= 150
    f('Goals · write the result, the number and the date')
    # monthly
    for m in range(1, 13):
        l, r = margins()
        weeks = calendar.Calendar(0).monthdatescalendar(YEAR, m)
        c.setFillColor(NAVY); c.setFont('NXBold', 17); c.drawString(l, h - 42, calendar.month_name[m])
        c.setFont('NX', 9); c.setFillColor(MUTED); c.drawRightString(w - r, h - 40, str(YEAR))
        gw = w - l - r; cw = gw / 7; top = h - 56; rh = 300 / len(weeks)
        c.setFillColor(SOFT); c.rect(l, top - 12, gw, 12, stroke=0, fill=1)
        c.setFillColor(TEAL); c.setFont('NXBold', 6.5)
        for i, dn in enumerate(['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN']): c.drawCentredString(l + cw * i + cw / 2, top - 9, dn)
        for wi, wk in enumerate(weeks):
            for di, d in enumerate(wk):
                x, y = l + di * cw, top - 12 - (wi + 1) * rh
                c.setStrokeColor(LINE); c.rect(x, y, cw, rh, stroke=1, fill=0)
                if d.month != m: continue
                c.setFillColor(NAVY); c.setFont('NXBold', 7); c.drawString(x + 3, y + rh - 9, str(d.day))
                if d in HOL:
                    c.setFillColor(TEAL); c.setFont('NX', 4.6)
                    for k, word in enumerate(SHORT[HOL[d]].split()[:2]): c.drawString(x + 3, y + rh - 16 - k * 5.5, word)
        yb = top - 12 - 300 - 18
        c.setFillColor(TEAL); c.setFont('NXBold', 8); c.drawString(l, yb, 'Focus this month')
        lines(c, l, w - r, yb - 14, 34, 15, LINE)
        f(f'{calendar.month_name[m]} {YEAR} · month on one page')
    # weekly
    d0 = date(YEAR, 1, 1) - timedelta(days=date(YEAR, 1, 1).weekday())
    weeks = []
    while d0 <= date(YEAR, 12, 31): weeks.append(d0); d0 += timedelta(days=7)
    for n, s in enumerate(weeks, 1):
        l, r = margins()
        e = s + timedelta(days=6)
        c.setFillColor(NAVY); c.setFont('NXBold', 12)
        c.drawString(l, h - 38, f'{s:%b} {s.day} – {e:%b} {e.day}, {e.year}')
        c.setFont('NX', 7.5); c.setFillColor(MUTED); c.drawRightString(w - r, h - 37, f'ISO week {s.isocalendar()[1]}')
        top = h - 50; bh = (top - 34 - 58) / 7
        for i in range(7):
            d = s + timedelta(days=i)
            y = top - (i + 1) * bh
            c.setStrokeColor(LINE); c.line(l, y, w - r, y)
            c.setFillColor(TEAL); c.setFont('NXBold', 7); c.drawString(l, y + bh - 9, f'{d:%a} {d.day}'.upper())
            if d in HOL:
                c.setFont('NX', 5.8); c.drawString(l, y + bh - 17, SHORT[HOL[d]])
            elif d in OBS:
                c.setFont('NX', 5.8); c.drawString(l, y + bh - 17, 'Holiday observed')
            lines(c, l + 50, w - r, y + bh - 12, y + 4, 11)
        c.setFillColor(TEAL); c.setFont('NXBold', 7); c.drawString(l, 80, 'TOP 3 THIS WEEK')
        lines(c, l, w - r, 68, 36, 13, LINE)
        f(f'Week {n} of {len(weeks)} · week on one page · Monday start')
    # habit tracker x2, notes x4, contacts
    for _ in range(2):
        l, r = margins()
        c.setFillColor(NAVY); c.setFont('NXBold', 15); c.drawString(l, h - 40, 'Habit tracker · month: ________')
        gw = w - l - r; nw = 92; cw = (gw - nw) / 31
        c.setFont('NX', 4.6); c.setFillColor(MUTED)
        for d in range(31): c.drawCentredString(l + nw + cw * d + cw / 2, h - 62, str(d + 1))
        for k in range(14):
            y = h - 70 - (k + 1) * 30
            c.setStrokeColor(LINE); c.line(l, y, w - r, y)
            for d in range(32): c.line(l + nw + cw * d, y, l + nw + cw * d, y + 30)
        f('Habit tracker · one row per habit, tick each day')
    for _ in range(4):
        l, r = margins()
        c.setFillColor(NAVY); c.setFont('NXBold', 15); c.drawString(l, h - 40, 'Notes')
        c.setFillColor(LINE)
        x = l
        while x <= w - r:
            y = h - 56
            while y >= 34: c.circle(x, y, 0.55, stroke=0, fill=1); y -= 14.17
            x += 14.17
        f('Dot grid · 5 mm')
    l, r = margins()
    c.setFillColor(NAVY); c.setFont('NXBold', 15); c.drawString(l, h - 40, 'Contacts')
    y = h - 60
    while y > 60:
        c.setFillColor(MUTED); c.setFont('NX', 6); c.drawString(l, y - 9, 'Name'); c.drawString(l, y - 24, 'Phone / email')
        c.setStrokeColor(LINE); c.line(l + 46, y - 10, w - r, y - 10); c.line(l + 46, y - 25, w - r, y - 25)
        y -= 40
    f('Contacts')
    c.save()
    return page[0] + 1


# ---------- teacher planner ----------
def teacher(path):
    w, h = 612, 792
    c = canvas.Canvas(str(path), pagesize=(w, h))
    c.setTitle(f'{YEAR} Teacher Planner with Lesson Plans and Gradebook | NexalyPlanner'); c.setAuthor('NexalyPlanner')
    pg = [0]
    TOTAL = 24

    def f(label):
        pg[0] += 1; foot(c, w, f'{YEAR} teacher planner · {label} · page {pg[0]} of {TOTAL}'); c.showPage()

    def title(t, sub=''):
        c.setFillColor(NAVY); c.setFont('NXBold', 22); c.drawString(40, h - 58, t)
        if sub: c.setFont('NX', 9); c.setFillColor(MUTED); c.drawString(40, h - 74, sub)

    # 1 cover / teacher info
    c.setFillColor(NAVY); c.rect(0, h - 260, w, 260, stroke=0, fill=1)
    c.setFillColor(HexColor('#ffffff')); c.setFont('NXBold', 34); c.drawString(40, h - 120, f'Teacher planner {YEAR}')
    c.setFont('NX', 12); c.drawString(40, h - 146, 'Lesson plans · gradebook · calendar · class records')
    c.setFont('NX', 9); c.setFillColor(HexColor('#cfe3dd'))
    c.drawString(40, h - 170, 'Dated January–December 2027. Lesson, gradebook and record pages are undated: print as many as you need.')
    y = h - 300
    for label in ['Teacher', 'School', 'Room', 'Grade / subjects', 'School year', 'Office / front desk phone', 'Principal', 'Team / department lead']:
        c.setFillColor(MUTED); c.setFont('NX', 9); c.drawString(40, y, label)
        c.setStrokeColor(LINE); c.line(190, y - 2, w - 40, y - 2); y -= 30
    c.setFillColor(TEAL); c.setFont('NXBold', 10); c.drawString(40, y - 10, 'Contents')
    c.setFont('NX', 8.5); c.setFillColor(NAVY)
    toc = ['2  2027 year at a glance', '3  Class schedule and bell times', '4–15  Monthly calendars, January–December 2027',
           '16–17  Weekly lesson plan (5 periods × 5 days)', '18  Daily lesson plan (objective, activities, check for understanding)',
           '19–20  Gradebook (35 students × 20 assignments)', '21  Seating chart', '22  Parent contact log', '23  Substitute teacher information',
           '24  Notes']
    for i, t in enumerate(toc): c.drawString(52, y - 28 - i * 13, t)
    f('cover')
    # 2 year at a glance
    title(f'{YEAR} at a glance', 'Sunday start. Shaded dates are US federal holidays (statutory date). Add your district’s breaks and testing windows.')
    bw = (w - 80 - 30) / 3
    for m in range(1, 13):
        col, row = (m - 1) % 3, (m - 1) // 3
        mini(c, 40 + col * (bw + 15), h - 104 - row * 150, m, 6, bw)
    c.setFont('NX', 7.5); c.setFillColor(MUTED)
    items = hol_lines()
    for r_ in range(3): c.drawString(40, 92 - r_ * 11, '  ·  '.join(items[r_ * 4:r_ * 4 + 4]))
    f('year at a glance')
    # 3 schedule
    title('Class schedule and bell times')
    cols = ['Period / time', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
    gw = w - 80; cw = [92] + [(gw - 92) / 5] * 5; top = h - 100
    c.setFillColor(SOFT); c.rect(40, top - 20, gw, 20, stroke=0, fill=1)
    x = 40
    for i, t in enumerate(cols):
        c.setFillColor(TEAL); c.setFont('NXBold', 8.5); c.drawString(x + 5, top - 14, t); x += cw[i]
    for k in range(10):
        y = top - 20 - (k + 1) * 52; x = 40
        for i in range(6):
            c.setStrokeColor(LINE); c.rect(x, y, cw[i], 52, stroke=1, fill=0); x += cw[i]
        c.setFillColor(MUTED); c.setFont('NX', 7); c.drawString(45, y + 40, f'{k + 1}.'); c.drawString(45, y + 8, '__:__ – __:__')
    f('schedule')
    # 4-15 monthly
    for m in range(1, 13):
        weeks = calendar.Calendar(6).monthdatescalendar(YEAR, m)
        title(f'{calendar.month_name[m]} {YEAR}')
        gx, top, gw = 40, h - 84, w - 80; cw_ = gw / 7; rh = 420 / len(weeks)
        c.setFillColor(SOFT); c.rect(gx, top - 16, gw, 16, stroke=0, fill=1)
        c.setFillColor(TEAL); c.setFont('NXBold', 8.5)
        for i, dn in enumerate(['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']): c.drawCentredString(gx + cw_ * i + cw_ / 2, top - 12, dn)
        for wi, wk in enumerate(weeks):
            for di, d in enumerate(wk):
                x, y = gx + di * cw_, top - 16 - (wi + 1) * rh
                c.setStrokeColor(LINE); c.rect(x, y, cw_, rh, stroke=1, fill=0)
                if d.month != m: continue
                c.setFillColor(NAVY); c.setFont('NXBold', 9); c.drawString(x + 4, y + rh - 12, str(d.day))
                if d in HOL:
                    c.setFillColor(TEAL); c.setFont('NX', 6); c.drawString(x + 4, y + rh - 21, SHORT[HOL[d]])
        yb = top - 16 - 420 - 22
        half = (gw - 14) / 2
        for i, lab in enumerate(['Units and standards this month', 'Due dates, meetings, report cards']):
            c.setFillColor(TEAL); c.setFont('NXBold', 9); c.drawString(40 + i * (half + 14), yb, lab)
            lines(c, 40 + i * (half + 14), 40 + i * (half + 14) + half, yb - 18, 50, 18, LINE)
        f(f'{calendar.month_name[m]}')
    # 16-17 weekly lesson plan (landscape content on portrait: 5 days rows x periods columns)
    for part in range(2):
        title('Weekly lesson plan', 'Week of ______________   Unit / theme ______________________________   Standards ______________')
        gx, top = 40, h - 92; gw = w - 80; dw = 64
        per = 3 if part == 0 else 3
        labels = ['Period 1', 'Period 2', 'Period 3'] if part == 0 else ['Period 4', 'Period 5', 'Duties / notes']
        cw_ = (gw - dw) / per
        c.setFillColor(SOFT); c.rect(gx, top - 18, gw, 18, stroke=0, fill=1)
        for i, lab in enumerate(labels):
            c.setFillColor(TEAL); c.setFont('NXBold', 8.5); c.drawString(gx + dw + i * cw_ + 5, top - 13, lab + '  ______')
        rh = 122
        for di, dn in enumerate(['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']):
            y = top - 18 - (di + 1) * rh
            c.setStrokeColor(LINE); c.rect(gx, y, dw, rh, stroke=1, fill=0)
            c.setFillColor(NAVY); c.setFont('NXBold', 8.5); c.drawString(gx + 5, y + rh - 14, dn)
            for i in range(per):
                x = gx + dw + i * cw_
                c.setStrokeColor(LINE); c.rect(x, y, cw_, rh, stroke=1, fill=0)
                c.setFillColor(MUTED); c.setFont('NX', 6.2)
                for k, t in enumerate(['Objective', 'Activities', 'Materials', 'Homework / check']):
                    yk = y + rh - 10 - k * 29
                    c.setFillColor(MUTED); c.drawString(x + 4, yk, t)
                    c.setStrokeColor(FAINT); c.line(x + 4, yk - 13, x + cw_ - 4, yk - 13)
                    if k: c.setStrokeColor(LINE); c.line(x + 4, yk + 9, x + cw_ - 4, yk + 9)
        f(f'weekly lesson plan {part + 1} of 2')
    # 18 daily lesson plan
    title('Daily lesson plan', 'Date ____________   Class / period ____________   Unit ______________________')
    y = h - 100
    for lab, n in [('Learning objective (students will be able to…)', 3), ('Standard(s)', 1), ('Materials and prep', 2),
                   ('Warm-up / do now (5–10 min)', 2), ('Direct instruction (I do)', 3), ('Guided practice (we do)', 3),
                   ('Independent practice (you do)', 3), ('Check for understanding / exit ticket', 2), ('Differentiation and accommodations', 2),
                   ('Homework', 1), ('Reflection: what worked, what to reteach', 2)]:
        c.setFillColor(TEAL); c.setFont('NXBold', 8.5); c.drawString(40, y, lab)
        lines(c, 40, w - 40, y - 14, y - 14 - (n - 1) * 15, 15, LINE)
        y -= 22 + n * 15
    f('daily lesson plan')
    # 19-20 gradebook
    for part in range(2):
        title('Gradebook', f'Class ____________  Term ________  Students {part * 35 + 1}–{part * 35 + 35}' if False else 'Class ____________   Term ________   Grading scale ______________')
        gx, top = 30, h - 90; nw = 150; ncol = 20; gw = w - 60; cw_ = (gw - nw - 40) / ncol; rh = 16.5
        c.setFillColor(SOFT); c.rect(gx, top - 60, gw, 60, stroke=0, fill=1)
        c.setFillColor(TEAL); c.setFont('NXBold', 8); c.drawString(gx + 4, top - 52, '#  Student name')
        for i in range(ncol):
            x = gx + nw + i * cw_
            c.setStrokeColor(LINE); c.line(x, top, x, top - 60 - 35 * rh)
            c.saveState(); c.translate(x + cw_ / 2 + 2, top - 56); c.rotate(90)
            c.setFillColor(MUTED); c.setFont('NX', 5.5); c.drawString(0, 0, 'Date / pts ____'); c.restoreState()
        xa = gx + nw + ncol * cw_
        c.line(xa, top, xa, top - 60 - 35 * rh)
        c.setFillColor(TEAL); c.setFont('NXBold', 7); c.drawCentredString(xa + 20, top - 52, 'Avg %')
        for k in range(36):
            y = top - 60 - k * rh
            c.setStrokeColor(LINE); c.line(gx, y, gx + gw, y)
            if k < 35:
                c.setFillColor(MUTED); c.setFont('NX', 6.5); c.drawString(gx + 4, y - 11.5, str(part * 35 + k + 1))
        c.rect(gx, top - 60 - 35 * rh, gw, 60 + 35 * rh, stroke=1, fill=0)
        f(f'gradebook {part + 1} of 2 (students {part * 35 + 1}–{part * 35 + 35})')
    # 21 seating chart
    title('Seating chart', 'Class / period ____________   Date ____________')
    c.setFillColor(SOFT); c.rect(w / 2 - 90, h - 118, 180, 24, stroke=0, fill=1)
    c.setFillColor(TEAL); c.setFont('NXBold', 9); c.drawCentredString(w / 2, h - 110, 'Front of room / board')
    dw_, dh_ = 78, 52
    for r_ in range(6):
        for col in range(6):
            x = 40 + col * (dw_ + 13); y = h - 200 - r_ * (dh_ + 40)
            c.setStrokeColor(LINE); c.roundRect(x, y, dw_, dh_, 6, stroke=1, fill=0)
    f('seating chart')
    # 22 parent contact log
    title('Parent contact log')
    cols = [('Date', 58), ('Student', 100), ('Parent / guardian', 100), ('Method', 56), ('Reason and outcome', 158), ('Follow-up', 60)]
    top = h - 92; x = 40
    c.setFillColor(SOFT); c.rect(40, top - 18, w - 80, 18, stroke=0, fill=1)
    for t, cw_ in cols:
        c.setFillColor(TEAL); c.setFont('NXBold', 8); c.drawString(x + 4, top - 13, t); x += cw_
    for k in range(22):
        y = top - 18 - (k + 1) * 28; x = 40
        for _, cw_ in cols: c.setStrokeColor(LINE); c.rect(x, y, cw_, 28, stroke=1, fill=0); x += cw_
    f('parent contact log')
    # 23 substitute
    title('Substitute teacher information', 'Leave this page in your sub folder with the weekly lesson plan.')
    y = h - 104
    for lab, n in [('Class schedule and duty times', 3), ('Attendance: where the roster is and how to submit it', 2),
                   ('Helpful students (by period)', 2), ('Students with medical needs, allergies or accommodations (see nurse / IEP file)', 3),
                   ('Emergency and lockdown procedure, evacuation route', 3), ('Classroom routines: entry, bathroom passes, dismissal', 3),
                   ('Nearby teacher who can help (name, room)', 1), ('Where to find materials and technology logins', 2), ('Notes for the substitute', 3)]:
        c.setFillColor(TEAL); c.setFont('NXBold', 8.5); c.drawString(40, y, lab)
        lines(c, 40, w - 40, y - 15, y - 15 - (n - 1) * 16, 16, LINE)
        y -= 24 + n * 16
    f('substitute information')
    title('Notes')
    lines(c, 40, w - 40, h - 96, 56, 20, LINE)
    f('notes')
    c.save()
    assert pg[0] == TOTAL, pg[0]
    return pg[0]


# ---------- two pages per day ----------
def two_page_daily(path):
    w, h = 612, 792
    c = canvas.Canvas(str(path), pagesize=(w, h))
    c.setTitle('Two Page Per Day Planner (Undated) | NexalyPlanner'); c.setAuthor('NexalyPlanner')
    # left page: schedule + tasks
    c.setFillColor(NAVY); c.setFont('NXBold', 20); c.drawString(40, h - 54, 'Date: ____ / ____ / ________')
    c.setFont('NX', 9); c.setFillColor(MUTED); c.drawRightString(w - 40, h - 50, 'M  T  W  T  F  S  S      Page 1 of 2: plan')
    sx, sw = 40, 300
    c.setFillColor(TEAL); c.setFont('NXBold', 10); c.drawString(sx, h - 86, 'Schedule')
    top = h - 96; slot = (top - 60) / 34
    for i in range(34):
        hr = 6 + i // 2; mm = '00' if i % 2 == 0 else '30'
        y = top - (i + 1) * slot
        c.setStrokeColor(LINE if i % 2 == 0 else FAINT); c.line(sx, y + slot, sx + sw, y + slot)
        if i % 2 == 0:
            label = f'{(hr - 1) % 12 + 1}:{mm} {"am" if hr < 12 else "pm"}'
            c.setFillColor(MUTED); c.setFont('NX', 7); c.drawString(sx, y + slot - 9, label)
    c.setStrokeColor(LINE); c.line(sx, top - 34 * slot, sx + sw, top - 34 * slot)
    rx = sx + sw + 22; rw = w - 40 - rx
    y = h - 86
    for lab, n, box in [('Top 3 priorities', 3, True), ('To do', 12, True), ('Calls and messages', 5, True), ('Deadlines / due today', 3, False)]:
        c.setFillColor(TEAL); c.setFont('NXBold', 10); c.drawString(rx, y, lab)
        for k in range(n):
            yy = y - 20 - k * 19
            c.setStrokeColor(LINE); c.line(rx + (14 if box else 0), yy, rx + rw, yy)
            if box: c.rect(rx, yy + 1, 8, 8, stroke=1, fill=0)
        y -= 36 + n * 19
    foot(c, w, 'Two page per day planner · page 1 (plan) · print double-sided, flip on long edge', m=40)
    c.showPage()
    # right page: notes / reflection
    c.setFillColor(NAVY); c.setFont('NXBold', 20); c.drawString(40, h - 54, 'Notes and reflection')
    c.setFont('NX', 9); c.setFillColor(MUTED); c.drawRightString(w - 40, h - 50, 'Page 2 of 2: notes')
    c.setFillColor(TEAL); c.setFont('NXBold', 10); c.drawString(40, h - 86, 'Notes')
    lines(c, 40, w - 40, h - 104, 330, 19, LINE)
    half = (w - 80 - 18) / 2
    y0 = 300
    for i, (lab, n) in enumerate([('Meals', 4), ('Expenses today', 4)]):
        x = 40 + i * (half + 18)
        c.setFillColor(TEAL); c.setFont('NXBold', 10); c.drawString(x, y0, lab)
        lines(c, x, x + half, y0 - 18, y0 - 18 - (n - 1) * 19, 19, LINE)
    c.setFillColor(TEAL); c.setFont('NXBold', 10); c.drawString(40, 190, 'Water')
    for k in range(8): c.circle(100 + k * 22, 194, 7, stroke=1, fill=0)
    c.drawString(300, 190, 'Mood  1  2  3  4  5')
    c.drawString(40, 160, 'Done today / grateful for')
    lines(c, 40, w - 40, 142, 104, 19, LINE)
    c.drawString(40, 86, 'Move to tomorrow')
    lines(c, 160, w - 40, 86, 60, 19, LINE)
    foot(c, w, 'Two page per day planner · page 2 (notes) · undated: write the date and reuse every day', m=40)
    c.showPage(); c.save()


if __name__ == '__main__':
    yearly(OUT / f'{YEAR}-yearly-calendar.pdf', 6)
    yearly(OUT / f'{YEAR}-yearly-calendar-monday-start.pdf', 0, weeknums=True)
    year_planner_lined(OUT / f'{YEAR}-year-planner-with-lines.pdf')
    weekdays_calendar(OUT / f'{YEAR}-monday-to-friday-calendar.pdf')
    n = a5_inserts(OUT / f'{YEAR}-a5-planner-inserts.pdf')
    t = teacher(OUT / f'{YEAR}-teacher-planner.pdf')
    two_page_daily(OUT / 'two-page-per-day-planner.pdf')
    print('A5 pages', n, 'teacher pages', t, 'observed', sorted((d.isoformat(), k) for d, k in OBS.items()))
