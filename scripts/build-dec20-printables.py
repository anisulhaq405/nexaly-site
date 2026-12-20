"""Build the Dec 20 2026 printables for four new free tool pages.

- 2027 planner covers (6 original designs) in US Letter, Half Letter and A5, plus an undated Letter set
- Dopamine menu template (blank + filled example) and half-page mini cards
- Price tags: boutique hang tags (regular + sale), consignment tags with a markdown schedule,
  and a 30-per-sheet price label layout (1 x 2-5/8 in labels, the common 5160 address-label size)
- Calibration certificate: blank PDF, filled fictional example PDF and an editable Word file

All artwork is drawn with reportlab primitives (no third-party images). The calibration certificate
fields follow NIST SOP 1 (Recommended Standard Operating Procedure for Calibration Certificate
Preparation, NIST IR 6969, 2019), which aligns with ISO/IEC 17025:2017 clause 7.8.

Usage: python3 scripts/build-dec20-printables.py
"""
import math
import random
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor, Inches
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A5, letter
from reportlab.lib.units import inch, mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

pdfmetrics.registerFont(TTFont('NX', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('NXBold', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
pdfmetrics.registerFont(TTFont('NXSerif', '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'))

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/downloads'
DOC_OUT = ROOT / 'downloads'
NAVY, TEAL, LINE, MUTED, SOFT = (HexColor('#193d48'), HexColor('#176d66'), HexColor('#c3d4ce'),
                                 HexColor('#4c6068'), HexColor('#eef4f2'))
HALF_LETTER = (5.5 * inch, 8.5 * inch)
CREDIT = 'Free printable from nexalyplanner.com'


def new(path, size, title):
    c = canvas.Canvas(str(path), pagesize=size)
    c.setTitle(title); c.setAuthor('NexalyPlanner'); c.setCreator('nexalyplanner.com')
    return c


def foot(c, w, text, y=16, size=6.5, color=MUTED):
    c.setFont('NX', size); c.setFillColor(color); c.drawCentredString(w / 2, y, text)


# ----------------------------------------------------------------------------------------------
# 1. Planner covers
# ----------------------------------------------------------------------------------------------
PALETTES = {
    'terrazzo': ('#f6efe6', ['#d98b6a', '#2f6f6a', '#e7c27d', '#8fb3a8', '#c55f4b'], '#2b2b2b'),
    'arches': ('#f3e9dc', ['#c96f4a', '#e0a46b', '#ead2a8', '#7d9a8c'], '#4a2f27'),
    'grid': ('#ffffff', ['#193d48'], '#193d48'),
    'botanical': ('#eef4f0', ['#3f6f5a', '#7fa58f', '#b7cfc0'], '#24463a'),
    'stripes': ('#fbf6ee', ['#e8b4a0', '#a9c5c0', '#f1d6a6', '#c7b8d8'], '#3a3550'),
    'waves': ('#13344a', ['#2f6c8f', '#4f8fb0', '#8cc0d6', '#d4e9f0'], '#ffffff'),
}


def bg(c, w, h, color):
    c.setFillColor(HexColor(color)); c.rect(0, 0, w, h, stroke=0, fill=1)


def draw_terrazzo(c, w, h, pal):
    rnd = random.Random(2027)
    for _ in range(int(w * h / 900)):
        c.setFillColor(HexColor(rnd.choice(pal[1])))
        x, y, r = rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(w * .008, w * .03)
        p = c.beginPath(); n = rnd.randint(5, 7); a0 = rnd.uniform(0, 6.28)
        for i in range(n):
            a = a0 + i * 2 * math.pi / n; rr = r * rnd.uniform(.6, 1.1)
            (p.moveTo if i == 0 else p.lineTo)(x + rr * math.cos(a), y + rr * math.sin(a))
        p.close(); c.drawPath(p, stroke=0, fill=1)


def draw_arches(c, w, h, pal):
    cx, base = w / 2, 0
    rmax = w * .62
    for i, col in enumerate(pal[1] * 2):
        r = rmax - i * rmax / 8
        if r <= 0: break
        c.setFillColor(HexColor(col)); c.circle(cx, base, r, stroke=0, fill=1)
    c.setFillColor(HexColor(pal[0])); c.circle(cx, base, rmax / 8, stroke=0, fill=1)


def draw_grid(c, w, h, pal):
    c.setStrokeColor(HexColor('#d5e1de')); c.setLineWidth(.4)
    step = w / 24
    x = 0
    while x <= w: c.line(x, 0, x, h); x += step
    y = 0
    while y <= h: c.line(0, y, w, y); y += step
    c.setFillColor(HexColor('#193d48')); c.rect(0, 0, w, h * .06, stroke=0, fill=1)


def leaf(c, x, y, length, angle, col):
    c.saveState(); c.translate(x, y); c.rotate(angle); c.setFillColor(HexColor(col))
    p = c.beginPath(); p.moveTo(0, 0)
    p.curveTo(length * .3, length * .22, length * .7, length * .22, length, 0)
    p.curveTo(length * .7, -length * .22, length * .3, -length * .22, 0, 0)
    c.drawPath(p, stroke=0, fill=1); c.restoreState()


def draw_botanical(c, w, h, pal):
    rnd = random.Random(7)
    for k, (sx, sy, ang) in enumerate([(w * .1, -h * .02, 62), (w * .85, -h * .03, 112), (w * .5, -h * .05, 88)]):
        length = h * (.55 if k < 2 else .38)
        c.setStrokeColor(HexColor(pal[1][0])); c.setLineWidth(max(1, w / 400))
        ex, ey = sx + length * math.cos(math.radians(ang)), sy + length * math.sin(math.radians(ang))
        c.line(sx, sy, ex, ey)
        for i in range(1, 9):
            t = i / 9; px, py = sx + (ex - sx) * t, sy + (ey - sy) * t
            L = w * .11 * (1 - t * .5)
            leaf(c, px, py, L, ang + 48, rnd.choice(pal[1])); leaf(c, px, py, L, ang - 48, rnd.choice(pal[1]))


def draw_stripes(c, w, h, pal):
    c.saveState(); c.translate(w / 2, h / 2); c.rotate(32)
    band = w / 9; x = -w * 1.5; i = 0
    while x < w * 1.5:
        c.setFillColor(HexColor(pal[1][i % len(pal[1])])); c.rect(x, -h * 1.5, band * .62, h * 3, stroke=0, fill=1)
        x += band; i += 1
    c.restoreState()


def draw_waves(c, w, h, pal):
    for k, col in enumerate(pal[1]):
        c.setFillColor(HexColor(col))
        p = c.beginPath(); base = h * (.34 - k * .075); p.moveTo(0, 0); p.lineTo(0, base)
        for i in range(0, 101):
            x = w * i / 100; p.lineTo(x, base + h * .025 * math.sin(i / 100 * 2 * math.pi * 1.5 + k))
        p.lineTo(w, 0); p.close(); c.drawPath(p, stroke=0, fill=1)


DESIGNS = [('terrazzo', draw_terrazzo, 'Terrazzo'), ('arches', draw_arches, 'Sunset arches'),
           ('grid', draw_grid, 'Minimal grid'), ('botanical', draw_botanical, 'Botanical'),
           ('stripes', draw_stripes, 'Pastel stripes'), ('waves', draw_waves, 'Ocean waves')]


def cover_page(c, w, h, key, fn, label, title, subtitle):
    pal = PALETTES[key]
    bg(c, w, h, pal[0]); fn(c, w, h, pal)
    ink = HexColor(pal[2])
    dark = key == 'waves'
    # title plate holds the title, subtitle and the name line so they stay readable on any pattern
    pw, ph = w * .74, h * .40
    px, py = (w - pw) / 2, h * .40
    c.setFillColor(HexColor('#13344a') if dark else white); c.setStrokeColor(ink); c.setLineWidth(max(.8, w / 500))
    c.roundRect(px, py, pw, ph, w * .02, stroke=1, fill=1)
    c.setFillColor(ink)
    size = w * (.17 if len(title) <= 4 else .115)
    c.setFont('NXSerif', size); c.drawCentredString(w / 2, py + ph * .55, title)
    c.setFont('NX', w * .04); c.drawCentredString(w / 2, py + ph * .38, subtitle.upper())
    c.setFont('NX', w * .024); c.drawString(px + pw * .08, py + ph * .19, 'This planner belongs to')
    c.setStrokeColor(ink); c.setLineWidth(.6); c.line(px + pw * .08, py + ph * .09, px + pw * .92, py + ph * .09)
    # footer strip
    fs = max(5.5, w * .012)
    c.setFillColor(HexColor('#13344a') if dark else white); c.rect(0, 0, w, fs * 2.6, stroke=0, fill=1)
    c.setFont('NX', fs); c.setFillColor(white if dark else MUTED)
    c.drawCentredString(w / 2, fs * .9, f'{label} cover  \u00b7  {CREDIT}')


def build_covers():
    sets = [('planner-covers-2027-letter.pdf', letter, '2027', 'Planner'),
            ('planner-covers-2027-half-letter.pdf', HALF_LETTER, '2027', 'Planner'),
            ('planner-covers-2027-a5.pdf', A5, '2027', 'Planner'),
            ('planner-covers-undated-letter.pdf', letter, 'Planner', 'My plans')]
    for name, size, title, sub in sets:
        c = new(OUT / name, size, f'Free printable planner covers ({name[:-4]})')
        w, h = size
        for key, fn, label in DESIGNS:
            cover_page(c, w, h, key, fn, label, title, sub if title == '2027' else 'Notes \u00b7 goals \u00b7 dates')
            c.showPage()
        c.save(); print(name)


# ----------------------------------------------------------------------------------------------
# 2. Dopamine menu
# ----------------------------------------------------------------------------------------------
MENU = [
    ('Appetizers', 'Quick boosts, 2\u201310 minutes', 5,
     ['Walk around the block', 'Play one favorite song loud', 'Make tea, drink it at the window',
      'Stretch for 5 minutes', 'Text a friend one funny thing']),
    ('Mains', 'Longer and more rewarding, 30+ minutes', 4,
     ['Bike ride or gym class', 'Cook a new recipe', 'One hour of a hobby (sketching, guitar)',
      'Call a family member']),
    ('Sides', 'Pair with a boring task', 4,
     ['Podcast while folding laundry', 'Playlist while doing invoices', 'Body-double video call for admin',
      'Nice pen + coffee for paperwork']),
    ('Desserts', 'Enjoy in moderation, set a timer', 3,
     ['Social media scroll (10 min timer)', 'One episode of a show', 'Online window-shopping (no cart)']),
    ('Specials', 'Occasional bigger treats to plan for', 3,
     ['Concert or live game', 'Day trip somewhere new', 'Weekend project or class']),
]


def menu_page(c, w, h, filled):
    c.setFillColor(HexColor('#fbf7f0')); c.rect(0, 0, w, h, stroke=0, fill=1)
    c.setStrokeColor(HexColor('#c56a4a')); c.setLineWidth(1.4); c.rect(24, 24, w - 48, h - 48)
    c.setLineWidth(.5); c.rect(29, 29, w - 58, h - 58)
    c.setFillColor(HexColor('#3a2a2a')); c.setFont('NXSerif', 30); c.drawCentredString(w / 2, h - 82, 'Dopamine Menu')
    c.setFont('NX', 9.5); c.setFillColor(MUTED)
    c.drawCentredString(w / 2, h - 100, 'Pick from the menu when a task feels impossible to start. Set a timer, then go back.')
    c.setFont('NX', 9); c.drawString(54, h - 124, 'Name:'); c.line(86, h - 126, 300, h - 126)
    c.drawString(320, h - 124, 'Date:'); c.line(350, h - 126, w - 54, h - 126)
    y = h - 156
    for title, hint, rows, examples in MENU:
        c.setFillColor(HexColor('#c56a4a')); c.setFont('NXSerif', 15); c.drawString(54, y, title)
        c.setFillColor(MUTED); c.setFont('NX', 8.5); c.drawString(54 + c.stringWidth(title, 'NXSerif', 15) + 10, y + 1, hint)
        c.drawRightString(w - 54, y + 1, 'minutes')
        y -= 8
        for i in range(rows):
            y -= 19
            c.setStrokeColor(LINE); c.setLineWidth(.6); c.line(70, y, w - 100, y); c.line(w - 90, y, w - 54, y)
            c.setFillColor(HexColor('#c56a4a')); c.circle(60, y + 4, 2.2, stroke=0, fill=1)
            if filled:
                c.setFillColor(HexColor('#2a3f4c')); c.setFont('NX', 10); c.drawString(72, y + 3, examples[i])
                mins = {'Appetizers': '5', 'Mains': '45', 'Sides': '\u2014', 'Desserts': '10', 'Specials': '1 day'}[title]
                c.drawCentredString(w - 72, y + 3, mins)
        y -= 26
    c.setFillColor(HexColor('#3a2a2a')); c.setFont('NXBold', 9); c.drawString(54, y + 4, 'House rules')
    c.setFont('NX', 8.5); c.setFillColor(MUTED)
    rules = ['1. Choose an appetizer before a dessert when you are stuck.', '2. Start a timer for the break and write the task you will return to:',
             '3. Swap anything that stops working. A menu is personal and changes over time.']
    for r in rules:
        y -= 13; c.drawString(54, y + 4, r)
    c.setStrokeColor(LINE); c.line(345, y + 17, w - 54, y + 17)
    if filled:
        c.setFillColor(HexColor('#2a3f4c')); c.setFont('NX', 9); c.drawString(349, y + 20, 'Send 3 overdue invoices')
    foot(c, w, ('Filled example (fictional)  \u00b7  ' if filled else '') + CREDIT + '  \u00b7  Not medical advice', y=34)


def build_menu():
    c = new(OUT / 'dopamine-menu-template.pdf', letter, 'Free dopamine menu template (blank and example)')
    w, h = letter
    menu_page(c, w, h, False); c.showPage(); menu_page(c, w, h, True); c.showPage(); c.save()
    # half-page cards: two per letter sheet, landscape halves
    c = new(OUT / 'dopamine-menu-mini-cards.pdf', letter, 'Dopamine menu mini cards (two per page)')
    for top in (True, False):
        pass
    oy_list = [h / 2, 0]
    for oy in oy_list:
        c.saveState(); c.translate(0, oy)
        cw, ch = w, h / 2
        c.setStrokeColor(HexColor('#c56a4a')); c.setDash(3, 3); c.rect(18, 12, cw - 36, ch - 24); c.setDash()
        c.setFillColor(HexColor('#3a2a2a')); c.setFont('NXSerif', 20); c.drawString(36, ch - 48, 'Dopamine Menu')
        c.setFont('NX', 8); c.setFillColor(MUTED); c.drawRightString(cw - 36, ch - 46, 'Keep by your desk or on the fridge')
        cols = [MENU[0], MENU[1], MENU[2], MENU[3]]
        colw = (cw - 72) / 4
        for i, (title, hint, rows, _) in enumerate(cols):
            x = 36 + i * colw
            c.setFillColor(HexColor('#c56a4a')); c.setFont('NXSerif', 12); c.drawString(x, ch - 78, title)
            c.setFillColor(MUTED); c.setFont('NX', 6.5); c.drawString(x, ch - 90, hint[:34])
            y = ch - 96
            c.setStrokeColor(LINE)
            for _ in range(8):
                y -= 22; c.line(x, y, x + colw - 14, y)
        foot(c, cw, CREDIT, y=20, size=6)
        c.restoreState()
    c.showPage(); c.save(); print('dopamine menu')


# ----------------------------------------------------------------------------------------------
# 3. Price tags
# ----------------------------------------------------------------------------------------------
def crop_marks(c, x, y, tw, th):
    c.setStrokeColor(HexColor('#9fb3ad')); c.setDash(2, 2); c.setLineWidth(.5); c.rect(x, y, tw, th); c.setDash()


def hang_tag(c, x, y, tw, th, sale=False, fill=None):
    crop_marks(c, x, y, tw, th)
    c.setStrokeColor(NAVY); c.setLineWidth(.7); c.circle(x + 16, y + th / 2, 5, stroke=1, fill=0)
    c.setFillColor(HexColor('#c56a4a') if sale else NAVY); c.rect(x + 30, y + th - 22, tw - 40, 14, stroke=0, fill=1)
    c.setFillColor(white); c.setFont('NXBold', 8)
    c.drawString(x + 36, y + th - 18, 'SALE' if sale else 'SHOP NAME ____________________')
    fx = x + 30
    c.setFillColor(NAVY); c.setFont('NX', 7.5); c.setStrokeColor(LINE)
    rows = [('Item', 'tw'), ('Size', 'h'), ('Color', 'h'), ('SKU', 'tw')]
    yy = y + th - 38
    for label, kind in rows:
        c.setFillColor(MUTED); c.drawString(fx, yy, label); c.line(fx + 30, yy - 2, x + tw - 12, yy - 2)
        if fill and label in fill:
            c.setFillColor(NAVY); c.drawString(fx + 33, yy, fill[label])
        yy -= 15
    if sale:
        c.setFillColor(MUTED); c.drawString(fx, yy - 4, 'Was $'); c.line(fx + 26, yy - 6, fx + 78, yy - 6)
        c.setFillColor(HexColor('#c56a4a')); c.setFont('NXBold', 11); c.drawString(fx + 92, yy - 5, 'Now $')
        c.setStrokeColor(HexColor('#c56a4a')); c.line(fx + 128, yy - 6, x + tw - 12, yy - 6)
        if fill:
            c.setFillColor(MUTED); c.setFont('NX', 8); c.drawString(fx + 30, yy - 4, fill['Was'])
            c.setFillColor(HexColor('#c56a4a')); c.setFont('NXBold', 11); c.drawString(fx + 132, yy - 5, fill['Now'])
    else:
        c.setFillColor(NAVY); c.setFont('NXBold', 13); c.drawString(fx, yy - 6, 'Price $')
        c.line(fx + 52, yy - 7, x + tw - 12, yy - 7)
        if fill:
            c.drawString(fx + 56, yy - 6, fill['Price'])


def build_hang_tags():
    w, h = letter
    tw, th = 3.5 * inch, 2 * inch
    mx, my = (w - 2 * tw) / 2, (h - 5 * th) / 2
    c = new(OUT / 'boutique-price-hang-tags.pdf', letter, 'Free printable boutique price hang tags')
    examples = [{'Item': 'Linen midi dress', 'Size': 'M', 'Color': 'Sage', 'SKU': 'DR-LIN-SG-M', 'Price': '68.00'},
                {'Item': 'Denim jacket', 'Size': 'L', 'Color': 'Indigo', 'SKU': 'JK-DEN-IN-L', 'Price': '84.00'}]
    for page in ('regular', 'sale', 'example'):
        for r in range(5):
            for col in range(2):
                x, y = mx + col * tw, my + r * th
                if page == 'regular': hang_tag(c, x, y, tw, th)
                elif page == 'sale': hang_tag(c, x, y, tw, th, sale=True)
                else:
                    if r % 2 == 0: hang_tag(c, x, y, tw, th, fill=examples[col])
                    else:
                        hang_tag(c, x, y, tw, th, sale=True,
                                 fill={'Item': 'Knit cardigan', 'Size': 'S', 'Color': 'Oat', 'SKU': 'CD-KNT-OT-S',
                                       'Was': '56.00', 'Now': '42.00'})
        foot(c, w, ('Filled examples (fictional)  \u00b7  ' if page == 'example' else '') +
             '10 tags per page, 3.5 x 2 in. Cut on the dashed lines, punch the circle, add string.  \u00b7  ' + CREDIT, y=14)
        c.showPage()
    c.save(); print('hang tags')


def consign_tag(c, x, y, tw, th, fill=None):
    crop_marks(c, x, y, tw, th)
    stub = th * .32
    c.setStrokeColor(HexColor('#9fb3ad')); c.setDash(1, 2); c.line(x, y + stub, x + tw, y + stub); c.setDash()
    c.setFillColor(TEAL); c.rect(x, y + th - 18, tw, 18, stroke=0, fill=1)
    c.setFillColor(white); c.setFont('NXBold', 8.5); c.drawString(x + 8, y + th - 13, 'CONSIGNMENT')
    c.setFont('NX', 7); c.drawRightString(x + tw - 8, y + th - 13, 'Date in ___/___/___')
    c.setFillColor(NAVY); c.setStrokeColor(LINE); c.setFont('NX', 7.5)
    yy = y + th - 32
    for label in ('Consignor #', 'Item #', 'Description'):
        c.setFillColor(MUTED); c.drawString(x + 8, yy, label); c.line(x + 62, yy - 2, x + tw - 8, yy - 2)
        if fill: c.setFillColor(NAVY); c.drawString(x + 65, yy, fill[label])
        yy -= 14
    c.setFillColor(NAVY); c.setFont('NXBold', 12); c.drawString(x + 8, yy - 4, 'Price $')
    c.line(x + 56, yy - 6, x + tw * .55, yy - 6)
    if fill: c.drawString(x + 60, yy - 4, fill['Price'])
    # markdown boxes
    c.setFont('NX', 6.5); c.setFillColor(MUTED)
    bx = x + tw * .60; c.drawString(bx, yy + 4, 'Markdown')
    for i, lab in enumerate(('Day 31: -25%', 'Day 61: -50%')):
        c.rect(bx, yy - 6 - i * 10, 6, 6); c.drawString(bx + 9, yy - 5 - i * 10, lab)
    # stub
    c.setFont('NX', 6.5); c.setFillColor(MUTED)
    c.drawString(x + 8, y + stub - 12, 'STORE STUB  Consignor # ________  Item # ________')
    c.drawString(x + 8, y + stub - 26, 'Sold $ ________  Date ___/___  Split ____ / ____ %')
    if fill:
        a = x + 8 + c.stringWidth('STORE STUB  Consignor # ', 'NX', 6.5)
        b = x + 8 + c.stringWidth('STORE STUB  Consignor # ________  Item # ', 'NX', 6.5)
        c.setFillColor(NAVY); c.drawString(a, y + stub - 11, fill['Consignor #']); c.drawString(b, y + stub - 11, fill['Item #'])


def build_consignment_tags():
    w, h = letter
    tw, th = 3.75 * inch, 2.5 * inch
    mx, my = (w - 2 * tw) / 2, (h - 4 * th) / 2
    c = new(OUT / 'consignment-price-tags.pdf', letter, 'Free printable consignment price tags with markdown schedule')
    ex = [{'Consignor #': 'C-104', 'Item #': '104-017', 'Description': 'Wool coat, navy, size 10', 'Price': '48.00'},
          {'Consignor #': 'C-221', 'Item #': '221-003', 'Description': 'Leather tote, brown', 'Price': '35.00'}]
    for page in ('blank', 'example'):
        for r in range(4):
            for col in range(2):
                consign_tag(c, mx + col * tw, my + r * th, tw, th, ex[col] if page == 'example' and r == 3 else None)
        foot(c, w, ('Top row filled (fictional)  \u00b7  ' if page == 'example' else '') +
             '8 tags per page, 3.75 x 2.5 in. Tear off the stub at the dotted line and keep it.  \u00b7  ' + CREDIT, y=14)
        c.showPage()
    c.save(); print('consignment tags')


def build_labels():
    w, h = letter
    lw, lh = 2.625 * inch, 1 * inch
    left, top, pitch = 0.1875 * inch, 0.5 * inch, 2.75 * inch
    c = new(OUT / 'price-labels-30-per-sheet.pdf', letter, 'Free printable price labels, 30 per sheet (1 x 2-5/8 in)')
    preset = ['0.25', '0.50', '1', '2', '3', '5', '8', '10', '15', '20']
    for page in ('blank', 'preset'):
        for r in range(10):
            for col in range(3):
                x = left + col * pitch; y = h - top - (r + 1) * lh
                c.setStrokeColor(HexColor('#dde6e3')); c.setLineWidth(.4); c.roundRect(x, y, lw, lh, 6)
                c.setFillColor(NAVY)
                if page == 'blank':
                    c.setFont('NX', 6.5); c.setFillColor(MUTED); c.drawString(x + 10, y + lh - 14, 'ITEM')
                    c.setStrokeColor(LINE); c.line(x + 34, y + lh - 16, x + lw - 10, y + lh - 16)
                    c.setFillColor(NAVY); c.setFont('NXBold', 15); c.drawString(x + 10, y + 16, '$')
                    c.line(x + 24, y + 14, x + lw - 10, y + 14)
                else:
                    c.setFont('NXBold', 26); c.drawCentredString(x + lw / 2, y + 26, '$' + preset[r])
                    c.setFont('NX', 6); c.setFillColor(MUTED); c.drawCentredString(x + lw / 2, y + 10, 'EACH')
        c.setFont('NX', 6); c.setFillColor(MUTED)
        c.drawCentredString(w / 2, 14, '30 labels, 1 x 2-5/8 in (5160-size address labels). Print at 100% / Actual size on plain paper first to check alignment.  \u00b7  ' + CREDIT)
        c.showPage()
    c.save(); print('labels')


# ----------------------------------------------------------------------------------------------
# 4. Calibration certificate
# ----------------------------------------------------------------------------------------------
CERT_EXAMPLE = {
    'Certificate No.': 'CAL-2027-0142', 'Page': '1 of 1',
    'Laboratory': 'Northfield Fabrication Ltd., in-house metrology bench, 18 Mill Road, Springfield',
    'Customer': 'Northfield Fabrication Ltd., Assembly line 2 (internal)',
    'Instrument': 'Digital caliper, 0\u2013150 mm, resolution 0.01 mm',
    'Manufacturer / model': 'Generic, model DC-150', 'Serial / asset ID': 'SN 22-0871 / Asset CAL-031',
    'Condition on receipt': 'Clean, jaws undamaged, battery replaced',
    'Date received': '2027-01-11', 'Date calibrated': '2027-01-12', 'Date issued': '2027-01-12',
    'Method': 'In-house procedure WI-CAL-04 rev. C (outside jaws against gauge blocks)',
    'Location / environment': 'Metrology bench, 20.1 \u00b0C \u00b1 0.5 \u00b0C, 44 % RH',
    'Reference standards': 'Gauge block set, grade 1, ID GB-07, calibration cert. LAB-55821, due 2027-06-30',
    'Traceability': 'Measurements are traceable to the SI through the reference standards listed, which are calibrated by an accredited laboratory.',
    'Uncertainty': 'Expanded uncertainty U = 0.012 mm, coverage factor k = 2 (approx. 95 % confidence).',
    'Decision rule': 'Pass if |error| \u2264 tolerance (simple acceptance; uncertainty not subtracted from the tolerance).',
    'Performed by': 'J. Rivera, Metrology Technician', 'Approved by': 'A. Chen, Quality Manager',
}
CERT_ROWS = [('0.00', '0.00', '0.00', '0.00', '\u00b10.03', 'Pass'), ('25.00', '25.01', '25.01', '+0.01', '\u00b10.03', 'Pass'),
             ('50.00', '50.01', '50.01', '+0.01', '\u00b10.03', 'Pass'), ('100.00', '100.04', '100.02', '+0.02', '\u00b10.03', 'Pass'),
             ('150.00', '150.05', '150.02', '+0.02', '\u00b10.03', 'Pass')]
CERT_FIELDS_TOP = ['Certificate No.', 'Page', 'Laboratory', 'Customer']
CERT_FIELDS_ITEM = ['Instrument', 'Manufacturer / model', 'Serial / asset ID', 'Condition on receipt',
                    'Date received', 'Date calibrated', 'Date issued']
CERT_FIELDS_METHOD = ['Method', 'Location / environment', 'Reference standards']


def cert_pdf(path, filled):
    w, h = letter
    c = new(path, letter, 'Calibration certificate ' + ('example (fictional)' if filled else 'template'))
    V = (lambda k: CERT_EXAMPLE.get(k, '')) if filled else (lambda k: '')
    m = 44
    c.setFillColor(NAVY); c.rect(0, h - 70, w, 70, stroke=0, fill=1)
    c.setFillColor(white); c.setFont('NXSerif', 22); c.drawString(m, h - 44, 'Calibration Certificate')
    c.setFont('NX', 8.5); c.drawRightString(w - m, h - 36, 'Certificate No. ' + (V('Certificate No.') or '________________'))
    c.drawRightString(w - m, h - 50, 'Page ' + (V('Page') or '___ of ___'))
    y = h - 92

    def section(title):
        nonlocal y
        c.setFillColor(TEAL); c.setFont('NXBold', 9.5); c.drawString(m, y, title.upper()); y -= 6
        c.setStrokeColor(TEAL); c.setLineWidth(.8); c.line(m, y, w - m, y); y -= 14

    def field(label, value, width=None, x=None, newline=True, lw=118):
        nonlocal y
        x = m if x is None else x; width = (w - m - x) if width is None else width
        c.setFillColor(MUTED); c.setFont('NX', 7.8); c.drawString(x, y, label)
        c.setStrokeColor(LINE); c.setLineWidth(.5); c.line(x + lw, y - 2, x + width, y - 2)
        if value:
            c.setFillColor(NAVY); c.setFont('NX', 7.8 if len(value) < 95 else 6.8); c.drawString(x + lw + 3, y, value)
        if newline: y -= 16

    section('1. Laboratory and customer')
    field('Laboratory name / address', V('Laboratory')); field('Customer name / contact', V('Customer'))
    section('2. Item calibrated')
    for k in CERT_FIELDS_ITEM[:4]: field(k, V(k))
    half = (w - 2 * m) / 3
    for i, k in enumerate(CERT_FIELDS_ITEM[4:]):
        field(k, V(k), width=half - 10, x=m + i * half, newline=(i == 2), lw=72)
    section('3. Method, conditions and standards')
    for k in CERT_FIELDS_METHOD: field(k, V(k))
    section('4. Results (units: mm)')
    heads = ['Nominal / reference', 'As found', 'As left', 'Error (as left)', 'Tolerance', 'Result']
    colw = (w - 2 * m) / len(heads)
    c.setFillColor(SOFT); c.rect(m, y - 6, w - 2 * m, 18, stroke=0, fill=1)
    c.setFillColor(NAVY); c.setFont('NXBold', 7.6)
    for i, hd in enumerate(heads): c.drawCentredString(m + colw * i + colw / 2, y, hd)
    y -= 8
    for r in range(6):
        y -= 17
        c.setStrokeColor(LINE); c.line(m, y - 5, w - m, y - 5)
        for i in range(len(heads) + 1): c.line(m + colw * i, y - 5, m + colw * i, y + 12)
        if filled and r < len(CERT_ROWS):
            c.setFillColor(NAVY); c.setFont('NX', 8)
            for i, v in enumerate(CERT_ROWS[r]): c.drawCentredString(m + colw * i + colw / 2, y, v)
    y -= 22
    field('Measurement uncertainty', V('Uncertainty')); field('Decision rule (if pass/fail stated)', V('Decision rule'), lw=150)
    field('Adjustment or repair made', 'Adjusted per manufacturer instructions; jaws cleaned. As-left results after adjustment.' if filled else '')
    section('5. Traceability and statements')
    c.setFillColor(NAVY); c.setFont('NX', 7.4)
    stmts = [V('Traceability') or 'Traceability: ____________________________________________________________________________',
             'The results in this certificate relate only to the item calibrated, at the time and conditions stated.',
             'This certificate shall not be reproduced except in full without the written approval of the laboratory.']
    for s in stmts: c.drawString(m, y, s); y -= 12
    y -= 8
    section('6. Authorization')
    field('Calibrated by (name, title)', V('Performed by'), lw=150)
    field('Authorized signatory (name, title)', V('Approved by'), lw=150)
    y -= 10
    for i in range(2):
        x = m + i * (w - 2 * m) / 2
        c.setFillColor(MUTED); c.setFont('NX', 7.8); c.drawString(x, y, 'Signature' if i == 0 else 'Signature (authorized)')
        c.setStrokeColor(LINE); c.line(x + 100, y - 2, x + (w - 2 * m) / 2 - 12, y - 2)
    c.setFont('NX', 6.6); c.setFillColor(MUTED)
    c.drawString(m, 44, ('Fictional example for illustration. ' if filled else '') +
                 'Fields follow NIST SOP 1 (Calibration Certificate Preparation, 2019).')
    c.drawString(m, 34, 'A certificate issued in-house is not an accredited ISO/IEC 17025 certificate unless your lab holds that accreditation.')
    c.drawString(m, 24, 'End of certificate  \u00b7  ' + CREDIT)
    c.showPage(); c.save(); print(path.name)


def cert_docx(path):
    d = Document()
    for s in d.sections:
        s.left_margin = s.right_margin = Inches(.7); s.top_margin = s.bottom_margin = Inches(.6)
    st = d.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(10)
    t = d.add_paragraph(); r = t.add_run('Calibration Certificate'); r.bold = True; r.font.size = Pt(20)
    r.font.color.rgb = RGBColor(0x19, 0x3d, 0x48)
    p = d.add_paragraph('Certificate No.: ____________      Page ___ of ___')
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT

    def table(title, labels):
        h = d.add_paragraph(); hr = h.add_run(title.upper()); hr.bold = True; hr.font.color.rgb = RGBColor(0x17, 0x6d, 0x66)
        tb = d.add_table(rows=len(labels), cols=2); tb.style = 'Table Grid'
        for i, lab in enumerate(labels):
            tb.cell(i, 0).text = lab; tb.cell(i, 0).width = Inches(2.1); tb.cell(i, 1).width = Inches(4.9)
        d.add_paragraph()

    table('1. Laboratory and customer', ['Laboratory name and address', 'Calibration location (if not the lab)',
                                          'Customer name and contact'])
    table('2. Item calibrated', CERT_FIELDS_ITEM)
    table('3. Method, conditions and standards', CERT_FIELDS_METHOD + ['Deviations agreed with customer'])
    h = d.add_paragraph(); hr = h.add_run('4. RESULTS (state units)'); hr.bold = True; hr.font.color.rgb = RGBColor(0x17, 0x6d, 0x66)
    heads = ['Nominal / reference', 'As found', 'As left', 'Error', 'Tolerance', 'Pass / Fail']
    tb = d.add_table(rows=7, cols=len(heads)); tb.style = 'Table Grid'
    for i, hd in enumerate(heads):
        tb.cell(0, i).text = hd; tb.cell(0, i).paragraphs[0].runs[0].bold = True
    d.add_paragraph()
    table('Uncertainty and conformity', ['Expanded uncertainty (U, units)', 'Coverage factor k / confidence',
                                         'Decision rule (if pass/fail stated)', 'Adjustment or repair made'])
    h = d.add_paragraph(); hr = h.add_run('5. TRACEABILITY AND STATEMENTS'); hr.bold = True; hr.font.color.rgb = RGBColor(0x17, 0x6d, 0x66)
    d.add_paragraph('Traceability: Measurements are traceable to the SI through the reference standards listed above. '
                    '[Edit to match your standards and their calibration certificates.]')
    d.add_paragraph('The results in this certificate relate only to the item calibrated, at the time and conditions stated.')
    d.add_paragraph('This certificate shall not be reproduced except in full without the written approval of the laboratory.')
    table('6. Authorization', ['Calibrated by (name, title)', 'Signature', 'Authorized signatory (name, title)', 'Signature'])
    n = d.add_paragraph('End of certificate. Template from nexalyplanner.com. Fields follow NIST SOP 1 (Calibration Certificate '
                        'Preparation, 2019). An in-house certificate is not an accredited ISO/IEC 17025 certificate.')
    n.runs[0].font.size = Pt(8)
    d.core_properties.title = 'Calibration certificate template'; d.core_properties.author = 'NexalyPlanner'
    d.save(path); print(path.name)


if __name__ == '__main__':
    build_covers(); build_menu(); build_hang_tags(); build_consignment_tags(); build_labels()
    cert_pdf(OUT / 'calibration-certificate-template.pdf', False)
    cert_pdf(OUT / 'calibration-certificate-example.pdf', True)
    cert_docx(DOC_OUT / 'calibration-certificate-template.docx')
