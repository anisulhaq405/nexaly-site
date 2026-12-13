"""Build the free 2027-2028 academic planner PDF (July 2027 - June 2028, US Letter portrait).

US federal holidays use the statutory dates from build-2027-planner-pdfs.py holidays() (5 U.S.C. 6103).
School breaks are left blank on purpose: districts and colleges publish their own calendars.
"""
import calendar
import importlib.util
from datetime import date, timedelta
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
HOL = {d: n for y in (2027, 2028) for d, n in p2027.holidays(y).items() if date(2027, 7, 1) <= d <= date(2028, 6, 30)}
SHORT = {"New Year's Day": "New Year", 'Martin Luther King Jr. Day': 'MLK Day', "Washington's Birthday": "Presidents' Day",
         'Memorial Day': 'Memorial Day', 'Juneteenth': 'Juneteenth', 'Independence Day': 'July 4th', 'Labor Day': 'Labor Day',
         'Columbus Day': 'Columbus Day', 'Veterans Day': 'Veterans Day', 'Thanksgiving Day': 'Thanksgiving', 'Christmas Day': 'Christmas'}
NAVY, TEAL, LINE, MUTED, SOFT, FAINT = (HexColor('#193d48'), HexColor('#176d66'), HexColor('#c3d4ce'),
                                         HexColor('#4c6068'), HexColor('#eef4f2'), HexColor('#e2ebe8'))
MONTHS = [(2027, m) for m in range(7, 13)] + [(2028, m) for m in range(1, 7)]
W, H = 612, 792
OUT = ROOT / 'assets/downloads/2027-2028-academic-planner.pdf'


def lines(c, x1, x2, ytop, ybot, gap, color=LINE):
    c.setStrokeColor(color); y = ytop
    while y >= ybot - 0.01:
        c.line(x1, y, x2, y); y -= gap


