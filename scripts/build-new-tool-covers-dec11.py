"""Render original feature images for the four Dec 11 2026 tool pages (headless Chrome, site fonts)."""
import calendar
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('covers', ROOT / 'scripts/build-topic-feature-images.py')
cv = importlib.util.module_from_spec(spec); spec.loader.exec_module(cv)


def quarter():
    months = ''.join(cv.mini_month(m) for m in (1, 2, 3))
    css = """
body{background:#eef4f2}.head{position:absolute;left:80px;top:60px;right:80px}.kick{color:#176d66}
h1{font-size:68px;line-height:1.04;color:#193d48;margin-top:14px}h1 span{color:#176d66}
.row{position:absolute;left:80px;right:80px;top:300px;display:grid;grid-template-columns:repeat(3,1fr);gap:28px}
.mm{background:#fff;border-radius:18px;padding:24px 26px;box-shadow:0 14px 34px rgba(25,61,72,.10)}
.mm b{font:650 30px Fraunces;color:#193d48;display:block;margin-bottom:12px}
.g{display:grid;grid-template-columns:repeat(7,1fr);gap:6px;text-align:center;font:500 19px Inter;color:#1f2f36}
.g s{text-decoration:none;font:700 14px Inter;color:#176d66}.g i{font-style:normal;padding:5px 0}.g i.h{background:#d6ebe5;border-radius:8px;font-weight:700}
.pills{position:absolute;left:80px;bottom:50px;display:flex;gap:14px}.pill{background:#193d48;color:#fff}
"""
    body = f"""<div class="head"><div class="kick">Free printable · 2027</div><h1>2, 3 &amp; 6-month calendars: <span>Q1–Q4 2027</span></h1></div>
<div class="row">{months}</div><div class="pills"><span class="pill">Q1 · 90 days</span><span class="pill">Q2 · 91 days</span><span class="pill">Q3 · 92 days</span><span class="pill">Q4 · 92 days</span><span class="pill">Sunday or Monday start</span></div>"""
    return css, body


def budget():
    rows = [('Personnel', '20 h × $18 × 26 wk', '$9,360'), ('Personnel', '3 h × $25 × 26 wk', '$1,950'), ('Equipment', 'Cargo e-bike', '$3,200'),
            ('Equipment', '4 boxes × $85', '$340'), ('Software', '$49 × 6 months', '$294'), ('Marketing', 'Flyers + local ads', '$1,200'), ('Insurance', '6-month rider', '$600')]
    tr = ''.join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>' for a, b, c in rows)
    css = """
body{background:#f4efe8}.head{position:absolute;left:80px;top:58px;width:620px}.kick{color:#8a4a3d}
h1{font-size:72px;line-height:1.02;color:#2c1f2b;margin-top:16px}h1 span{color:#8a4a3d}
.sub{font:500 24px/1.4 Inter;color:#4a3843;margin-top:22px}
.sheet{position:absolute;right:80px;top:70px;width:760px;background:#fff;border-radius:20px;padding:30px 34px;box-shadow:0 18px 40px rgba(60,30,40,.12)}
table{width:100%;border-collapse:collapse;font:500 21px Inter;color:#2c1f2b}td{padding:11px 8px;border-bottom:1px solid #eadfd6}td:last-child{text-align:right;font-weight:700}
td:first-child{color:#8a4a3d;font-weight:700;font-size:17px;text-transform:uppercase;letter-spacing:.06em}
.tot td{border:0;padding-top:16px}.tot.big td{font:700 28px Inter;color:#2c1f2b}
"""
    body = f"""<div class="head"><div class="kick">Free template · Excel + PDF</div><h1>Budget <span>proposal</span> template</h1>
<p class="sub">Every cost with its calculation and reason, a separate contingency line and the total request.</p></div>
<div class="pills" style="position:absolute;left:80px;bottom:56px;display:flex;gap:14px"><span class="pill" style="background:#2c1f2b;color:#fff">Cost breakdown</span><span class="pill" style="background:#2c1f2b;color:#fff">Contingency</span><span class="pill" style="background:#2c1f2b;color:#fff">Cash timeline</span><span class="pill" style="background:#2c1f2b;color:#fff">Approval</span></div><div class="sheet"><table>{tr}<tr class="tot"><td></td><td>Direct subtotal</td><td>$16,944.00</td></tr><tr class="tot"><td></td><td>Contingency 10%</td><td>$1,694.40</td></tr><tr class="tot big"><td></td><td>Total request</td><td>$18,638.40</td></tr></table></div>"""
    return css, body


