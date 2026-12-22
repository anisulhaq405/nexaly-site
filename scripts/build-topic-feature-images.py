"""Render topic-specific feature images for the Dec 2026 journal and guide pages.

Each page gets its own original cover drawn from the page's real content
(dates, holidays, comparison rows, worked example numbers). Rendered with
headless Chrome from HTML so the site fonts (Fraunces + Inter) are used.

Usage: python3 scripts/build-topic-feature-images.py [cover_function ...]
"""
import calendar
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
FONTS = (ROOT / "assets/fonts").as_uri()
CHROME = shutil.which("google-chrome") or shutil.which("chromium") or "chromium"

BASE_CSS = f"""
@font-face{{font-family:Fraunces;src:url({FONTS}/fraunces-normal-latin.woff2) format('woff2');font-weight:100 900}}
@font-face{{font-family:Inter;src:url({FONTS}/inter-normal-latin.woff2) format('woff2');font-weight:100 900}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1600px;height:900px;overflow:hidden}}
body{{font-family:Inter,sans-serif;color:#1f2f36;-webkit-font-smoothing:antialiased}}
.kick{{font:700 17px/1 Inter;letter-spacing:.16em;text-transform:uppercase}}
h1{{font-family:Fraunces,serif;font-weight:650;letter-spacing:-.02em}}
.pill{{display:inline-block;padding:9px 16px;border-radius:999px;font:600 16px/1 Inter}}
"""

HOLIDAYS_2027 = {
    (1, 1): "New Year's Day", (1, 18): "MLK Jr. Day", (2, 15): "Washington's Birthday",
    (5, 31): "Memorial Day", (6, 19): "Juneteenth", (7, 4): "Independence Day",
    (9, 6): "Labor Day", (10, 11): "Columbus Day", (11, 11): "Veterans Day",
    (11, 25): "Thanksgiving", (12, 25): "Christmas Day",
}


def mini_month(m):
    cal = calendar.Calendar(firstweekday=6)
    cells = []
    for d in cal.itermonthdays(2027, m):
        if d == 0:
            cells.append("<i></i>")
        else:
            cls = ' class="h"' if (m, d) in HOLIDAYS_2027 else ""
            cells.append(f"<i{cls}>{d}</i>")
    return (f'<div class="mm"><b>{calendar.month_name[m]}</b>'
            '<div class="g">' + "".join(f"<s>{x}</s>" for x in "SMTWTFS") + "".join(cells) + "</div></div>")


