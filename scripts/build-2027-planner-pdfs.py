"""Build the free dated 2027 monthly (US Letter portrait) and weekly (US Letter landscape) planner PDFs.

US federal holiday labels use the statutory date rules (5 U.S.C. 6103). When a holiday falls on a
weekend the observed day differs; the PDF says so instead of guessing employer-specific schedules.
"""
import calendar
from datetime import date, timedelta
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

pdfmetrics.registerFont(TTFont('NX', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('NXBold', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
ROOT = Path(__file__).resolve().parents[1]
YEAR = 2027
NAVY, TEAL, LINE, MUTED, SOFT = HexColor('#193d48'), HexColor('#176d66'), HexColor('#c3d4ce'), HexColor('#4c6068'), HexColor('#eef4f2')


def nth_weekday(year, month, weekday, n):
    days = [d for d in calendar.Calendar().itermonthdates(year, month) if d.month == month and d.weekday() == weekday]
    return days[n] if n >= 0 else days[n]


def holidays(year):
    return {
        date(year, 1, 1): "New Year's Day",
        nth_weekday(year, 1, 0, 2): 'Martin Luther King Jr. Day',
        nth_weekday(year, 2, 0, 2): "Washington's Birthday",
        nth_weekday(year, 5, 0, -1): 'Memorial Day',
        date(year, 6, 19): 'Juneteenth',
        date(year, 7, 4): 'Independence Day',
        nth_weekday(year, 9, 0, 0): 'Labor Day',
        nth_weekday(year, 10, 0, 1): 'Columbus Day',
        date(year, 11, 11): 'Veterans Day',
        nth_weekday(year, 11, 3, 3): 'Thanksgiving Day',
        date(year, 12, 25): 'Christmas Day',
    }


HOL = holidays(YEAR)


def footer(c, w, text, monday=False):
    c.setStrokeColor(LINE); c.line(40, 34, w - 40, 34)
    c.setFont('NX', 7.5); c.setFillColor(MUTED)
    c.drawString(40, 22, text)
    first = 'Monday-first' if monday else 'Sunday-first'
    c.drawRightString(w - 40, 22, f'Free printable from nexalyplanner.com · {first} · US federal holidays labeled')


def monthly(path, monday=False):
    w, h = 612, 792
    c = canvas.Canvas(str(path), pagesize=(w, h))
    c.setTitle(f'Free {YEAR} Monthly Planner | NexalyPlanner'); c.setAuthor('NexalyPlanner')
    # Year at a glance
    c.setFillColor(NAVY); c.setFont('NXBold', 24); c.drawString(40, h - 62, f'{YEAR} year at a glance')
    c.setFont('NX', 9.5); c.setFillColor(MUTED)
    c.drawString(40, h - 80, ('Monday-first' if monday else 'Sunday-first') + ' calendars. Shaded dates are US federal holidays (statutory date; the observed day can differ).')
    cal = calendar.Calendar(firstweekday=0 if monday else 6)
    bw, bh = 166, 150
    for m in range(1, 13):
        col, row = (m - 1) % 3, (m - 1) // 3
        x0, y0 = 40 + col * (bw + 10), h - 108 - row * (bh + 6)
        c.setFillColor(TEAL); c.setFont('NXBold', 10.5); c.drawString(x0, y0, calendar.month_name[m])
        c.setFont('NX', 7); c.setFillColor(MUTED)
        for i, dn in enumerate('MTWTFSS' if monday else 'SMTWTFS'):
            c.drawCentredString(x0 + 11 + i * 23, y0 - 14, dn)
        for wi, week in enumerate(cal.monthdatescalendar(YEAR, m)):
            for di, d in enumerate(week):
                if d.month != m: continue
                cx, cy = x0 + 11 + di * 23, y0 - 28 - wi * 15
                if d in HOL:
                    c.setFillColor(SOFT); c.circle(cx, cy + 3, 7.5, stroke=0, fill=1)
                c.setFillColor(NAVY); c.setFont('NX', 8); c.drawCentredString(cx, cy, str(d.day))
    c.setFont('NX', 8); c.setFillColor(MUTED)
    y = 70
    c.drawString(40, y + 13, 'US federal holidays in ' + str(YEAR) + ' (statutory dates):')
    items = [f'{d:%b} {d.day} {n}' for d, n in sorted(HOL.items())]
    for r in range(3): c.drawString(40, y - r * 11, ' · '.join(items[r * 4:r * 4 + 4]))
    footer(c, w, f'{YEAR} monthly planner · page 1 of 13', monday)
    c.showPage()
    for m in range(1, 13):
        c.setFillColor(NAVY); c.setFont('NXBold', 26); c.drawString(40, h - 64, f'{calendar.month_name[m]} {YEAR}')
        c.setFont('NX', 9); c.setFillColor(MUTED); c.drawRightString(w - 40, h - 60, 'Priorities · deadlines · notes')
        weeks = cal.monthdatescalendar(YEAR, m)
        gx, gy, cw = 40, h - 92, (w - 80) / 7
        rh = 330 / len(weeks) if len(weeks) > 5 else 66
        c.setFillColor(SOFT); c.rect(gx, gy - 16, w - 80, 16, stroke=0, fill=1)
        c.setFillColor(TEAL); c.setFont('NXBold', 8.5)
        days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'] if monday else ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']
        for i, dn in enumerate(days):
            c.drawCentredString(gx + cw * i + cw / 2, gy - 12, dn)
        top = gy - 16
        c.setStrokeColor(LINE)
        for wi, week in enumerate(weeks):
            for di, d in enumerate(week):
                x, y = gx + di * cw, top - (wi + 1) * rh
                c.rect(x, y, cw, rh, stroke=1, fill=0)
                if d.month != m: continue
                c.setFillColor(NAVY); c.setFont('NXBold', 9); c.drawString(x + 4, y + rh - 11, str(d.day))
                if d in HOL:
                    c.setFillColor(TEAL); c.setFont('NX', 5.6)
                    words, line, rows = HOL[d].split(), '', []
                    for word in words:
                        if pdfmetrics.stringWidth((line + ' ' + word).strip(), 'NX', 5.6) > cw - 8:
                            rows.append(line); line = word
                        else:
                            line = (line + ' ' + word).strip()
                    rows.append(line)
                    for r, text in enumerate(rows):
                        c.drawString(x + 4, y + rh - 20 - r * 7, text)
        bottom = top - len(weeks) * rh - 18
        bw2 = (w - 90) / 2
        for i, label in enumerate(['Top 3 priorities this month', 'Deadlines and appointments to confirm']):
            x = 40 + i * (bw2 + 10)
            c.setFillColor(TEAL); c.setFont('NXBold', 9.5); c.drawString(x, bottom, label)
            c.setStrokeColor(LINE)
            for k in range(6): c.line(x, bottom - 18 - k * 19, x + bw2, bottom - 18 - k * 19)
        nb = bottom - 150
        c.setFillColor(TEAL); c.setFont('NXBold', 9.5); c.drawString(40, nb, 'Notes and carry-forward')
        k = 0
        while nb - 18 - k * 19 > 48:
            c.line(40, nb - 18 - k * 19, w - 40, nb - 18 - k * 19); k += 1
        footer(c, w, f'{calendar.month_name[m]} {YEAR} · page {m + 1} of 13', monday)
        c.showPage()
    c.save()


def weekly(path, monday=False):
    w, h = 792, 612
    c = canvas.Canvas(str(path), pagesize=(w, h))
    c.setTitle(f'Free {YEAR} Weekly Planner | NexalyPlanner'); c.setAuthor('NexalyPlanner')
    first = date(YEAR, 1, 1)
    start = first - timedelta(days=first.weekday() if monday else (first.weekday() + 1) % 7)
    weeks = []
    d = start
    while d <= date(YEAR, 12, 31):
        weeks.append(d); d += timedelta(days=7)
    for n, s in enumerate(weeks, 1):
        e = s + timedelta(days=6)
        c.setFillColor(NAVY); c.setFont('NXBold', 20)
        iy, iw = s.isocalendar()[0], s.isocalendar()[1]
        label = (f'ISO week {iw}' + (f' of {iy}' if iy != YEAR else '')) if monday else f'Week {n}'
        c.drawString(40, h - 52, f'{label}: {s:%b} {s.day} – {e:%b} {e.day}, {e.year}')
        c.setFont('NX', 8.5); c.setFillColor(MUTED); c.drawRightString(w - 40, h - 50, 'Fixed commitments first, then next actions')
        cw = (w - 80 - 170) / 7
        gx, top, gh = 40, h - 72, 450
        for i in range(7):
            day = s + timedelta(days=i)
            x = gx + i * cw
            c.setFillColor(SOFT); c.rect(x, top - 30, cw, 30, stroke=0, fill=1)
            c.setStrokeColor(LINE); c.rect(x, top - gh, cw, gh, stroke=1, fill=0)
            c.setFillColor(TEAL); c.setFont('NXBold', 8.5); c.drawString(x + 5, top - 13, f'{day:%a} {day:%b} {day.day}')
            if day in HOL:
                c.setFont('NX', 5.8); c.drawString(x + 5, top - 24, HOL[day][:24])
            c.setStrokeColor(HexColor('#e2ebe8'))
            for k in range(1, 15): c.line(x + 4, top - 30 - k * 28, x + cw - 4, top - 30 - k * 28)
        sx = gx + 7 * cw + 10
        for label, lines, y0 in [('Top 3 outcomes', 4, top), ('Carry forward', 5, top - 140), ('Weekly review', 5, top - 270)]:
            c.setFillColor(TEAL); c.setFont('NXBold', 9.5); c.drawString(sx, y0 - 10, label)
            c.setStrokeColor(LINE)
            for k in range(lines): c.line(sx, y0 - 30 - k * 21, w - 40, y0 - 30 - k * 21)
        c.setFont('NX', 8); c.setFillColor(MUTED)
        c.drawString(40, top - gh - 20, 'Review: What finished? What moves to next week? Which commitment needs a date confirmed?')
        footer(c, w, f'{YEAR} weekly planner · page {n} of {len(weeks)}' if monday else f'{YEAR} weekly planner · week {n} of {len(weeks)}', monday)
        c.showPage()
    c.save()
    return len(weeks)


if __name__ == '__main__':
    out = ROOT / 'assets/downloads'
    monthly(out / f'{YEAR}-monthly-planner.pdf')
    n = weekly(out / f'{YEAR}-weekly-planner.pdf')
    monthly(out / f'{YEAR}-monthly-planner-monday-start.pdf', monday=True)
    weekly(out / f'{YEAR}-weekly-planner-monday-start.pdf', monday=True)
    print('built', n, 'weeks;', len(HOL), 'holidays:', sorted((d.isoformat(), k) for d, k in HOL.items()))