def build():
    c = canvas.Canvas(str(OUT), pagesize=(W, H))
    c.setTitle('2027-2028 Academic Planner (July 2027 - June 2028) | NexalyPlanner'); c.setAuthor('NexalyPlanner')
    pages = []

    def done(label):
        pages.append(label)
        c.setStrokeColor(LINE); c.line(40, 34, W - 40, 34)
        c.setFont('NX', 7); c.setFillColor(MUTED)
        c.drawString(40, 22, f'2027–2028 academic planner · {label}')
        c.drawRightString(W - 40, 22, 'Free printable from nexalyplanner.com · US federal holidays (statutory dates)')
        c.showPage()

    def title(t, sub=''):
        c.setFillColor(NAVY); c.setFont('NXBold', 22); c.drawString(40, H - 58, t)
        if sub: c.setFont('NX', 9); c.setFillColor(MUTED); c.drawString(40, H - 74, sub)

    def table(top, cols, nrows, rh, x0=40):
        gw = sum(w for _, w in cols)
        c.setFillColor(SOFT); c.rect(x0, top - 18, gw, 18, stroke=0, fill=1)
        x = x0
        for t, w in cols:
            c.setFillColor(TEAL); c.setFont('NXBold', 8); c.drawString(x + 4, top - 13, t); x += w
        for k in range(nrows):
            y = top - 18 - (k + 1) * rh; x = x0
            for _, w in cols:
                c.setStrokeColor(LINE); c.rect(x, y, w, rh, stroke=1, fill=0); x += w

    # cover
    c.setFillColor(NAVY); c.rect(0, H - 300, W, 300, stroke=0, fill=1)
    c.setFillColor(HexColor('#ffffff')); c.setFont('NXBold', 34); c.drawString(40, H - 120, 'Academic planner')
    c.setFont('NXBold', 22); c.drawString(40, H - 152, '2027–2028')
    c.setFont('NX', 11); c.setFillColor(HexColor('#cfe3dd'))
    c.drawString(40, H - 182, 'July 2027 – June 2028 · monthly and weekly pages · Monday-start weeks')
    c.drawString(40, H - 200, 'For high school and college: classes, assignments, exams and grades')
    y = H - 350
    for lab in ['Name', 'School / college', 'Grade / year / major', 'Advisor or homeroom', 'Phone / email (if found, please return)']:
        c.setFillColor(MUTED); c.setFont('NX', 9); c.drawString(40, y, lab); c.setStrokeColor(LINE); c.line(220, y - 2, W - 40, y - 2); y -= 30
    c.setFillColor(TEAL); c.setFont('NXBold', 10); c.drawString(40, y - 10, 'Inside')
    c.setFont('NX', 8.5); c.setFillColor(NAVY)
    toc = ['Year at a glance (July 2027 – June 2028) and important dates', 'Class schedule and course overview (fall and spring)',
           '12 monthly calendars, July 2027 – June 2028', '53 weekly pages (Monday start), Jun 28, 2027 – Jul 2, 2028',
           'Assignment tracker, exam planner, grade tracker and notes']
    for i, t in enumerate(toc): c.drawString(52, y - 28 - i * 14, '•  ' + t)
    c.setFont('NX', 8); c.setFillColor(MUTED)
    c.drawString(40, 70, '2028 is a leap year: February 2028 has 29 days. Add your school’s first day, breaks and exam weeks from its official calendar.')
    done('cover')

    # year at a glance
    title('2027–2028 at a glance', 'Sunday start. Shaded dates are US federal holidays. Circle your first day, breaks and exam weeks.')
    bw = (W - 80 - 30) / 3; cell = bw / 7
    for i, (yy, m) in enumerate(MONTHS):
        col, row = i % 3, i // 3
        x0, y0 = 40 + col * (bw + 15), H - 104 - row * 150
        c.setFillColor(TEAL); c.setFont('NXBold', 10.5); c.drawString(x0, y0, f'{calendar.month_name[m]} {yy}')
        c.setFont('NXBold', 7); c.setFillColor(MUTED)
        for k, dn in enumerate('SMTWTFS'): c.drawCentredString(x0 + cell * k + cell / 2, y0 - 15, dn)
        for wi, wk in enumerate(calendar.Calendar(6).monthdatescalendar(yy, m)):
            for di, d in enumerate(wk):
                if d.month != m: continue
                cx, cy = x0 + cell * di + cell / 2, y0 - 29 - wi * 17
                if d in HOL: c.setFillColor(HexColor('#d6ebe5')); c.circle(cx, cy + 3, 8, stroke=0, fill=1)
                c.setFillColor(NAVY); c.setFont('NXBold' if d in HOL else 'NX', 8.5); c.drawCentredString(cx, cy, str(d.day))
    items = [f'{d:%a %b} {d.day}, {d.year} {SHORT[n]}' for d, n in sorted(HOL.items())]
    c.setFont('NX', 7); c.setFillColor(MUTED)
    for r in range(3): c.drawString(40, 92 - r * 11, '  ·  '.join(items[r * 4:r * 4 + 4]))
    done('year at a glance')

    # important dates
    title('Important dates', 'Copy these from your school or college calendar.')
    table(H - 92, [('Date(s)', 110), ('What', 300), ('Action needed', 122)], 24, 25)
    c.setFillColor(MUTED); c.setFont('NX', 7.5)
    hints = ['First day of classes', 'Add / drop deadline', 'Fall break', 'Midterm exams', 'Thanksgiving break', 'Final exams (fall)',
             'Winter break', 'Spring semester starts', 'Spring break', 'Final exams (spring)', 'Last day of school']
    for k, t in enumerate(hints): c.drawString(154, H - 92 - 18 - (k + 1) * 25 + 9, t)
    done('important dates')

    # class schedule
    title('Class schedule', 'Term: __________   Write the room and time; shade free blocks for study.')
    cols = [('Time', 72)] + [(d, 92) for d in ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']]
    table(H - 92, cols, 13, 46)
    for k in range(13):
        c.setFillColor(MUTED); c.setFont('NX', 7); c.drawString(45, H - 110 - (k + 1) * 46 + 34, f'{(7 + k - 1) % 12 + 1}:00')
    done('class schedule')

    # course overview x2
    for term in ['Fall 2027', 'Spring 2028']:
        title(f'Course overview · {term}', 'One block per course. Grade weights come from the syllabus.')
        y = H - 92
        for k in range(4):
            bh = 150
            c.setStrokeColor(LINE); c.rect(40, y - bh, W - 80, bh, stroke=1, fill=0)
            c.setFillColor(TEAL); c.setFont('NXBold', 9); c.drawString(48, y - 16, f'Course {k + 1}: ______________________________   Credits / period: ______')
            c.setFillColor(MUTED); c.setFont('NX', 8)
            for j, t in enumerate(['Instructor / teacher', 'Email and office hours', 'Textbook / platform login', 'Grade weights (e.g. exams 40%, homework 20%)', 'Final exam / project date']):
                c.drawString(48, y - 38 - j * 22, t); c.setStrokeColor(FAINT); c.line(230, y - 40 - j * 22, W - 48, y - 40 - j * 22)
            y -= bh + 12
        done(f'course overview {term}')

    # monthly
    for yy, m in MONTHS:
        weeks = calendar.Calendar(6).monthdatescalendar(yy, m)
        title(f'{calendar.month_name[m]} {yy}')
        gx, top, gw = 40, H - 84, W - 80; cw = gw / 7; rh = 430 / len(weeks)
        c.setFillColor(SOFT); c.rect(gx, top - 16, gw, 16, stroke=0, fill=1)
        c.setFillColor(TEAL); c.setFont('NXBold', 8.5)
        for i, dn in enumerate(['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']): c.drawCentredString(gx + cw * i + cw / 2, top - 12, dn)
        for wi, wk in enumerate(weeks):
            for di, d in enumerate(wk):
                x, y = gx + di * cw, top - 16 - (wi + 1) * rh
                c.setStrokeColor(LINE); c.rect(x, y, cw, rh, stroke=1, fill=0)
                if d.month != m: continue
                c.setFillColor(NAVY); c.setFont('NXBold', 9); c.drawString(x + 4, y + rh - 12, str(d.day))
                if d in HOL: c.setFillColor(TEAL); c.setFont('NX', 6); c.drawString(x + 4, y + rh - 21, SHORT[HOL[d]])
        yb = top - 16 - 430 - 22; half = (gw - 14) / 2
        for i, lab in enumerate(['Due this month', 'Goals for this month']):
            x = 40 + i * (half + 14)
            c.setFillColor(TEAL); c.setFont('NXBold', 9); c.drawString(x, yb, lab)
            lines(c, x, x + half, yb - 18, 50, 18)
        done(f'{calendar.month_name[m]} {yy}')

    # weekly
    s = date(2027, 6, 28); n = 0; total = 0
    t = s
    while t <= date(2028, 6, 30): total += 1; t += timedelta(days=7)
    while s <= date(2028, 6, 30):
        n += 1; e = s + timedelta(days=6)
        title(f'{s:%b} {s.day} – {e:%b} {e.day}, {e.year}', f'Week {n} of {total} · school week #____')
        top = H - 86; lw = 360; rx = 40 + lw + 14; rw = W - 40 - rx
        dh = (top - 50) / 7
        for i in range(7):
            d = s + timedelta(days=i); y = top - (i + 1) * dh
            c.setStrokeColor(LINE); c.rect(40, y, lw, dh, stroke=1, fill=0)
            c.setFillColor(TEAL); c.setFont('NXBold', 8.5); c.drawString(46, y + dh - 13, f'{d:%a} {d:%b} {d.day}'.upper())
            if d in HOL: c.setFont('NX', 6.5); c.drawString(118, y + dh - 13, SHORT[HOL[d]])
            lines(c, 46, 40 + lw - 6, y + dh - 26, y + 8, 14, FAINT)
        y = top
        for lab, k in [('Top 3 this week', 3), ('Due this week', 7), ('Tests and quizzes', 4), ('Study blocks planned', 6), ('Next week', 4)]:
            c.setFillColor(TEAL); c.setFont('NXBold', 8.5); c.drawString(rx, y - 10, lab)
            for j in range(k):
                yy = y - 28 - j * 17
                c.setStrokeColor(LINE); c.rect(rx, yy + 1, 7, 7, stroke=1, fill=0); c.line(rx + 11, yy, rx + rw, yy)
            y -= 28 + k * 17 + 14
        done(f'week {n} of {total}')
        s += timedelta(days=7)

    # trackers
    for k in range(2):
        title('Assignment tracker', 'Estimate the hours before you start; break anything over 90 minutes into sessions.')
        table(H - 92, [('Course', 78), ('Assignment', 170), ('Due', 54), ('Est. hrs', 46), ('Start by', 54), ('Status', 64), ('Grade', 66)], 24, 25)
        done(f'assignment tracker {k + 1} of 2')
    title('Exam planner', 'Work back from the exam date: list topics, then schedule review sessions.')
    y = H - 92
    for k in range(4):
        bh = 150
        c.setStrokeColor(LINE); c.rect(40, y - bh, W - 80, bh, stroke=1, fill=0)
        c.setFillColor(TEAL); c.setFont('NXBold', 9); c.drawString(48, y - 16, 'Exam: ____________________  Date: ________  Time / room: __________  Weight: ____%')
        c.setFillColor(MUTED); c.setFont('NX', 8); c.drawString(48, y - 36, 'Topics to review'); c.drawString(W / 2 + 4, y - 36, 'Review sessions (date · what)')
        lines(c, 48, W / 2 - 8, y - 52, y - bh + 10, 16, FAINT); lines(c, W / 2 + 4, W - 48, y - 52, y - bh + 10, 16, FAINT)
        y -= bh + 12
    done('exam planner')
    title('Grade tracker', 'Weighted grade = sum of (score % × weight %). Check against your school’s portal.')
    table(H - 92, [('Course', 96), ('Item', 150), ('Score', 60), ('Out of', 60), ('%', 50), ('Weight %', 58), ('Points', 58)], 24, 25)
    done('grade tracker')
    for k in range(2):
        title('Notes'); lines(c, 40, W - 40, H - 96, 56, 20); done(f'notes {k + 1} of 2')
    c.save()
    return len(pages), total


if __name__ == '__main__':
    print(build(), sorted((d.isoformat(), n) for d, n in HOL.items()))