def monthly_2027():
    cal = calendar.Calendar(firstweekday=6)
    jan = []
    for d in cal.itermonthdays(2027, 1):
        if d == 0:
            jan.append('<div class="c e"></div>')
        else:
            hol = HOLIDAYS_2027.get((1, d), "")
            cls = "c hol" if hol else "c"
            jan.append(f'<div class="{cls}"><span>{d}</span>{f"<em>{hol}</em>" if hol else ""}</div>')
    months = "".join(mini_month(m) for m in range(2, 13))
    css = """
body{background:#f1ebe0}
.left{position:absolute;left:80px;top:78px;width:560px}
.kick{color:#1f6a5c}
h1{font-size:84px;line-height:.98;margin:22px 0 22px;color:#173a44}
h1 span{color:#1f6a5c}
p{font-size:24px;line-height:1.45;color:#46575c;max-width:520px}
.facts{margin-top:34px;display:grid;gap:14px}
.facts div{display:flex;align-items:center;gap:14px;font:600 21px Inter;color:#22424a}
.facts b{width:42px;height:42px;border-radius:12px;background:#1f6a5c;color:#fff;display:grid;place-items:center;font:700 18px Inter}
.sheet{position:absolute;left:690px;top:70px;width:520px;height:760px;background:#fff;border-radius:10px;box-shadow:0 30px 60px rgba(60,40,10,.18);padding:34px 30px;transform:rotate(-2deg)}
.sheet h2{font:650 40px Fraunces;color:#173a44}
.sheet .sub{font:500 14px Inter;color:#6b7a7e;margin:6px 0 16px}
.grid{display:grid;grid-template-columns:repeat(7,1fr);gap:4px}
.dh{font:700 12px Inter;color:#1f6a5c;text-align:center;padding:4px 0}
.c{height:82px;border:1px solid #dfe6e3;border-radius:6px;padding:6px;font:600 15px Inter;color:#22424a;position:relative}
.c.e{border-color:transparent;background:#f7f5f0}
.c.hol{background:#e3f1ec;border-color:#9cc9b9}
.c em{position:absolute;left:5px;right:4px;bottom:5px;font:600 10.5px/1.15 Inter;font-style:normal;color:#1f6a5c}
.pri{margin-top:16px;border-top:2px solid #1f6a5c;padding-top:10px;font:700 14px Inter;color:#173a44}
.pri i{display:block;height:22px;border-bottom:1px solid #dfe6e3}
.year{position:absolute;right:56px;top:96px;width:300px;height:708px;background:#fffdf8;border-radius:10px;box-shadow:0 18px 40px rgba(60,40,10,.14);padding:18px 16px;display:grid;grid-template-columns:1fr 1fr;gap:10px 12px;transform:rotate(2.2deg)}
.mm b{display:block;font:700 12px Inter;color:#1f6a5c;margin-bottom:3px}
.mm .g{display:grid;grid-template-columns:repeat(7,1fr);gap:1px}
.mm s,.mm i{font:500 8.5px/13px Inter;text-align:center;text-decoration:none;font-style:normal;color:#40555b}
.mm s{color:#93a3a6;font-weight:700}
.mm i.h{background:#cfe7de;border-radius:50%;color:#0f4f42;font-weight:700}
.tag{position:absolute;left:80px;bottom:62px;font:600 18px Inter;color:#7a6a52}
"""
    body = f"""
<div class="left"><div class="kick">Free printable PDF · 13 pages</div>
<h1>2027 <span>Monthly</span> Planner</h1>
<p>Every month dated Sunday-first, with the 11 US federal holidays printed in the grid.</p>
<div class="facts"><div><b>12</b>dated monthly pages</div><div><b>1</b>year-at-a-glance page</div><div><b>11</b>federal holidays labeled</div></div></div>
<div class="sheet"><h2>January 2027</h2><div class="sub">Starts on a Friday · New Year's Day + MLK Jr. Day</div>
<div class="grid">{''.join(f'<div class="dh">{d}</div>' for d in ['Sun','Mon','Tue','Wed','Thu','Fri','Sat'])}{''.join(jan)}</div>
<div class="pri">Top 3 priorities this month<i></i><i></i><i></i></div></div>
<div class="year">{months}</div>
<div class="tag">nexalyplanner.com/journal/monthly-planner-2027</div>
"""
    return css, body


