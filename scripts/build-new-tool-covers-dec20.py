"""Render original feature images for the four Dec 20 2026 tool pages (headless Chrome, site fonts).

Each image shows the real printable it describes: the six 2027 cover designs, the dopamine menu
sections, the three price tag formats and the calibration certificate results table.
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('covers', ROOT / 'scripts/build-topic-feature-images.py')
cv = importlib.util.module_from_spec(spec); spec.loader.exec_module(cv)

HEAD = """.head{position:absolute;left:70px;top:80px;width:470px}
h1{font-size:74px;line-height:1.02;margin-top:16px}h1 span{display:block;font-size:46px;margin-top:12px}
.sub{font:500 22px/1.45 Inter;margin-top:24px}.pills{position:absolute;left:70px;bottom:64px;display:flex;flex-direction:column;gap:12px;align-items:flex-start}"""


def planner_covers():
    tiles = [('#f6efe6', 'radial-gradient(circle at 20% 30%,#d98b6a 0 9px,transparent 10px),radial-gradient(circle at 70% 60%,#2f6f6a 0 8px,transparent 9px),radial-gradient(circle at 45% 80%,#e7c27d 0 10px,transparent 11px)', '#2b2b2b'),
             ('#f3e9dc', 'radial-gradient(circle at 50% 100%,#f3e9dc 0 30px,#ead2a8 31px 60px,#e0a46b 61px 90px,#c96f4a 91px 120px,transparent 121px)', '#4a2f27'),
             ('#ffffff', 'linear-gradient(#d5e1de 1px,transparent 1px),linear-gradient(90deg,#d5e1de 1px,transparent 1px)', '#193d48'),
             ('#eef4f0', 'radial-gradient(ellipse 14px 6px at 30% 70%,#3f6f5a 98%,transparent),radial-gradient(ellipse 14px 6px at 60% 55%,#7fa58f 98%,transparent),radial-gradient(ellipse 14px 6px at 45% 85%,#3f6f5a 98%,transparent)', '#24463a'),
             ('#fbf6ee', 'repeating-linear-gradient(32deg,#e8b4a0 0 18px,#fbf6ee 18px 30px,#a9c5c0 30px 48px,#fbf6ee 48px 60px,#c7b8d8 60px 78px,#fbf6ee 78px 90px)', '#3a3550'),
             ('#13344a', 'radial-gradient(ellipse 160px 40px at 50% 100%,#8cc0d6 98%,transparent),radial-gradient(ellipse 200px 60px at 30% 100%,#4f8fb0 98%,transparent)', '#ffffff')]
    cards = ''.join(f"<div class='cv' style='background:{bg};background-image:{img};{'background-size:16px 16px;' if i == 2 else ('background-size:60px 60px;' if i in (0, 3) else '')}'>"
                    f"<div class='pl' style='color:{ink};{'background:#13344a;' if i == 5 else ''}'><b>2027</b><small>PLANNER</small></div></div>"
                    for i, (bg, img, ink) in enumerate(tiles))
    css = HEAD + """body{background:#f4efe8}.kick{color:#c56a4a}h1{color:#2f2620}h1 span{color:#c56a4a}.sub{color:#5a4a40}
.grid{position:absolute;right:60px;top:60px;display:grid;grid-template-columns:repeat(3,250px);gap:22px}
.cv{width:250px;height:330px;border-radius:10px;box-shadow:0 14px 30px rgba(60,40,20,.18);position:relative;overflow:hidden}
.pl{position:absolute;left:30px;right:30px;top:70px;background:#fff;border:1.5px solid currentColor;border-radius:8px;text-align:center;padding:16px 0}
.pl b{display:block;font:700 54px/1 Fraunces}.pl small{font:600 13px Inter;letter-spacing:.18em}.pill{background:#2f2620;color:#fff}"""
    body = f"""<div class="head"><div class="kick">Free printable PDF</div><h1>Planner covers<span>2027</span></h1>
<p class="sub">Six original designs with a name line. Letter, Half Letter and A5, plus an undated set.</p></div>
<div class="grid">{cards}</div><div class="pills"><span class="pill">6 designs · 4 PDFs</span><span class="pill">Binder, disc &amp; spiral planners</span></div>"""
    return css, body


def dopamine_menu():
    secs = [('Appetizers', 'Quick boosts, 2–10 min', ['Walk around the block', 'One loud favorite song', 'Tea at the window']),
            ('Mains', 'Longer, 30+ min', ['Bike ride', 'Cook a new recipe', 'An hour of a hobby']),
            ('Sides', 'Pair with a boring task', ['Podcast + laundry', 'Playlist + invoices']),
            ('Desserts', 'In moderation, set a timer', ['Scroll (10 min timer)', 'One episode'])]
    html = ''.join(f"<div class='sec'><h3>{t}<em>{h}</em></h3>{''.join(f'<p>{x}</p>' for x in items)}</div>" for t, h, items in secs)
    css = HEAD + """body{background:#f3ece2}.kick{color:#c56a4a}h1{color:#3a2a2a}h1 span{color:#c56a4a}.sub{color:#5d4b44}
.menu{position:absolute;right:80px;top:46px;bottom:46px;width:820px;background:#fbf7f0;border:3px double #c56a4a;padding:34px 50px;box-shadow:0 18px 40px rgba(80,50,30,.16)}
.menu h2{font:700 50px Fraunces;color:#3a2a2a;text-align:center}.sec{margin-top:18px}.sec h3{font:650 28px Fraunces;color:#c56a4a}
.sec h3 em{font:500 16px Inter;color:#6b5a52;font-style:normal;margin-left:14px}.sec p{font:500 20px Inter;color:#2a3f4c;border-bottom:1px solid #d9cbbd;padding:6px 0 6px 22px;position:relative}
.sec p:before{content:'';position:absolute;left:4px;top:16px;width:8px;height:8px;border-radius:50%;background:#c56a4a}.pill{background:#3a2a2a;color:#fff}"""
    body = f"""<div class="head"><div class="kick">Free printable template</div><h1>Dopamine<span>menu</span></h1>
<p class="sub">Appetizers, mains, sides, desserts and specials: a menu of things to do when a task feels impossible to start.</p></div>
<div class="menu"><h2>Dopamine Menu</h2>{html}</div><div class="pills"><span class="pill">Blank + filled example</span><span class="pill">Fridge mini cards</span></div>"""
    return css, body


def price_tags():
    css = HEAD + """body{background:#eef3f1}.kick{color:#176d66}h1{color:#193d48}h1 span{color:#176d66}.sub{color:#35505c}
.tag{position:absolute;background:#fff;border:1.5px dashed #9fb3ad;border-radius:8px;box-shadow:0 12px 26px rgba(25,61,72,.12);padding:20px 24px 20px 60px;font:500 18px Inter;color:#4c6068}
.tag:before{content:'';position:absolute;left:20px;top:50%;width:18px;height:18px;margin-top:-9px;border:2px solid #193d48;border-radius:50%}
.bar{color:#fff;font:700 16px Inter;padding:6px 10px;border-radius:4px;margin-bottom:10px}.row{border-bottom:1px solid #c3d4ce;padding:5px 0}.row b{color:#193d48;margin-left:12px}
.price{font:800 30px Inter;color:#193d48;margin-top:10px}.now{color:#c56a4a}
.labels{position:absolute;right:60px;bottom:50px;display:grid;grid-template-columns:repeat(3,150px);gap:10px}
.labels div{background:#fff;border:1px solid #dde6e3;border-radius:8px;text-align:center;font:800 32px Inter;color:#193d48;padding:12px 0}.pill{background:#193d48;color:#fff}"""
    body = """<div class="head"><div class="kick">Free printable PDF</div><h1>Price tag<span>templates</span></h1>
<p class="sub">Boutique hang tags, consignment tags with a markdown schedule and 30-per-sheet price labels.</p></div>
<div class="tag" style="left:600px;top:60px;width:420px"><div class="bar" style="background:#193d48">SHOP NAME</div><div class="row">Item<b>Linen midi dress</b></div><div class="row">Size<b>M</b> &nbsp; Color<b>Sage</b></div><div class="row">SKU<b>DR-LIN-SG-M</b></div><div class="price">Price $68.00</div></div>
<div class="tag" style="left:1060px;top:60px;width:460px"><div class="bar" style="background:#176d66">CONSIGNMENT &nbsp; Date in 01/11</div><div class="row">Consignor #<b>C-104</b></div><div class="row">Item #<b>104-017</b></div><div class="row">Wool coat, navy, size 10</div><div class="price">Price $48.00</div><div class="row" style="font-size:15px">☐ Day 31: -25% &nbsp; ☐ Day 61: -50%</div></div>
<div class="tag" style="left:600px;top:470px;width:420px"><div class="bar" style="background:#c56a4a">SALE</div><div class="row">Item<b>Knit cardigan</b></div><div class="row">Size<b>S</b></div><div class="price">Was $56 <span class="now">Now $42</span></div></div>
<div class="labels"><div>$1</div><div>$2</div><div>$5</div><div>$8</div><div>$10</div><div>$15</div></div>
<div class="pills"><span class="pill">3 PDFs · US Letter</span><span class="pill">Cut, punch, tag</span></div>"""
    return css, body


def calibration_certificate():
    rows = [('0.00', '0.00', '0.00', '0.00', 'Pass'), ('25.00', '25.01', '25.01', '+0.01', 'Pass'), ('50.00', '50.01', '50.01', '+0.01', 'Pass'),
            ('100.00', '100.04', '100.02', '+0.02', 'Pass'), ('150.00', '150.05', '150.02', '+0.02', 'Pass')]
    tr = ''.join('<tr>' + ''.join(f'<td>{v}</td>' for v in r) + '</tr>' for r in rows)
    css = HEAD + """body{background:#e9f0f2}.kick{color:#176d66}h1{color:#193d48}h1 span{color:#176d66}.sub{color:#35505c}
.cert{position:absolute;right:70px;top:46px;bottom:46px;width:880px;background:#fff;box-shadow:0 18px 40px rgba(25,61,72,.16);border-radius:6px;overflow:hidden}
.top{background:#193d48;color:#fff;padding:24px 34px;display:flex;justify-content:space-between;align-items:center}.top b{font:650 36px Fraunces}.top span{font:500 17px Inter}
.in{padding:20px 34px}.f{display:flex;font:500 17px Inter;border-bottom:1px solid #c3d4ce;padding:7px 0}.f i{font-style:normal;color:#4c6068;width:210px}.f b{color:#193d48;font-weight:600}
h4{font:700 15px Inter;letter-spacing:.12em;color:#176d66;margin:16px 0 6px}table{width:100%;border-collapse:collapse;font:500 17px Inter;text-align:center}
th{background:#eef4f2;color:#193d48;padding:8px}td{border-bottom:1px solid #dde6e3;padding:7px;color:#1f2f36}.pill{background:#193d48;color:#fff}"""
    body = f"""<div class="head"><div class="kick">Free Word &amp; PDF template</div><h1>Calibration<span>certificate template</span></h1>
<p class="sub">Every field NIST SOP 1 lists, with as-found and as-left results, uncertainty and traceability.</p></div>
<div class="cert"><div class="top"><b>Calibration Certificate</b><span>No. CAL-2027-0142 · Page 1 of 1</span></div><div class="in">
<div class="f"><i>Instrument</i><b>Digital caliper, 0–150 mm</b></div><div class="f"><i>Serial / asset ID</i><b>SN 22-0871 / CAL-031</b></div>
<div class="f"><i>Reference standard</i><b>Gauge block set, grade 1</b></div><div class="f"><i>Environment</i><b>20.1 °C, 44 % RH</b></div>
<h4>RESULTS (MM)</h4><table><tr><th>Nominal</th><th>As found</th><th>As left</th><th>Error</th><th>Result</th></tr>{tr}</table>
<div class="f" style="margin-top:12px"><i>Uncertainty</i><b>U = 0.012 mm, k = 2</b></div></div></div>
<div class="pills"><span class="pill">Editable Word + PDF</span><span class="pill">Filled example included</span></div>"""
    return css, body


TARGETS = [(planner_covers, 'images/journal/printable-planner-covers-2027-20261220.jpg'),
           (dopamine_menu, 'images/journal/dopamine-menu-template-20261220.jpg'),
           (price_tags, 'images/journal/price-tag-template-20261220.jpg'),
           (calibration_certificate, 'images/journal/calibration-certificate-template-20261220.jpg')]

if __name__ == '__main__':
    for fn, out in TARGETS:
        css, body = fn()
        cv.render(css, body, out, (1600, 900))
