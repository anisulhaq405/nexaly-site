"""Render feature images for the 4 new pages of 27 Dec 2026 (headless Chrome, site fonts).
Each image shows the printable or worked example from its page.
Usage: python3 scripts/build-dec27-new-covers.py
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('c22', ROOT / 'scripts/build-dec22-covers.py')
c22 = importlib.util.module_from_spec(spec); spec.loader.exec_module(c22)
cv, HEAD, theme, head = c22.cv, c22.HEAD, c22.theme, c22.head


def catering():
    rows = [('Food (ingredients)', '$8.00'), ('Waste allowance 8%', '$0.64'), ('Labor', '$8.00'), ('Rentals + delivery', '$2.50'),
            ('Overhead 12%', '$2.30'), ('Profit 15%', '$3.22')]
    tr = ''.join(f'<tr><td>{a}</td><td>{b}</td></tr>' for a, b in rows)
    css = HEAD + theme('#f6f1ea', '#c56a4a', '#2f2620') + """.head{width:470px}h1{font-size:60px}.card{right:60px;top:60px;width:560px}table{width:100%;border-collapse:collapse;font:500 23px Inter}td{padding:14px 24px;border-bottom:1px solid #eee4d8;color:#2f2620}td:last-child{text-align:right;font-weight:700}
.total{position:absolute;right:60px;bottom:60px;width:560px;background:#2f2620;color:#fff;border-radius:12px;padding:20px 26px;font:600 22px Inter}.total b{color:#ffd9a8;font:800 40px Inter;display:block}
.styles{position:absolute;left:620px;top:120px;width:310px;display:flex;flex-direction:column;gap:14px}.styles div{background:#fff;border-left:6px solid #c56a4a;border-radius:8px;padding:12px 16px;font:600 19px Inter;color:#2f2620}.styles span{display:block;font:500 16px Inter;color:#6b5a4c}"""
    st = ''.join(f'<div>{a}<span>{b}</span></div>' for a, b in [('Drop-off', '$15–$30'), ('Buffet', '$25–$65'), ('Plated', '$50–$120'), ('Food truck', '$20–$40')])
    body = head('Guide + worked example', 'Catering pricing', 'per person', 'How to cost a menu, set a price per head and quote buffet, plated and drop-off events.',
                ['Formula + example', '2026 price ranges']) + \
        f"<div class='styles'>{st}</div><div class='card'><div class='bar' style='background:#2f2620'>Price per guest · buffet for 80</div><table>{tr}</table></div><div class='total'>Price per person<b>$24.66 → quote $25</b></div>"
    return css, body


def adhd():
    key = [('#e8907a', 'Must do'), ('#7fb3d5', 'Appointment'), ('#9bcf9b', 'Routine'), ('#f2cf73', 'Break'), ('#c9b3e0', 'Buffer')]
    days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri']
    blocks = {0: [(0, 1, 2), (1, 3, 0), (4, 1, 3)], 1: [(1, 1, 4), (2, 1, 1), (5, 2, 0)], 2: [(0, 1, 2), (3, 2, 0), (6, 1, 2)],
              3: [(2, 2, 0), (4, 1, 1), (6, 1, 3)], 4: [(1, 2, 3), (5, 1, 0)]}
    cols = ''
    for d, name in enumerate(days):
        bl = ''.join(f"<i style='top:{40 + s * 52}px;height:{n * 52 - 6}px;background:{key[k][0]}'></i>" for s, n, k in blocks[d])
        cols += f"<div class='d'><b>{name}</b>{bl}</div>"
    css = HEAD + theme('#eef2f8', '#5b6fb5', '#24305e') + """.card{right:60px;top:60px;width:880px;height:470px}.week{display:grid;grid-template-columns:repeat(5,1fr)}
.d{position:relative;height:420px;border-right:1px solid #e1e6ef;background:repeating-linear-gradient(#fff 0 51px,#e8ecf3 51px 52px);background-position:0 40px}.d b{display:block;text-align:center;font:700 20px Inter;color:#24305e;padding:8px 0;background:#fff}
.d i{position:absolute;left:8px;right:8px;border-radius:8px}.keys{position:absolute;right:60px;bottom:60px;display:flex;gap:12px}.keys span{display:flex;align-items:center;gap:8px;font:600 18px Inter;color:#24305e;background:#fff;padding:10px 14px;border-radius:10px}.keys i{width:22px;height:22px;border-radius:5px;display:inline-block}"""
    ks = ''.join(f"<span><i style='background:{c}'></i>{n}</span>" for c, n in key)
    body = head('Free printable PDF', 'ADHD visual', 'calendar', 'Colour-coded weekly, daily and monthly pages that make time visible.',
                ['5 pages · undated', 'Now / Next / Later page']) + \
        f"<div class='card'><div class='bar' style='background:#24305e'>Weekly visual planner</div><div class='week'>{cols}</div></div><div class='keys'>{ks}</div>"
    return css, body


def ap():
    rows = [('Harbor Paper', '$640', '', '', ''), ('Northline Utilities', '', '$312', '', ''), ('Greenfield Pack.', '', '', '$1,450', ''),
            ('Metro Courier', '', '', '$230', ''), ('Sunrise Print', '', '', '', '$185')]
    tr = ''.join('<tr>' + ''.join(f'<td>{x}</td>' for x in r) + '</tr>' for r in rows)
    css = HEAD + theme('#eaf4ef', '#176d66', '#173a33') + """.card{right:60px;top:60px;width:900px}table{width:100%;border-collapse:collapse;font:500 21px Inter}th{background:#e6f0ed;padding:12px;font:700 17px Inter;color:#193d48;text-align:right}th:first-child,td:first-child{text-align:left}
td{padding:13px 14px;border-bottom:1px solid #dfe9e5;color:#193d48;text-align:right;font-weight:650}td:nth-child(4){color:#c56a4a}td:nth-child(5){color:#a33b2b}
.tot{position:absolute;right:60px;bottom:60px;display:flex;gap:14px}.tot div{background:#193d48;color:#fff;border-radius:12px;padding:14px 22px;font:500 17px Inter}.tot b{display:block;font:800 30px Inter;color:#ffd9a8}"""
    th = '<tr><th>Vendor</th><th>Current</th><th>1–30</th><th>31–60</th><th>90+</th></tr>'
    body = head('Free Excel template', 'Accounts payable', 'aging template', 'See which bills are due, which are late and which vendor to call first.',
                ['Auto buckets from due date', 'By-vendor summary']) + \
        f"<div class='card'><div class='bar'>AP aging report · Jan 31, 2027</div><table>{th}{tr}</table></div><div class='tot'><div>Total owed<b>$3,237</b></div><div>Past due<b>$2,597</b></div><div>Over 90 days<b>$185</b></div></div>"
    return css, body


def logistics():
    items = [('Venue floor plan and load-in door', True), ('Vendor delivery times sent', True), ('Parking and shuttle plan', True),
             ('AV tested: mics, screen, Wi-Fi', False), ('Run of show printed', False), ('Load-out and rentals check', False)]
    li = ''.join(f"<li><i class='{'on' if d else ''}'></i>{t}</li>" for t, d in items)
    css = HEAD + theme('#f1eef6', '#7a4f9a', '#2e2340') + """.card{right:60px;top:60px;width:560px}ul{list-style:none;margin:0;padding:10px 26px}li{display:flex;align-items:center;gap:16px;padding:14px 0;border-bottom:1px solid #ebe5f1;font:600 21px Inter;color:#2e2340}
li i{width:26px;height:26px;border:3px solid #2e2340;border-radius:5px;flex:none}li i.on{background:#7a4f9a;border-color:#7a4f9a}
.sched{position:absolute;left:600px;top:110px;width:330px;display:flex;flex-direction:column;gap:12px}.sched div{background:#fff;border-radius:10px;padding:12px 16px;font:600 18px Inter;color:#2e2340;border-left:6px solid #7a4f9a}.sched b{color:#7a4f9a;margin-right:8px}"""
    sc = ''.join(f'<div><b>{t}</b>{x}</div>' for t, x in [('7:30', 'Rentals arrive'), ('8:30', 'AV setup'), ('10:00', 'Caterer'), ('11:00', 'Florist'), ('22:00', 'Load-out')])
    body = head('Free printable PDF + Excel', 'Event logistics', 'checklist', 'Venue, vendors, deliveries, transport, AV, run of show and load-out in one list.',
                ['Timeline from 8 weeks out', 'Delivery schedule sheet']) + \
        f"<div class='sched'>{sc}</div><div class='card'><div class='bar' style='background:#2e2340'>Logistics checklist</div><ul>{li}</ul></div>"
    return css, body


TARGETS = [(catering, 'catering-pricing-per-person-20261227.jpg'), (adhd, 'adhd-visual-calendar-printable-20261227.jpg'),
           (ap, 'accounts-payable-aging-template-20261227.jpg'), (logistics, 'event-logistics-checklist-20261227.jpg')]

if __name__ == '__main__':
    import sys
    for fn, name in TARGETS:
        if len(sys.argv) > 1 and fn.__name__ not in sys.argv[1:]:
            continue
        css, body = fn()
        cv.render(css, body, f'images/journal/{name}', (1600, 900))