def weekly_2027():
    days = [("Sun", 3), ("Mon", 4), ("Tue", 5), ("Wed", 6), ("Thu", 7), ("Fri", 8), ("Sat", 9)]
    blocks = {"Mon": [(1, 2, "9:00 Team call", "#2f5d8a")], "Wed": [(5, 2, "16:00 School pickup", "#a0612b")],
              "Fri": [(2, 3, "12:00 Client deadline", "#7a3d5c")], "Tue": [(1, 3, "Draft proposal", "#cfdcea")],
              "Thu": [(4, 2, "Review numbers", "#cfdcea")]}
    cols = []
    for name, d in days:
        bl = "".join(
            f'<div class="blk" style="top:{12+s*44}px;height:{h*44-8}px;background:{c};color:{"#fff" if c[1] in "2a7" else "#22405e"}">{t}</div>'
            for s, h, t, c in blocks.get(name, []))
        cols.append(f'<div class="col"><div class="dh">{name} Jan {d}</div><div class="lines">{bl}</div></div>')
    strip = "".join(
        f'<i class="{"h" if w in (1,4,8,23,25,28,37,42,46,48,52) else ""}{" on" if w == 2 else ""}"></i>' for w in range(1, 54))
    css = """
body{background:#eef2f6}
.kick{color:#2f5d8a}
.top{position:absolute;left:80px;top:66px;right:80px;display:flex;justify-content:space-between;align-items:flex-end}
h1{font-size:76px;line-height:1;color:#18324a}
h1 span{color:#2f5d8a}
.right{text-align:right;font:500 22px/1.45 Inter;color:#4a5d6c}
.right b{font:700 54px Fraunces;color:#2f5d8a;display:block}
.sheet{position:absolute;left:80px;top:250px;width:1440px;height:520px;background:#fff;border-radius:14px;box-shadow:0 24px 50px rgba(20,40,70,.14);padding:26px 30px;display:flex;gap:24px}
.cols{flex:1;display:grid;grid-template-columns:repeat(7,1fr);border:1px solid #d5dfe8;border-radius:8px;overflow:hidden}
.col{border-right:1px solid #d5dfe8}.col:last-child{border-right:0}
.dh{background:#e8f0f7;font:700 17px Inter;color:#23476b;padding:12px 12px}
.lines{position:relative;height:410px;background:repeating-linear-gradient(#fff 0 43px,#e6edf3 43px 44px)}
.blk{position:absolute;left:8px;right:8px;border-radius:7px;padding:8px 9px;font:600 14px/1.2 Inter}
.side{width:330px;display:flex;flex-direction:column;gap:16px}
.box h3{font:700 18px Inter;color:#2f5d8a;margin-bottom:8px}
.box p{font:500 16px Inter;color:#2b3e4f;padding:7px 0;border-bottom:1px solid #e1e8ef}
.box p::before{content:"";display:inline-block;width:14px;height:14px;border:2px solid #2f5d8a;border-radius:4px;margin-right:10px;vertical-align:-2px}
.strip{position:absolute;left:80px;right:80px;bottom:44px;display:flex;align-items:center;gap:18px;font:600 17px Inter;color:#4a5d6c}
.weeks{flex:1;display:grid;grid-template-columns:repeat(53,1fr);gap:4px}
.weeks i{height:26px;border-radius:4px;background:#cdd9e5}
.weeks i.h{background:#e2a86b}
.weeks i.on{background:#2f5d8a}
.leg{display:flex;gap:14px}.leg span::before{content:"";display:inline-block;width:14px;height:14px;border-radius:3px;margin-right:6px;vertical-align:-2px;background:var(--c)}
"""
    body = f"""
<div class="top"><div><div class="kick">Free printable PDF · Sunday to Saturday</div><h1>2027 <span>Weekly</span> Planner</h1></div>
<div class="right"><b>53 weeks</b>Dec 27, 2026 to Jan 1, 2028</div></div>
<div class="sheet"><div class="cols">{''.join(cols)}</div>
<div class="side"><div class="box"><h3>Top 3 outcomes</h3><p>Send client proposal</p><p>Book Q1 review</p><p>Clear inbox backlog</p></div>
<div class="box"><h3>Carry forward</h3><p>Order printer paper</p><p>Update price list</p></div>
<div class="box"><h3>Weekly review</h3><p>What moves to next week?</p></div></div></div>
<div class="strip"><span>Week 2 of 53</span><div class="weeks">{strip}</div>
<div class="leg"><span style="--c:#e2a86b">Holiday week</span></div></div>
"""
    return css, body


