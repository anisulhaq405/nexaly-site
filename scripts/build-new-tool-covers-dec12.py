"""Render the original feature image for /tools/yearly-calendar-2027/ (headless Chrome, site fonts)."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('covers', ROOT / 'scripts/build-topic-feature-images.py')
cv = importlib.util.module_from_spec(spec); spec.loader.exec_module(cv)


def yearly():
    months = ''.join(cv.mini_month(m) for m in range(1, 13))
    css = """
body{background:#eef4f2}.head{position:absolute;left:70px;top:70px;width:430px}.kick{color:#176d66}
h1{font-size:86px;line-height:1;color:#193d48;margin-top:16px}h1 span{color:#176d66;display:block;font-size:52px;margin-top:10px}
.sub{font:500 22px/1.45 Inter;color:#35505c;margin-top:26px}
.grid{position:absolute;right:56px;top:40px;bottom:40px;width:1040px;display:grid;grid-template-columns:repeat(4,1fr);gap:14px 18px;background:#fff;border-radius:20px;padding:22px;box-shadow:0 16px 36px rgba(25,61,72,.12)}
.mm b{font:650 23px Fraunces;color:#193d48;display:block;margin-bottom:6px}
.g{display:grid;grid-template-columns:repeat(7,1fr);gap:2px;text-align:center;font:500 16px Inter;color:#1f2f36}
.g s{text-decoration:none;font:700 12px Inter;color:#176d66}.g i{font-style:normal;padding:4px 0}.g i.h{background:#d6ebe5;border-radius:6px;font-weight:700}
.pills{position:absolute;left:70px;bottom:60px;display:flex;flex-direction:column;gap:12px;align-items:flex-start}.pill{background:#193d48;color:#fff}
"""
    body = f"""<div class="head"><div class="kick">Free printable PDF</div><h1>2027<span>yearly calendar</span></h1>
<p class="sub">All 12 months on one page, US federal holidays marked, Sunday or Monday start.</p></div>
<div class="grid">{months}</div>
<div class="pills"><span class="pill">One page · Letter &amp; A4</span><span class="pill">Lined year planner</span><span class="pill">Monday–Friday calendar</span></div>"""
    return css, body


TARGETS = [(yearly, 'images/journal/yearly-calendar-2027-20261212.jpg')]

if __name__ == '__main__':
    for fn, out in TARGETS:
        css, body = fn()
        cv.render(css, body, out, (1600, 900))
