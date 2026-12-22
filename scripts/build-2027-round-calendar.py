"""Build the free round (circular) 2027 calendar PDF: assets/downloads/2027-round-calendar.pdf.

One US Letter page. Every day of 2027 sits on an outer ring, months on an inner ring, weekends
shaded and US federal holidays (statutory dates, same rules as build-2027-planner-pdfs.py) marked.
"""
import calendar
import importlib.util
import math
from datetime import date, timedelta
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('p2027', ROOT / 'scripts' / 'build-2027-planner-pdfs.py')
P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
YEAR, HOL = P.YEAR, P.HOL
NAVY, TEAL, LINE, MUTED, SOFT = P.NAVY, P.TEAL, P.LINE, P.MUTED, P.SOFT
WEEKEND = HexColor('#dfeae6'); HOLC = HexColor('#c9733a')


def build(path):
    w, h = 612, 792
    c = canvas.Canvas(str(path), pagesize=(w, h))
    c.setTitle(f'Free {YEAR} Round Calendar | NexalyPlanner'); c.setAuthor('NexalyPlanner')
    cx, cy = w / 2, h / 2 + 10
    r_out, r_day, r_in, r_month = 286, 262, 238, 200
    days = [date(YEAR, 1, 1) + timedelta(days=i) for i in range(365)]
    step = 360 / len(days)

    def ang(i):  # degrees, clockwise from 12 o'clock
        return 90 - i * step

    def wedge(a0, a1, r0, r1, fill):
        p = c.beginPath()
        p.arc(cx - r1, cy - r1, cx + r1, cy + r1, a1, a0 - a1)
        p.arcTo(cx - r0, cy - r0, cx + r0, cy + r0, a0, a1 - a0)
        p.close()
        c.setFillColor(fill); c.drawPath(p, stroke=0, fill=1)

    for i, d in enumerate(days):
        if d.weekday() >= 5:
            wedge(ang(i), ang(i + 1), r_in, r_out, WEEKEND)
        if d in HOL:
            wedge(ang(i), ang(i + 1), r_out - 6, r_out, HOLC)
    c.setStrokeColor(LINE); c.setLineWidth(0.4)
    for i, d in enumerate(days):
        a = math.radians(ang(i))
        if d.day != 1:
            c.line(cx + (r_out - 7) * math.cos(a), cy + (r_out - 7) * math.sin(a), cx + r_out * math.cos(a), cy + r_out * math.sin(a))
        mid = math.radians(ang(i + 0.5))
        c.saveState(); c.translate(cx + r_day * math.cos(mid), cy + r_day * math.sin(mid)); rot = ang(i + 0.5)
        if math.cos(mid) < 0: rot += 180
        c.rotate(rot)
        c.setFillColor(HOLC if d in HOL else NAVY); c.setFont('NXBold' if d.day == 1 or d in HOL else 'NX', 4.4)
        c.drawCentredString(0, -1.5, str(d.day)); c.restoreState()
    c.setLineWidth(1); c.setStrokeColor(TEAL)
    c.circle(cx, cy, r_out, stroke=1, fill=0); c.circle(cx, cy, r_in, stroke=1, fill=0)
    c.setStrokeColor(LINE); c.circle(cx, cy, r_month, stroke=1, fill=0)
    start = 0
    for m in range(1, 13):
        n = calendar.monthrange(YEAR, m)[1]
        mid = start + n / 2
        a = math.radians(ang(mid))
        c.saveState(); c.translate(cx + (r_month + 19) * math.cos(a), cy + (r_month + 19) * math.sin(a))
        rot = ang(mid) - 90
        if 90 < (mid * step) % 360 < 270: rot += 180
        c.rotate(rot); c.setFillColor(TEAL); c.setFont('NXBold', 11)
        c.drawCentredString(0, -4, calendar.month_name[m].upper()); c.restoreState()
        a0 = math.radians(ang(start))
        c.setStrokeColor(TEAL); c.line(cx + r_month * math.cos(a0), cy + r_month * math.sin(a0), cx + r_out * math.cos(a0), cy + r_out * math.sin(a0))
        start += n
    c.setFillColor(NAVY); c.setFont('NXBold', 54); c.drawCentredString(cx, cy + 6, str(YEAR))
    c.setFont('NX', 9); c.setFillColor(MUTED)
    c.drawCentredString(cx, cy - 18, 'Starts Friday, January 1 · 365 days')
    c.drawCentredString(cx, cy - 31, 'Shaded = weekend · orange = US federal holiday')
    c.setFillColor(NAVY); c.setFont('NXBold', 18); c.drawString(40, h - 48, f'{YEAR} round calendar')
    c.setFont('NX', 8); c.setFillColor(MUTED)
    c.drawString(40, h - 62, 'Read clockwise from January 1 at the top. Write goals or projects in the inner circle.')
    items = [f'{d:%b} {d.day} {n}' for d, n in sorted(HOL.items())]
    c.setFont('NX', 7.5)
    c.drawString(40, 72, 'US federal holidays (statutory dates; the observed day can differ when a date falls on a weekend):')
    for r in range(3): c.drawString(40, 60 - r * 10, ' · '.join(items[r * 4:r * 4 + 4]))
    c.setStrokeColor(LINE); c.line(40, 34, w - 40, 34)
    c.setFont('NX', 7.5); c.setFillColor(MUTED)
    c.drawString(40, 22, f'{YEAR} round calendar · 1 page · US Letter, prints on A4')
    c.drawRightString(w - 40, 22, 'Free printable from nexalyplanner.com')
    c.showPage(); c.save()


if __name__ == '__main__':
    build(ROOT / 'assets' / 'downloads' / f'{YEAR}-round-calendar.pdf')
    print('built round calendar')