def consignment():
    types = [
        ("Spreadsheet", "Free", "Under ~100 items, one person", "No ownership lock", "#5d7a4a",
         '<rect x="8" y="10" width="48" height="44" rx="5"/><path d="M8 24h48M8 38h48M26 10v44M42 10v44"/>'),
        ("Offline app", "One-time fee", "Small shops with a card reader", "You back up the data", "#2f6f73",
         '<rect x="6" y="12" width="52" height="34" rx="4"/><path d="M22 54h20M32 46v8"/><path d="M24 29l6 6 11-12"/>'),
        ("Cloud software", "Monthly plan", "Consignor portals, online access", "Ongoing cost, vendor holds data", "#5b4a8a",
         '<path d="M18 46h30a11 11 0 0 0 0-22 15 15 0 0 0-29-3A12 12 0 0 0 18 46z"/>'),
        ("POS add-on", "Monthly + card fees", "Multi-register stores", "Split rules vary by plan", "#8a4a3d",
         '<rect x="10" y="8" width="44" height="30" rx="4"/><rect x="6" y="38" width="52" height="16" rx="3"/><path d="M18 20h28M18 28h16"/>'),
    ]
    cards = "".join(f"""<div class="card" style="--c:{c}"><svg viewBox="0 0 64 64">{svg}</svg>
<h3>{n}</h3><div class="cost">{cost}</div><dl><dt>Best for</dt><dd>{best}</dd><dt>Watch out</dt><dd>{watch}</dd></dl></div>"""
                    for n, cost, best, watch, c, svg in types)
    css = """
body{background:#f4efe8}
.head{position:absolute;left:80px;top:62px;right:80px}
.kick{color:#7b3f55}
h1{font-size:70px;line-height:1.02;color:#2c1f2b;margin-top:16px;max-width:1150px}
h1 span{color:#7b3f55}
.cards{position:absolute;left:80px;right:80px;top:300px;display:grid;grid-template-columns:repeat(4,1fr);gap:24px}
.card{background:#fff;border-radius:18px;padding:26px 24px 24px;border-top:8px solid var(--c);box-shadow:0 16px 36px rgba(60,30,40,.10);height:380px}
.card svg{width:58px;height:58px;fill:none;stroke:var(--c);stroke-width:3.4;stroke-linecap:round;stroke-linejoin:round}
.card h3{font:650 31px Fraunces;color:#2c1f2b;margin:14px 0 10px}
.cost{display:inline-block;background:color-mix(in srgb,var(--c) 14%,#fff);color:var(--c);font:700 16px Inter;padding:7px 12px;border-radius:999px}
dl{margin-top:20px}dt{font:700 13px Inter;letter-spacing:.1em;text-transform:uppercase;color:#8b7d85;margin-top:12px}
dd{font:500 19px/1.35 Inter;color:#33262f;margin-top:4px}
.flow{position:absolute;left:80px;right:80px;bottom:52px;display:flex;align-items:center;gap:14px;font:600 19px Inter;color:#4a3843}
.flow b{background:#2c1f2b;color:#fff;padding:10px 16px;border-radius:10px;font:600 18px Inter}
.flow i{font-style:normal;color:#b08a9a;font-size:24px}
.flow .lbl{margin-right:8px;color:#7b3f55;font-weight:700}
"""
    body = f"""
<div class="head"><div class="kick">Buyer's guide · Small resale shops</div>
<h1>Consignment software: the <span>4 types</span> compared</h1></div>
<div class="cards">{cards}</div>
<div class="flow"><span class="lbl">Each one must track:</span><b>Consignor</b><i>→</i><b>Item + agreement</b><i>→</i><b>Sale</b><i>→</i><b>Split</b><i>→</i><b>Payout</b></div>
"""
    return css, body


