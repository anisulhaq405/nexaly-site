"""Render the feature image for the 29 Dec 2026 sales tracking article (headless Chrome, site fonts).
Usage: python3 scripts/build-dec29-covers.py
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('c22', ROOT / 'scripts/build-dec22-covers.py')
c22 = importlib.util.module_from_spec(spec); spec.loader.exec_module(c22)
cv, HEAD, theme, head = c22.cv, c22.HEAD, c22.theme, c22.head


def sales_tracking():
    rows = [('Online', '$369', '30%'), ('Wholesale', '$336', '27%'), ('Shop', '$310', '25%'), ('Market', '$222', '18%'), ('Total', '$1,237', '100%')]
    tr = ''.join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>' for a, b, c in rows)
    css = HEAD + theme('#eef6f2', '#1f6f63', '#193d48') + """.head{width:500px}h1{font-size:60px}.card{right:60px;top:60px;width:600px}table{width:100%;border-collapse:collapse;font:500 23px Inter}
td{padding:15px 24px;border-bottom:1px solid #dfe8e4;color:#193d48}td:nth-child(2){font-weight:700}td:last-child{color:#1f6f63;text-align:right}tr:last-child td{font-weight:700;background:#f2f7f5}
.kpis{position:absolute;right:60px;bottom:60px;display:flex;gap:12px;width:600px}.kpis div{flex:1;background:#193d48;color:#fff;border-radius:14px;padding:14px 16px;font:500 16px Inter}.kpis b{display:block;font:700 28px Inter}"""
    kp = ''.join(f'<div><b>{v}</b>{k}</div>' for v, k in [('12', 'orders'), ('$103', 'average sale'), ('53%', 'gross margin')])
    body = head('Free Excel template', 'Sales tracking', 'for small business', 'Log every sale, then read six numbers once a week.',
                ['Sales by channel and product', 'Sales activity log']) + \
        f"<div class='card'><div class='bar' style='background:#193d48'>One week of sales by channel</div><table>{tr}</table></div><div class='kpis'>{kp}</div>"
    return css, body


if __name__ == '__main__':
    css, body = sales_tracking()
    cv.render(css, body, 'images/journal/sales-tracking-system-small-business-20261229.jpg', (1600, 900))
