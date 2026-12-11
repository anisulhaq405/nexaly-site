"""Build free 2027 two-, three- and six-month printable calendars (Sunday-first and Monday-first).

US federal holidays use the statutory dates from build-2027-planner-pdfs.py (5 U.S.C. 6103);
observed days can differ when a holiday falls on a weekend.
"""
import calendar
import importlib.util
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

pdfmetrics.registerFont(TTFont('NX', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('NXBold', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('p2027', ROOT / 'scripts/build-2027-planner-pdfs.py')
p2027 = importlib.util.module_from_spec(spec); spec.loader.exec_module(p2027)
YEAR, HOL = 2027, p2027.HOL
NAVY, TEAL, LINE, MUTED, SOFT = HexColor('#193d48'), HexColor('#176d66'), HexColor('#c3d4ce'), HexColor('#4c6068'), HexColor('#eef4f2')
DAYS = {6: ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'], 0: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']}


def footer(c, w, left, first):
    c.setStrokeColor(LINE); c.line(36, 30, w - 36, 30)
    c.setFont('NX', 7); c.setFillColor(MUTED); c.drawString(36, 19, left)
    start = 'Sunday-first' if first == 6 else 'Monday-first'
    c.drawRightString(w - 36, 19, f'Free printable from nexalyplanner.com · {start} · US federal holidays (statutory dates) labeled')


def wrap(text, font, size, width):
    rows, line = [], ''
    for word in text.split():
        if pdfmetrics.stringWidth((line + ' ' + word).strip(), font, size) > width:
            rows.append(line); line = word
        else:
            line = (line + ' ' + word).strip()
    return rows + [line]


def month_grid(c, m, first, x, y, w, h, title_size=15, num_size=8.5, hol_size=5.4, notes=True):
    """Draw one month: title at top-left (y is the top edge), weekday header, then date cells filling h."""
    cal = calendar.Calendar(firstweekday=first)
    weeks = cal.monthdatescalendar(YEAR, m)
    c.setFillColor(NAVY); c.setFont('NXBold', title_size); c.drawString(x, y - title_size, f'{calendar.month_name[m]} {YEAR}')
    top = y - title_size - 8
    cw = w / 7
    c.setFillColor(SOFT); c.rect(x, top - 14, w, 14, stroke=0, fill=1)
    c.setFillColor(TEAL); c.setFont('NXBold', 7.5)
    for i, dn in enumerate(DAYS[first]):
        c.drawCentredString(x + cw * i + cw / 2, top - 10, dn)
    top -= 14
    rh = (top - (y - h)) / 6  # always 6 rows so every month on a page lines up
    c.setStrokeColor(LINE)
    for wi in range(6):
        week = weeks[wi] if wi < len(weeks) else []
        for di in range(7):
            cx, cy = x + di * cw, top - (wi + 1) * rh
            c.rect(cx, cy, cw, rh, stroke=1, fill=0)
            if not week: continue
            d = week[di]
            if d.month != m: continue
            if d in HOL:
                c.setFillColor(SOFT); c.rect(cx + .5, cy + .5, cw - 1, rh - 1, stroke=0, fill=1)
            c.setFillColor(NAVY); c.setFont('NXBold', num_size); c.drawString(cx + 3, cy + rh - num_size - 2, str(d.day))
            if d in HOL and rh > 24:
                c.setFillColor(TEAL); c.setFont('NX', hol_size)
                for r, t in enumerate(wrap(HOL[d], 'NX', hol_size, cw - 6)[:2]):
                    c.drawString(cx + 3, cy + rh - num_size - 9 - r * (hol_size + 1.5), t)


def quarter_label(m):
    return f'Q{(m - 1) // 3 + 1}'


def three_month(path, first):
    w, h = 792, 612  # US Letter landscape
    c = canvas.Canvas(str(path), pagesize=(w, h))
    c.setTitle(f'{YEAR} Three-Month (Quarterly) Calendar | NexalyPlanner'); c.setAuthor('NexalyPlanner')
    for q in range(4):
        months = [q * 3 + 1, q * 3 + 2, q * 3 + 3]
        days = sum(calendar.monthrange(YEAR, m)[1] for m in months)
        c.setFillColor(NAVY); c.setFont('NXBold', 22)
        c.drawString(36, h - 50, f'Q{q + 1} {YEAR}: {calendar.month_name[months[0]]} – {calendar.month_name[months[2]]}')
        c.setFont('NX', 9); c.setFillColor(MUTED); c.drawRightString(w - 36, h - 46, f'{days} days in this quarter')
        gw = (w - 72 - 2 * 16) / 3
        for i, m in enumerate(months):
            month_grid(c, m, first, 36 + i * (gw + 16), h - 66, gw, 330, title_size=13, num_size=8, hol_size=5.2)
        # goals / notes strip
        y0 = h - 66 - 330 - 22
        bw = (w - 72 - 20) / 3
        for i, label in enumerate(['Quarter goals', 'Key dates and deadlines', 'Notes']):
            x = 36 + i * (bw + 10)
            c.setFillColor(TEAL); c.setFont('NXBold', 9); c.drawString(x, y0, label)
            c.setStrokeColor(LINE)
            for k in range(6): c.line(x, y0 - 16 - k * 17, x + bw, y0 - 16 - k * 17)
        footer(c, w, f'{YEAR} three-month calendar · page {q + 1} of 4', first)
        c.showPage()
    c.save()


def two_month(path, first):
    w, h = 612, 792  # US Letter portrait
    c = canvas.Canvas(str(path), pagesize=(w, h))
    c.setTitle(f'{YEAR} Two-Month Calendar | NexalyPlanner'); c.setAuthor('NexalyPlanner')
    for p in range(6):
        m1, m2 = p * 2 + 1, p * 2 + 2
        c.setFillColor(MUTED); c.setFont('NX', 8.5); c.drawRightString(w - 36, h - 34, f'{calendar.month_abbr[m1]}–{calendar.month_abbr[m2]} {YEAR}')
        for i, m in enumerate([m1, m2]):
            top = h - 44 - i * 352
            month_grid(c, m, first, 36, top, w - 72, 300, title_size=17, num_size=9, hol_size=5.8)
            c.setFillColor(TEAL); c.setFont('NXBold', 8); c.drawString(36, top - 318, 'Notes')
            c.setStrokeColor(LINE); c.line(70, top - 318, w - 36, top - 318)
        footer(c, w, f'{YEAR} two-month calendar · page {p + 1} of 6', first)
        c.showPage()
    c.save()


def six_month(path, first):
    w, h = 612, 792
    c = canvas.Canvas(str(path), pagesize=(w, h))
    c.setTitle(f'{YEAR} Six-Month Calendar | NexalyPlanner'); c.setAuthor('NexalyPlanner')
    for half in range(2):
        months = list(range(half * 6 + 1, half * 6 + 7))
        c.setFillColor(NAVY); c.setFont('NXBold', 22)
        c.drawString(36, h - 52, f'{calendar.month_name[months[0]]} – {calendar.month_name[months[-1]]} {YEAR}')
        c.setFont('NX', 8.5); c.setFillColor(MUTED); c.drawRightString(w - 36, h - 48, f'Half {half + 1} of {YEAR}')
        gw, gh = (w - 72 - 16) / 2, 200
        for i, m in enumerate(months):
            col, row = i % 2, i // 2
            month_grid(c, m, first, 36 + col * (gw + 16), h - 70 - row * (gh + 26), gw, gh, title_size=12, num_size=7.5, hol_size=4.8)
        y = h - 70 - 3 * (gh + 26) + 4
        items = [f'{d:%b} {d.day} {n}' for d, n in sorted(HOL.items()) if d.month in months]
        c.setFont('NX', 7.5); c.setFillColor(MUTED)
        c.drawString(36, y, 'Holidays: ' + ' · '.join(items))
        footer(c, w, f'{YEAR} six-month calendar · page {half + 1} of 2', first)
        c.showPage()
    c.save()


if __name__ == '__main__':
    out = ROOT / 'assets/downloads'
    for first, tag in [(6, ''), (0, '-monday-start')]:
        three_month(out / f'{YEAR}-three-month-calendar{tag}.pdf', first)
        two_month(out / f'{YEAR}-two-month-calendar{tag}.pdf', first)
        six_month(out / f'{YEAR}-six-month-calendar{tag}.pdf', first)
    print('built 6 PDFs')