def owner_pay_guide():
    steps = [("1", "Enter cash", "$79,000 business cash"), ("2", "Protect bills + tax", "Obligations and reserves held back"),
             ("3", "Find the ceiling", "$31,840 planning draw ceiling"), ("4", "Test the draw", "$10,000 request = 31%")]
    st = "".join(f'<div class="st"><b>{n}</b><h3>{t}</h3><p>{d}</p></div>' for n, t, d in steps)
    css = """
body{background:#f3efe6}
.left{position:absolute;left:80px;top:74px;width:700px}
.kick{color:#5b3f6b}
h1{font-size:74px;line-height:1.02;color:#2a1f33;margin:20px 0 22px}
h1 span{color:#5b3f6b}
.lead{font:500 24px/1.45 Inter;color:#4f4658;max-width:640px}
.steps{position:absolute;left:80px;right:80px;bottom:58px;display:grid;grid-template-columns:repeat(4,1fr);gap:20px}
.st{background:#fff;border-radius:16px;padding:22px 22px;box-shadow:0 12px 28px rgba(50,30,60,.08);position:relative}
.st b{display:grid;place-items:center;width:44px;height:44px;border-radius:50%;background:#5b3f6b;color:#fff;font:700 20px Inter}
.st h3{font:650 26px Fraunces;color:#2a1f33;margin:14px 0 6px}
.st p{font:500 17px/1.35 Inter;color:#5a5163}
.gauge{position:absolute;right:110px;top:70px;width:620px;height:476px;background:#fff;border-radius:20px;box-shadow:0 20px 44px rgba(50,30,60,.12);padding:30px 34px}
.gauge h2{font:700 15px Inter;letter-spacing:.14em;text-transform:uppercase;color:#8a7a92}
.row{margin-top:22px}
.row .l{display:flex;justify-content:space-between;font:600 19px Inter;color:#2a1f33;margin-bottom:8px}
.bar{height:22px;border-radius:999px;background:#eee8f1;overflow:hidden}
.bar i{display:block;height:100%;border-radius:999px}
.verdict{margin-top:26px;padding:14px 18px;border-radius:12px;background:#eef6ef;border-left:5px solid #3f7d52;font:600 19px Inter;color:#2d5a3b}
"""
    body = f"""
<div class="left"><div class="kick">User guide · Owner Pay Planner</div>
<h1>How much can you <span>safely pay yourself?</span></h1>
<p class="lead">Protect bills, tax and a cash buffer first, then test an owner draw against the planning ceiling.</p></div>
<div class="gauge"><h2>Worked example · Maple &amp; Stone Creative</h2>
<div class="row"><div class="l"><span>Cash today</span><span>$79,000</span></div><div class="bar"><i style="width:100%;background:#5b3f6b"></i></div></div>
<div class="row"><div class="l"><span>Planning draw ceiling</span><span>$31,840</span></div><div class="bar"><i style="width:40.3%;background:#c99a4a"></i></div></div>
<div class="row"><div class="l"><span>Requested draw</span><span>$10,000</span></div><div class="bar"><i style="width:12.7%;background:#3f7d52"></i></div></div>
<div class="row"><div class="l"><span>Cash after draw</span><span>$69,000</span></div><div class="bar"><i style="width:87.3%;background:#8f7aa0"></i></div></div>
<div class="verdict">Within the ceiling · 8.8 months operating runway</div></div>
<div class="steps">{st}</div>
"""
    return css, body