def laundromat():
    bars = [(3, -2559, 'Loss'), (4, 669, '+$669'), (5, 3897, '+$3,897'), (6, 7125, '+$7,125')]
    mx = 7125
    def col(t, v, l):
        h = abs(v) / mx * 230
        pos = f'bottom:150px;height:{h:.0f}px' if v >= 0 else f'top:{420 - 150}px;height:{h:.0f}px'
        return f"""<div class="bar"><div class="v {'neg' if v < 0 else ''}" style="{pos}"></div><b>{t} turns/day</b><span>{l}</span></div>"""
    cols = ''.join(col(t, v, l) for t, v, l in bars)
    css = """
body{background:#e9f1f4}.head{position:absolute;left:80px;top:62px;width:640px}.kick{color:#2f6f73}
h1{font-size:68px;line-height:1.04;color:#163044;margin-top:16px}h1 span{color:#2f6f73}
.sub{font:500 24px/1.4 Inter;color:#35505c;margin-top:22px}
.chart{position:absolute;right:90px;top:110px;width:720px;height:620px;background:#fff;border-radius:20px;padding:30px;box-shadow:0 16px 36px rgba(22,48,68,.12)}
.chart h3{font:650 26px Fraunces;color:#163044}.chart p{font:500 17px Inter;color:#5b707a;margin-top:6px}
.bars{position:absolute;left:40px;right:40px;bottom:40px;height:420px;display:flex;align-items:flex-end;gap:34px}
.bars:before{content:'';position:absolute;left:0;right:0;bottom:150px;border-top:2px solid #9fb3bb}.bar{flex:1;position:relative;height:100%;text-align:center}
.v{position:absolute;left:0;right:0;background:#2f6f73;border-radius:10px 10px 0 0}.v.neg{background:#c0614d;border-radius:0 0 10px 10px}
.bar b{position:absolute;left:0;right:0;bottom:22px;font:700 18px Inter;color:#163044}.bar span{position:absolute;left:0;right:0;bottom:0;font:600 17px Inter;color:#2f6f73}
.foot{position:absolute;left:80px;bottom:60px;display:flex;gap:14px}.pill{background:#163044;color:#fff}
"""
    body = f"""<div class="head"><div class="kick">Free calculator</div><h1>Laundromat <span>profit</span> calculator</h1>
<p class="sub">Machines × turns × price, minus utilities, rent, wages and the loan. Break-even in the example: 3.79 turns a day.</p></div>
<div class="chart"><h3>Cash after loan, per month</h3><p>$270,000 store · 20 washers · 16 dryers · $200,000 loan</p><div class="bars">{cols}</div></div>
<div class="foot"><span class="pill">Startup cost</span><span class="pill">Break-even turns</span><span class="pill">Payback years</span></div>"""
    return css, body


def manual():
    css = """
body{background:#f1f0f6}.head{position:absolute;left:80px;top:62px;width:640px}.kick{color:#5b4a8a}
h1{font-size:70px;line-height:1.04;color:#211c33;margin-top:16px}h1 span{color:#5b4a8a}
.sub{font:500 24px/1.4 Inter;color:#3f3854;margin-top:22px}
.doc{position:absolute;right:90px;top:70px;width:700px;background:#fff;border-radius:16px;padding:34px 40px;box-shadow:0 18px 40px rgba(33,28,51,.13)}
.doc h3{font:650 30px Fraunces;color:#211c33}.doc .ver{font:500 15px Inter;color:#7a7392;margin:6px 0 18px}
.note{background:#f3eefc;border-left:6px solid #5b4a8a;padding:12px 16px;font:600 17px Inter;color:#3f3854;margin-bottom:18px}
ol{margin-left:26px;font:500 19px/1.5 Inter;color:#211c33}li{margin:8px 0}li em{font-style:normal;color:#5b4a8a;font-weight:700}
table{width:100%;border-collapse:collapse;margin-top:18px;font:500 15px Inter}th{background:#ece8f6;text-align:left;padding:8px}td{border-top:1px solid #e3def0;padding:8px}
"""
    body = """<div class="head"><div class="kick">Free Word template</div><h1>User <span>manual</span> template</h1>
<p class="sub">10 sections, one-action steps that show the result, a troubleshooting table and a filled software example.</p></div>
<div style="position:absolute;left:80px;bottom:56px;display:flex;gap:14px;flex-wrap:wrap;width:640px"><span class="pill" style="background:#211c33;color:#fff">Overview</span><span class="pill" style="background:#211c33;color:#fff">Getting started</span><span class="pill" style="background:#211c33;color:#fff">Tasks</span><span class="pill" style="background:#211c33;color:#fff">Troubleshooting</span><span class="pill" style="background:#211c33;color:#fff">Support</span></div><div class="doc"><h3>5. Close the till at the end of the day</h3><div class="ver">Shopfront POS user manual · v1.2 · fictional example</div>
<div class="note">NOTICE: Do not close the app during step 5.</div>
<ol><li>Tap Reports &gt; Daily close. <em>Result:</em> today’s close opens.</li><li>Enter the card terminal total.</li><li>Count the cash and enter each count.</li><li>Tap Finish close and enter the manager PIN.</li></ol>
<table><tr><th>Problem</th><th>Cause</th><th>Fix</th></tr><tr><td>Finish close greyed out</td><td>Open sale</td><td>Complete or cancel it</td></tr></table></div>"""
    return css, body


TARGETS = [
    (quarter, 'images/journal/three-month-calendar-2027-20261211.jpg'),
    (budget, 'images/journal/budget-proposal-template-20261211.jpg'),
    (laundromat, 'images/journal/laundromat-profit-calculator-20261211.jpg'),
    (manual, 'images/journal/user-manual-template-20261211.jpg'),
]

if __name__ == '__main__':
    for fn, out in TARGETS:
        css, body = fn()
        cv.render(css, body, out, (1600, 900))
