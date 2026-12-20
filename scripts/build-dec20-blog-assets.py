"""Build the assets for the four Dec 20 2026 journal posts.

- Monthly reset checklist PDF (blank page + filled January 2027 example)
- Brain dump template PDF (capture page, sort page, filled sort example)
- Original feature images for the four posts (headless Chrome, site fonts), drawn from the
  checklists, idea sections and planning routine described on each page.

All artwork uses reportlab primitives or HTML/CSS; no third-party images.

Usage: python3 scripts/build-dec20-blog-assets.py
"""
import importlib.util
from pathlib import Path

from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import letter
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

pdfmetrics.registerFont(TTFont('NX', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('NXBold', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
pdfmetrics.registerFont(TTFont('NXSerif', '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'))

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/downloads'
NAVY, TEAL, LINE, MUTED, SOFT, TERRA = (HexColor('#193d48'), HexColor('#176d66'), HexColor('#c3d4ce'),
                                        HexColor('#4c6068'), HexColor('#eef4f2'), HexColor('#c56a4a'))
CREDIT = 'Free printable from nexalyplanner.com'
W, H = letter

# Monthly reset: (section, minutes, items). Shared with the article checklist.
RESET = [
    ('1. Look back', 10, ['Write 3 wins from last month', 'List what slipped and why (one line each)',
                          'Move unfinished tasks to a carry-forward list', 'Note one thing to stop doing']),
    ('2. Money', 15, ['Match bank and card balances to your budget', 'Check subscriptions and free trials ending',
                      'Schedule this month\u2019s bills and due dates', 'Set the savings or debt transfer']),
    ('3. Calendar', 10, ['Copy fixed dates: birthdays, renewals, appointments', 'Block 2 to 4 focus sessions per week',
                         'Mark the busiest week and plan meals around it']),
    ('4. Priorities', 10, ['Choose 3 priorities for the month', 'Write the first small step for each one',
                           'Pick one habit to track daily']),
    ('5. Space and digital', 10, ['Clear the inbox to one screen', 'Empty downloads and back up photos',
                                  'Reset one surface: desk, fridge or entry', 'Set the next reset date']),
]
RESET_EXAMPLE = {
    'month': 'January 2027',
    'wins': 'Finished the December invoices, kept 4 gym weeks, cleared the garage shelf',
    'priorities': ['Launch the spring price list by Jan 22', 'Pay $400 extra on the card', 'Walk 20 min on 5 days a week'],
    'dates': 'Jan 1 New Year\u2019s Day \u00b7 Jan 8 car insurance renews \u00b7 Jan 18 MLK Jr. Day \u00b7 Jan 27 Mom\u2019s birthday',
    'next': 'Sunday, January 31, 2027',
    'done': {0, 1, 2, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15, 16},
}

# Brain dump: prompts and the four sort boxes. Shared with the article.
DUMP_PROMPTS = ['Work and projects', 'Home and errands', 'Money and bills', 'People to reply to',
                'Appointments and dates', 'Worries', 'Ideas and someday']
SORT_BOXES = [('Do this week', 'Give each item a day'), ('Schedule later', 'Put a date on the calendar'),
              ('Ask or delegate', 'Name the person'), ('Park or let go', 'Ideas list or delete')]
SORT_EXAMPLE = [
    ['Email the landlord about the heater (Mon)', 'Pay electric bill, due Jan 12 (Tue)', 'Return library books (Thu)'],
    ['Dentist cleaning: book for February', 'Renew passport before the June trip', 'Taxes: gather 1099s after Jan 31'],
    ['Ask Sam to pick up the kids on Wednesday', 'Ask the accountant for the 2026 checklist'],
    ['Learn watercolor (ideas list)', 'Repaint the hallway (spring)', 'Worry about the meeting: write 3 questions instead'],
]


def new(path, title):
    c = canvas.Canvas(str(path), pagesize=letter)
    c.setTitle(title); c.setAuthor('NexalyPlanner'); c.setCreator('nexalyplanner.com')
    return c


def foot(c):
    c.setFont('NX', 7); c.setFillColor(MUTED); c.drawCentredString(W / 2, 18, CREDIT)


def header(c, title, sub):
    c.setFillColor(NAVY); c.rect(0, H - 82, W, 82, fill=1, stroke=0)
    c.setFillColor(white); c.setFont('NXSerif', 24); c.drawString(40, H - 48, title)
    c.setFont('NX', 9.5); c.drawString(40, H - 66, sub)


def box(c, x, y, w, h, label, fill=SOFT):
    c.setFillColor(fill); c.setStrokeColor(LINE); c.roundRect(x, y, w, h, 6, fill=1, stroke=1)
    c.setFillColor(TEAL); c.setFont('NXBold', 9); c.drawString(x + 10, y + h - 15, label.upper())


def write(c, x, y, text, size=9.5, font='NX', color=NAVY, width=None):
    c.setFont(font, size); c.setFillColor(color)
    if width is None:
        c.drawString(x, y, text); return y
    words, line = text.split(), ''
    for word in words:
        trial = (line + ' ' + word).strip()
        if c.stringWidth(trial, font, size) > width:
            c.drawString(x, y, line); y -= size + 3; line = word
        else:
            line = trial
    c.drawString(x, y, line)
    return y


def reset_page(c, filled):
    ex = RESET_EXAMPLE
    header(c, 'Monthly Reset Checklist' + (' \u2014 example' if filled else ''),
           'About 55 minutes, once a month. Tick each step, then fill in the boxes on the right.')
    c.setFillColor(NAVY); c.setFont('NXBold', 10); c.drawString(40, H - 108, 'Month:')
    c.setStrokeColor(LINE); c.line(84, H - 110, 300, H - 110)
    if filled:
        write(c, 90, H - 107, ex['month'], 10.5, 'NX', TERRA)
    y, n = H - 140, 0
    for section, minutes, items in RESET:
        c.setFillColor(TEAL); c.setFont('NXBold', 11); c.drawString(40, y, section)
        c.setFillColor(MUTED); c.setFont('NX', 8.5); c.drawRightString(340, y, f'{minutes} min')
        y -= 18
        for item in items:
            c.setStrokeColor(NAVY); c.setLineWidth(0.9); c.rect(44, y - 2, 9, 9, fill=0, stroke=1)
            if filled and n in ex['done']:
                c.setStrokeColor(TERRA); c.setLineWidth(1.6)
                c.line(45.5, y + 3, 48, y); c.line(48, y, 53, y + 7)
            c.setLineWidth(1)
            write(c, 60, y, item, 9.2)
            y -= 20; n += 1
        y -= 16
    x, bw = 370, W - 370 - 40
    blocks = [('Last month: 3 wins', 130), ('This month: top 3 priorities', 160), ('Dates to remember', 150),
              ('Habit tracker (31 days)', 110), ('Next reset date', 60)]
    by = H - 104
    for label, bh in blocks:
        by -= bh
        box(c, x, by, bw, bh - 10, label)
        top = by + bh - 44
        if label.startswith('Habit'):
            for d in range(31):
                cx, cy = x + 10 + (d % 16) * 11.6, top - 6 - (d // 16) * 20
                c.setStrokeColor(LINE); c.circle(cx + 4, cy + 4, 4.2, fill=0, stroke=1)
                if filled and d < 9 and d not in (3, 6):
                    c.setFillColor(TEAL); c.circle(cx + 4, cy + 4, 3.4, fill=1, stroke=0)
            if filled:
                write(c, x + 10, by + 10, 'Habit: walk 20 minutes', 8.5, 'NX', TERRA)
            continue
        if not filled:
            for k in range(4 if bh > 140 else (3 if bh > 70 else 1)):
                c.setStrokeColor(LINE); c.line(x + 10, top - 4 - k * 24, x + bw - 10, top - 4 - k * 24)
            continue
        if label.startswith('Last'):
            write(c, x + 10, top, ex['wins'], 8.8, 'NX', TERRA, bw - 20)
        elif label.startswith('This'):
            for k, p in enumerate(ex['priorities']):
                write(c, x + 10, top - k * 30, f'{k + 1}. {p}', 8.8, 'NX', TERRA, bw - 20)
        elif label.startswith('Dates'):
            write(c, x + 10, top, ex['dates'], 8.8, 'NX', TERRA, bw - 20)
        else:
            write(c, x + 10, top, ex['next'], 9.5, 'NX', TERRA)
    foot(c)


def build_reset():
    c = new(OUT / 'monthly-reset-checklist.pdf', 'Free monthly reset checklist (blank and example)')
    reset_page(c, False); c.showPage(); reset_page(c, True); c.save()


def dump_capture(c):
    header(c, 'Brain Dump', 'Set a 10-minute timer. Write every task, worry and idea. No sorting yet.')
    c.setFillColor(NAVY); c.setFont('NXBold', 10); c.drawString(40, H - 108, 'Date:')
    c.setStrokeColor(LINE); c.line(76, H - 110, 220, H - 110)
    c.drawString(250, H - 108, 'Timer started:'); c.line(334, H - 110, 420, H - 110)
    sx = 432
    box(c, sx, 60, W - sx - 40, H - 182, 'Stuck? Prompts')
    py = H - 160
    for p in DUMP_PROMPTS:
        c.setFillColor(TERRA); c.circle(sx + 14, py + 3, 2.6, fill=1, stroke=0)
        write(c, sx + 22, py, p, 9.3); py -= 26
    write(c, sx + 10, py - 8, 'Write fast. Fragments are', 8.5, 'NX', MUTED)
    write(c, sx + 10, py - 20, 'fine: \u201cheater\u201d, \u201ccall Jo\u201d.', 8.5, 'NX', MUTED)
    y = H - 140
    c.setStrokeColor(LINE)
    while y > 66:
        c.line(40, y, sx - 14, y); y -= 22
    foot(c)


def dump_sort(c, filled):
    header(c, 'Sort the Dump' + (' \u2014 example' if filled else ''),
           'Move each line into one box. Then pick 3 next actions with a first physical step.')
    bw, bh = (W - 80 - 14) / 2, 232
    for i, (label, hint) in enumerate(SORT_BOXES):
        x = 40 + (i % 2) * (bw + 14); y = H - 108 - bh - (i // 2) * (bh + 14)
        box(c, x, y, bw, bh, label)
        write(c, x + 10, y + bh - 30, hint, 8.3, 'NX', MUTED)
        ly = y + bh - 54
        if filled:
            for item in SORT_EXAMPLE[i]:
                c.setStrokeColor(NAVY); c.rect(x + 10, ly - 1, 8, 8, fill=0, stroke=1)
                ly = write(c, x + 24, ly, item, 8.8, 'NX', TERRA, bw - 36) - 18
        else:
            while ly > y + 12:
                c.setStrokeColor(LINE); c.line(x + 10, ly, x + bw - 10, ly); ly -= 22
    y = 60
    box(c, 40, y, W - 80, 126, 'Next 3 actions (first physical step)')
    nxt = ['Open email, type \u201cHeater still not working\u201d to the landlord',
           'Log in to the electric account and press Pay',
           'Put the library books by the front door tonight']
    for k in range(3):
        ly = y + 126 - 44 - k * 26
        write(c, 52, ly, f'{k + 1}.', 10, 'NXBold', NAVY)
        if filled:
            write(c, 70, ly, nxt[k], 9, 'NX', TERRA)
        else:
            c.setStrokeColor(LINE); c.line(70, ly - 2, W - 52, ly - 2)
    foot(c)


def build_dump():
    c = new(OUT / 'brain-dump-template.pdf', 'Free brain dump template (capture, sort and example)')
    dump_capture(c); c.showPage(); dump_sort(c, False); c.showPage(); dump_sort(c, True); c.save()


# ---------- feature images ----------

def covers():
    spec = importlib.util.spec_from_file_location('covers', ROOT / 'scripts/build-topic-feature-images.py')
    cv = importlib.util.module_from_spec(spec); spec.loader.exec_module(cv)
    head = """.head{position:absolute;left:70px;top:80px;width:500px}
h1{font-size:72px;line-height:1.03;margin-top:16px}h1 span{display:block;font-size:44px;margin-top:12px}
.sub{font:500 22px/1.45 Inter;margin-top:24px}.pills{position:absolute;left:70px;bottom:64px;display:flex;flex-direction:column;gap:12px;align-items:flex-start}"""

    rows = ''
    n = 0
    for section, minutes, items in RESET:
        rows += f"<h3>{section}<em>{minutes} min</em></h3>"
        for item in items[:3]:
            done = n < 9
            rows += f"<p class='{'d' if done else ''}'><i></i>{item}</p>"
            n += 1
    reset_css = head + """body{background:#eef3f1}.kick{color:#176d66}h1{color:#193d48}h1 span{color:#176d66}.sub{color:#35505c}
.sheet{position:absolute;right:70px;top:40px;bottom:40px;width:840px;background:#fff;border-radius:10px;box-shadow:0 18px 40px rgba(25,61,72,.16);overflow:hidden}
.sheet .t{background:#193d48;color:#fff;padding:20px 34px;font:650 34px Fraunces;display:flex;justify-content:space-between;align-items:center}.t small{font:500 18px Inter;color:#cfe3df}
.body{padding:8px 34px}.body h3{font:700 19px Inter;color:#176d66;margin-top:8px;display:flex;justify-content:space-between}.body h3 em{font:500 15px Inter;color:#6a7f86;font-style:normal}
.body p{font:500 18px Inter;color:#1f2f36;padding:3px 0 3px 34px;position:relative;border-bottom:1px solid #e3ebe8}
.body p i{position:absolute;left:2px;top:6px;width:18px;height:18px;border:2px solid #193d48;border-radius:3px}
.body p.d i{background:#176d66;border-color:#176d66}.body p.d i:after{content:'';position:absolute;left:4px;top:0;width:5px;height:10px;border:solid #fff;border-width:0 3px 3px 0;transform:rotate(45deg)}
.pill{background:#193d48;color:#fff}"""
    reset_body = f"""<div class="head"><div class="kick">Free printable checklist</div><h1>Monthly reset<span>routine</span></h1>
<p class="sub">Five steps in about 55 minutes: look back, money, calendar, priorities, and space.</p></div>
<div class="sheet"><div class="t">January 2027 reset<small>9 of 14 done</small></div><div class="body">{rows}</div></div>
<div class="pills"><span class="pill">Blank + filled example PDF</span><span class="pill">Once a month, 1 hour</span></div>"""

    tiles = [('Calendar and dates', 10, '#d9ece7'), ('Money', 10, '#f3e2d6'), ('Home', 12, '#e5e9f4'), ('Health', 10, '#e9f0dc'),
             ('Work and business', 12, '#f1e6ee'), ('Goals and habits', 10, '#fbf0d9'), ('Lists and collections', 10, '#e2eef3'),
             ('Reflection', 6, '#efe8df')]
    tile_html = ''.join(f"<div class='tl' style='background:{bg}'><b>{cnt}</b><span>{name}</span></div>" for name, cnt, bg in tiles)
    ideas_css = head + """body{background:#f6f1ea}.kick{color:#c56a4a}h1{color:#2f2620}h1 span{color:#c56a4a}.sub{color:#5a4a40}
.grid{position:absolute;right:70px;top:70px;display:grid;grid-template-columns:repeat(4,205px);gap:18px}
.tl{height:350px;border-radius:14px;padding:22px;display:flex;flex-direction:column;justify-content:space-between;box-shadow:0 10px 24px rgba(60,40,20,.10)}
.tl b{font:700 72px/1 Fraunces;color:#2f2620}.tl span{font:650 21px/1.25 Inter;color:#2f2620}.pill{background:#2f2620;color:#fff}"""
    ideas_body = f"""<div class="head"><div class="kick">Planner ideas</div><h1>80 things to put<span>in a planner</span></h1>
<p class="sub">Grouped by planner section, with which page each one belongs on.</p></div>
<div class="grid">{tile_html}</div><div class="pills"><span class="pill">8 sections · 80 ideas</span><span class="pill">Daily, weekly, monthly or back pages</span></div>"""

    notes = ['heater!!', 'call Jo', 'electric bill', 'dentist?', 'passport', 'watercolor', 'taxes 1099', 'library books', 'meeting worry', 'ask Sam Wed']
    pos = [(0, 0, -6), (190, 30, 5), (40, 180, 3), (230, 200, -4), (10, 360, -3), (200, 380, 6), (60, 540, 4), (250, 560, -5), (120, 100, 2), (120, 460, -2)]
    sticky = ''.join(f"<div class='st' style='left:{x}px;top:{y}px;transform:rotate({r}deg)'>{t}</div>" for t, (x, y, r) in zip(notes, pos))
    boxes = ''.join(f"<div class='bx'><b>{t}</b>{''.join(f'<p>{i}</p>' for i in items[:2])}</div>"
                    for (t, _), items in zip(SORT_BOXES, [['Email landlord (Mon)', 'Pay electric (Tue)'], ['Dentist in Feb', 'Passport before June'],
                                                          ['Sam: school pickup Wed'], ['Watercolor: ideas list']]))
    dump_css = head + """body{background:#f1eef6}.kick{color:#6b4fa0}h1{color:#2a2540}h1 span{color:#6b4fa0}.sub{color:#4a4560}.head{width:430px}
.mess{position:absolute;left:560px;top:90px;width:380px;height:700px}.st{position:absolute;width:150px;padding:20px 14px;background:#fff3b8;font:600 19px Inter;color:#3a3320;box-shadow:0 6px 14px rgba(0,0,0,.12)}
.st:nth-child(3n){background:#ffd9c9}.st:nth-child(4n){background:#d6efe6}
.arrow{position:absolute;left:955px;top:420px;font:700 70px Inter;color:#6b4fa0}
.sorted{position:absolute;right:60px;top:70px;display:grid;grid-template-columns:repeat(2,250px);gap:16px}
.bx{background:#fff;border-radius:12px;padding:18px;height:330px;box-shadow:0 10px 24px rgba(40,30,80,.10)}.bx b{display:block;font:700 22px Inter;color:#6b4fa0;margin-bottom:12px}
.bx p{font:500 18px/1.35 Inter;color:#2a2540;border-bottom:1px solid #e6e0f0;padding:8px 0}.pill{background:#2a2540;color:#fff}"""
    dump_body = f"""<div class="head"><div class="kick">Free printable template</div><h1>Brain dump<span>then sort it</span></h1>
<p class="sub">Ten minutes to empty your head, then four boxes that turn the mess into next steps.</p></div>
<div class="mess">{sticky}</div><div class="arrow">&rarr;</div><div class="sorted">{boxes}</div>
<div class="pills"><span class="pill">Capture + sort pages</span><span class="pill">Filled example included</span></div>"""

    layers = [('Monthly page', 'Fixed dates, bills, 3 priorities', 'Once a month, 20 min'),
              ('Weekly spread', 'Appointments, top 3 outcomes, errands', 'Sunday, 15 min'),
              ('Daily page', '1 must-do, time blocks, quick notes', 'Every morning, 5 min')]
    layer_html = ''.join(f"<div class='ly' style='margin-left:{i * 60}px'><b>{a}</b><span>{b}</span><em>{c}</em></div>" for i, (a, b, c) in enumerate(layers))
    use_css = head + """body{background:#eaf1f4}.kick{color:#176d66}h1{color:#163044}h1 span{color:#176d66}.sub{color:#35505c}
.stack{position:absolute;right:80px;top:110px;width:820px}.ly{background:#fff;border-radius:14px;padding:28px 34px;margin-bottom:26px;box-shadow:0 12px 28px rgba(22,48,68,.12);border-left:10px solid #176d66;width:700px}
.ly b{display:block;font:650 36px Fraunces;color:#163044}.ly span{display:block;font:500 21px Inter;color:#35505c;margin-top:6px}.ly em{display:inline-block;margin-top:12px;font:600 16px Inter;font-style:normal;color:#fff;background:#176d66;padding:6px 12px;border-radius:999px}
.pill{background:#163044;color:#fff}"""
    use_body = f"""<div class="head"><div class="kick">Beginner guide</div><h1>How to use<span>a planner</span></h1>
<p class="sub">Three layers and three short habits: a monthly page, a weekly spread and a 5-minute daily check-in.</p></div>
<div class="stack">{layer_html}</div><div class="pills"><span class="pill">Under an hour a week in total</span><span class="pill">Paper, printable or digital</span></div>"""

    for css, body, out in [(reset_css, reset_body, 'images/journal/monthly-reset-routine-checklist-20261220.jpg'),
                           (ideas_css, ideas_body, 'images/journal/planner-ideas-20261220.jpg'),
                           (dump_css, dump_body, 'images/journal/brain-dump-template-20261220.jpg'),
                           (use_css, use_body, 'images/journal/how-to-use-a-planner-20261220.jpg')]:
        cv.render(css, body, out, (1600, 900))


if __name__ == '__main__':
    build_reset()
    build_dump()
    covers()