def event_planning():
    tasks = [("Venue", "Rosa", "Jan 4", 600, 600), ("Catering", "Mina", "Jan 8", 450, 510), ("Printing", "Ari", "Jan 10", 100, 80)]
    rows = "".join(
        f'<tr><td><b>{t}</b></td><td>{o}</td><td>{d}</td><td>${e:,}</td><td>${a:,}</td>'
        f'<td class="{"over" if a > e else "under" if a < e else "even"}">{"+" if a > e else "-" if a < e else ""}{"$" + str(abs(a - e)) if a != e else "on budget"}</td></tr>'
        for t, o, d, e, a in tasks)
    css = """
body{background:#f6efe6}
.kick{color:#9a4a2a}
.left{position:absolute;left:80px;top:70px;width:600px}
h1{font-size:80px;line-height:1;color:#2d1f17;margin:18px 0 20px}
h1 span{color:#9a4a2a}
.lead{font:500 24px/1.45 Inter;color:#5a4a40}
.tl{position:absolute;left:80px;right:80px;bottom:150px;height:150px}
.tl .line{position:absolute;left:0;right:0;top:58px;height:6px;border-radius:3px;background:#e2cdb9}
.m{position:absolute;top:0;width:210px;transform:translateX(-50%);text-align:center}
.m .dot{width:30px;height:30px;border-radius:50%;margin:46px auto 12px;background:#fff;border:6px solid #9a4a2a}
.m.ev .dot{width:44px;height:44px;margin-top:39px;background:#9a4a2a;border-color:#f0c9a8}
.m b{display:block;font:650 24px Fraunces;color:#2d1f17}
.m span{font:600 16px Inter;color:#7a6556}
.m .d{position:absolute;top:0;left:0;right:0;font:700 17px Inter;color:#9a4a2a}
.card{position:absolute;right:80px;top:70px;width:760px;background:#fff;border-radius:18px;box-shadow:0 18px 40px rgba(80,40,10,.12);padding:26px 30px}
.card h2{font:700 15px Inter;letter-spacing:.14em;text-transform:uppercase;color:#8a7362;margin-bottom:12px}
table{width:100%;border-collapse:collapse;font:500 19px Inter;color:#2d1f17}
th{font:700 14px Inter;letter-spacing:.06em;text-transform:uppercase;color:#8a7362;text-align:left;padding:8px 6px;border-bottom:2px solid #ead9c8}
td{padding:13px 6px;border-bottom:1px solid #f0e4d8}
td.over{color:#b23a2a;font-weight:700}td.under{color:#2f7a4f;font-weight:700}td.even{color:#8a7362}
.tot{display:flex;justify-content:space-between;margin-top:16px;padding:14px 18px;border-radius:12px;background:#fbefe6;font:700 21px Inter;color:#2d1f17}
.tot em{font-style:normal;color:#b23a2a}
"""
    ms = [(4, "Jan 4", "Venue", "Rosa confirms"), (34, "Jan 8", "Catering", "Mina: final count"),
          (60, "Jan 10", "Printing", "Ari collects signage")]
    marks = "".join(f'<div class="m" style="left:{x}%"><div class="d">{d}</div><div class="dot"></div><b>{t}</b><span>{n}</span></div>' for x, d, t, n in ms)
    marks += '<div class="m ev" style="left:92%"><div class="d">Event day</div><div class="dot"></div><b>Doors open</b><span>work back from here</span></div>'
    body = f"""
<div class="left"><div class="kick">Free template · CSV + print</div>
<h1>Event <span>Planning</span> Template</h1>
<p class="lead">Every task with an owner and due date, supplier deadlines, and estimated vs actual cost.</p></div>
<div class="card"><h2>Filled example · budget check</h2>
<table><tr><th>Item</th><th>Owner</th><th>Due</th><th>Est.</th><th>Actual</th><th>Diff</th></tr>{rows}</table>
<div class="tot"><span>$1,150 estimated → $1,190 actual</span><em>$40 over</em></div></div>
<div class="tl"><div class="line"></div>{marks}</div>
"""
    return css, body


