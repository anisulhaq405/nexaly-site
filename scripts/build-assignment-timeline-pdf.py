"""Build assets/downloads/assignment-timeline-worksheet.pdf (US Letter, 2 pages):
page 1 = assignment timeline worksheet (steps, share of time, target dates, done);
page 2 = undated month grid for writing assignment due dates.
The step shares match the table on /tools/assignment-deadline-planner/.
"""
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

pdfmetrics.registerFont(TTFont('NX', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('NXBold', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
ROOT = Path(__file__).resolve().parents[1]
NAVY, TEAL, LINE, MUTED, SOFT = HexColor('#193d48'), HexColor('#176d66'), HexColor('#c3d4ce'), HexColor('#4c6068'), HexColor('#eef4f2')
STEPS = [('Understand the brief and rubric', 5), ('Research and collect sources', 25), ('Outline and thesis', 10),
         ('Write the first draft', 30), ('Revise, edit and add references', 20), ('Final check and submit early', 10)]


def footer(c, w, text):
    c.setStrokeColor(LINE); c.line(40, 34, w - 40, 34)
    c.setFont('NX', 7.5); c.setFillColor(MUTED); c.drawString(40, 22, text)
    c.drawRightString(w - 40, 22, 'Free printable from nexalyplanner.com/tools/assignment-deadline-planner/')


def build(path):
    w, h = 612, 792
    c = canvas.Canvas(str(path), pagesize=(w, h))
    c.setTitle('Assignment Timeline Worksheet | NexalyPlanner'); c.setAuthor('NexalyPlanner')
    c.setFillColor(NAVY); c.setFont('NXBold', 22); c.drawString(40, h - 60, 'Assignment timeline worksheet')
    c.setFont('NX', 9); c.setFillColor(MUTED)
    c.drawString(40, h - 78, 'Days available = due date − start date. Step days = days available × share. Count back from the due date.')
    y = h - 112
    for label in ['Assignment', 'Course', 'Start date', 'Due date and time', 'Days available', 'Estimated hours']:
        c.setFillColor(TEAL); c.setFont('NXBold', 9.5); c.drawString(40, y, label)
        c.setStrokeColor(LINE); c.line(170, y - 2, w - 40, y - 2); y -= 24
    y -= 10
    cols = [(40, 'Step'), (262, 'Share'), (312, 'Days'), (362, 'Hours'), (420, 'Finish by'), (520, 'Done')]
    c.setFillColor(SOFT); c.rect(40, y - 6, w - 80, 20, stroke=0, fill=1)
    c.setFillColor(TEAL); c.setFont('NXBold', 9)
    for x, t in cols: c.drawString(x + 4, y, t)
    y -= 30
    for step, pct in STEPS:
        c.setFillColor(NAVY); c.setFont('NX', 9.5); c.drawString(44, y, step)
        c.drawString(316 - 50, y, f'{pct}%')
        c.setStrokeColor(LINE)
        for x0, x1 in [(312, 352), (362, 410), (420, 510)]: c.line(x0 + 4, y - 3, x1, y - 3)
        c.rect(526, y - 3, 11, 11, stroke=1, fill=0)
        y -= 30
    c.setFillColor(MUTED); c.setFont('NX', 8.5)
    c.drawString(40, y + 4, 'Total 100%. Keep the final 10% as a real buffer: upload a test file a day early.')
    y -= 30
    c.setFillColor(TEAL); c.setFont('NXBold', 10); c.drawString(40, y, 'Example: 21 days from Monday, January 4 to Monday, January 25, 2027')
    y -= 18
    ex = [('Understand the brief', '1 day', 'Jan 5'), ('Research', '5 days', 'Jan 10'), ('Outline', '2 days', 'Jan 12'),
          ('First draft', '6 days', 'Jan 18'), ('Revise and references', '4 days', 'Jan 22'), ('Final check, submit', '3 days', 'Jan 25')]
    c.setFont('NX', 9); c.setFillColor(NAVY)
    for s, d, f in ex:
        c.drawString(48, y, s); c.drawString(262, y, d); c.drawString(362, y, f'finish by {f}'); y -= 14
    c.setFillColor(TEAL); c.setFont('NXBold', 10); c.drawString(40, y - 14, 'Notes')
    c.setStrokeColor(LINE)
    k, yy = 0, y - 34
    while yy > 50: c.line(40, yy, w - 40, yy); yy -= 20
    footer(c, w, 'Assignment timeline worksheet · page 1 of 2')
    c.showPage()
    c.setFillColor(NAVY); c.setFont('NXBold', 22); c.drawString(40, h - 60, 'Assignment due date calendar')
    c.setFont('NX', 9); c.setFillColor(MUTED)
    c.drawString(40, h - 78, 'Month: ____________   Write each due date and time, then the date you will start.')
    cw, top, rh = (w - 80) / 7, h - 100, 100
    c.setFillColor(SOFT); c.rect(40, top - 18, w - 80, 18, stroke=0, fill=1)
    c.setFillColor(TEAL); c.setFont('NXBold', 8.5)
    for i, d in enumerate(['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']): c.drawCentredString(40 + cw * i + cw / 2, top - 13, d)
    c.setStrokeColor(LINE)
    for r in range(6):
        for i in range(7):
            c.rect(40 + i * cw, top - 18 - (r + 1) * rh, cw, rh, stroke=1, fill=0)
            c.circle(40 + i * cw + 11, top - 18 - r * rh - 11, 7, stroke=1, fill=0)
    footer(c, w, 'Assignment due date calendar · page 2 of 2')
    c.showPage(); c.save()


if __name__ == '__main__':
    build(ROOT / 'assets' / 'downloads' / 'assignment-timeline-worksheet.pdf')
    print('built')