def appointment_schedule():
    start = 9 * 60
    def x(h, m):
        return (h * 60 + m - start) / 120 * 100
    bookings = [((9, 0), (9, 30), 15, "Client intake", "Confirmed", "#2c6e8f"),
                ((9, 45), (10, 15), 10, "Follow-up", "Confirmed", "#2c6e8f"),
                ((10, 25), (11, 0), 0, "Review", "Tentative", "#8fb3c7")]
    blocks = ""
    for (sh, sm), (eh, em), buf, name, st, c in bookings:
        l, r = x(sh, sm), x(eh, em)
        cls = "bk tent" if st == "Tentative" else "bk"
        blocks += f'<div class="{cls}" style="left:{l}%;width:{r-l}%;--c:{c}"><b>{name}</b><span>{sh:02d}:{sm:02d}–{eh:02d}:{em:02d} · {st}</span></div>'
        if buf:
            bl = x(eh, em + buf)
            blocks += f'<div class="buf" style="left:{r}%;width:{bl-r}%"><span>{buf}m</span></div>'
    ticks = "".join(f'<div class="tk" style="left:{x(9, m)}%"><span>{(9*60+m)//60:02d}:{m%60:02d}</span></div>' for m in range(0, 121, 15))
    req = x(9, 40)
    css = """
body{background:#edf3f6}
.kick{color:#2c6e8f}
.top{position:absolute;left:80px;top:66px;right:80px}
h1{font-size:76px;line-height:1.02;color:#15303d;margin-top:16px}
h1 span{color:#2c6e8f}
.lead{font:500 23px/1.45 Inter;color:#4a6070;margin-top:14px;max-width:1000px}
.board{position:absolute;left:80px;right:80px;top:330px;height:420px;background:#fff;border-radius:18px;box-shadow:0 18px 40px rgba(20,50,70,.12);padding:28px 40px}
.board h2{font:700 15px Inter;letter-spacing:.14em;text-transform:uppercase;color:#6d8796}
.room{display:flex;align-items:center;gap:20px;margin-top:20px}
.room>b{font:650 26px Fraunces;color:#15303d;width:110px}
.track{position:relative;flex:1;height:150px;border-radius:12px;background:#f3f7f9}
.tk{position:absolute;top:-4px;bottom:-34px;border-left:1px dashed #c9d7df}
.tk span{position:absolute;bottom:0;left:-24px;font:600 15px Inter;color:#6d8796}
.bk{position:absolute;top:22px;height:106px;background:var(--c);border-radius:10px;padding:14px 14px;color:#fff;overflow:hidden}
.bk b{display:block;font:700 19px Inter}.bk span{font:500 14px Inter;opacity:.92}
.bk.tent{background:#fff;border:3px dashed #6f9ab2;color:#21506a}
.buf{position:absolute;top:22px;height:106px;border-radius:0 10px 10px 0;background:repeating-linear-gradient(45deg,#f2c98f 0 8px,#fbe7c9 8px 16px);display:grid;place-items:end center}
.buf span{font:700 13px Inter;color:#7a4a10;padding-bottom:6px}
.req{position:absolute;top:-58px;bottom:-6px;border-left:4px solid #c0392b}
.req div{position:absolute;top:-6px;left:10px;white-space:nowrap;background:#c0392b;color:#fff;font:700 16px Inter;padding:7px 12px;border-radius:8px}
.note{margin-top:66px;display:flex;gap:16px;font:600 19px Inter;color:#15303d}
.note span{padding:10px 16px;border-radius:10px;background:#eef5ee;color:#2d6a3e}
.note span.bad{background:#fbecea;color:#a3301f}
"""
    body = f"""
<div class="top"><div class="kick">Free template · CSV + print</div>
<h1>Appointment <span>Schedule</span> Template</h1>
<p class="lead">Start, end, buffer, location and status for every booking, so gaps and double bookings are easy to spot.</p></div>
<div class="board"><h2>Filled example · Room A · December 7</h2>
<div class="room"><b>Room A</b><div class="track">{ticks}{blocks}<div class="req" style="left:{req}%"><div>New request 09:40</div></div></div></div>
<div class="note"><span class="bad">09:40 is 5 min too early: room frees at 09:45</span><span>Offer 09:45 or another room</span></div></div>
"""
    return css, body


TARGETS = [
    (monthly_2027, "images/journal/monthly-planner-2027-cover-20261210.jpg", (1600, 900)),
    (weekly_2027, "images/journal/weekly-planner-2027-cover-20261210.jpg", (1600, 900)),
    (consignment, "images/journal/consignment-software-types-compared-20261210.jpg", (1600, 900)),
    (owner_pay_guide, "images/guides/thumbs/owner-pay-and-draw-guide-steps.webp", (1200, 675)),
    (event_planning, "images/tools/event-planning-template-cover-20261222.webp", (1600, 900)),
    (appointment_schedule, "images/tools/appointment-schedule-template-cover-20261222.webp", (1600, 900)),
]


def render(css, body, out, size):
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "cover.html"
        page.write_text(f"<!doctype html><html><head><meta charset='utf-8'><style>{BASE_CSS}{css}</style></head><body>{body}</body></html>")
        png = Path(tmp) / "cover.png"
        subprocess.run([CHROME, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                        "--force-device-scale-factor=1", "--window-size=1600,900", "--virtual-time-budget=3000",
                        f"--screenshot={png}", page.as_uri()], check=True, capture_output=True)
        im = Image.open(png).convert("RGB")
        if im.size != size:
            im = im.resize(size, Image.LANCZOS)
        dest = ROOT / out
        if dest.suffix == ".webp":
            im.save(dest, "WEBP", quality=86, method=6)
        else:
            im.save(dest, "JPEG", quality=86, optimize=True, progressive=True)
        print(out, im.size, dest.stat().st_size)


if __name__ == "__main__":
    import sys
    only = sys.argv[1:]  # optional: names of cover functions to render, e.g. event_planning
    for fn, out, size in TARGETS:
        if only and fn.__name__ not in only:
            continue
        css, body = fn()
        render(css, body, out, size)
