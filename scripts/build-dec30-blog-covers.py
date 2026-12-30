"""Render feature images for the 30 Dec 2026 blog posts (headless Chrome, site fonts).
Usage: python3 scripts/build-dec30-blog-covers.py
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('c22', ROOT / 'scripts/build-dec22-covers.py')
c22 = importlib.util.module_from_spec(spec); spec.loader.exec_module(c22)
cv, HEAD, theme, head = c22.cv, c22.HEAD, c22.theme, c22.head

TABLE = """.card{right:60px;top:60px;width:620px}table{width:100%;border-collapse:collapse;font:500 21px Inter}
td{padding:13px 22px;border-bottom:1px solid #dfe8e4;color:#193d48;vertical-align:top}td:first-child{font-weight:700}tr:last-child td{background:#f2f7f5;font-weight:700}"""


def table(rows):
    return ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)


def consign():
    css = HEAD + theme('#f3efe8', '#b5653f', '#193d48') + TABLE + ".head{width:470px}h1{font-size:62px}"
    rows = [('Boutique', 'Tags, markdowns, payouts'), ('Bakery / café', 'Sell-by dates, waste log'), ('Jeweler', 'Memo dates, serial numbers'),
            ('Pop-up', 'Vendor codes, event settlement'), ('Online', 'Stock sync, return window'), ('Antique mall', 'Rent + commission statement')]
    body = head('Consignment guide', 'Consignment software', 'by store type', 'What each kind of shop has to track, and the features that matter most.',
                ['6 store types', 'Worked payout example']) + \
        f"<div class='card'><div class='bar'>Store type &nbsp;·&nbsp; Must-have features</div><table>{table(rows)}</table></div>"
    return css, body


def coop():
    css = HEAD + theme('#eef3fa', '#2f6db0', '#1c3553') + """.head{width:470px}h1{font-size:62px}.card{right:60px;top:56px;width:640px}
table{width:100%;border-collapse:collapse;font:500 18px Inter}td{padding:12px 14px;border:1px solid #dfe6ee;color:#1c3553}td:first-child{font-weight:700;width:110px}
.fee{position:absolute;right:60px;bottom:56px;width:640px;background:#1c3553;color:#fff;border-radius:12px;padding:18px 24px;font:500 20px Inter;display:flex;justify-content:space-between}.fee b{font:800 30px Inter}"""
    rows = [('9:30', 'Phonics games', 'Science labs', 'Debate'), ('10:30', 'Art', 'Writing', 'Biology'), ('11:30', 'Lunch', 'Lunch', 'Lunch')]
    body = head('Free Excel tracker', 'Homeschool', 'co-op management', 'Families, classes, enrollment, fees and volunteers in one place.',
                ['Enrollment + waitlist', 'Tuition and fee balances']) + \
        f"<div class='card'><div class='bar' style='background:#1c3553'>Monday · Room A · Room B · Hall</div><table>{table(rows)}</table></div>" + \
        "<div class='fee'><span>Rivera family · fall semester<br>Total $259 · paid $150</span><span>Balance<br><b>$109</b></span></div>"
    return css, body


def laund():
    css = HEAD + theme('#eaf2f6', '#1f6f8b', '#173847') + TABLE + ".head{width:470px}h1{font-size:62px}td:last-child{text-align:right}"
    rows = [('Washer income', '$12,240'), ('Dryer income', '$6,600'), ('Wash-and-fold + vending', '$2,708'), ('Utilities', '−$4,650'),
            ('Rent', '−$4,200'), ('Labor', '−$4,300'), ('Other costs', '−$2,025'), ('Owner earnings (30%)', '$6,373')]
    body = head('Monthly P&amp;L example', 'Laundromat', 'profit and loss', 'Every line on a laundromat P&amp;L, and what the owner actually keeps.',
                ['Median store: $18,300 a month', 'Check a seller\'s P&amp;L']) + \
        f"<div class='card'><div class='bar' style='background:#173847'>One month · 24 washers, 20 dryers</div><table>{table(rows)}</table></div>"
    return css, body


def quotes():
    css = HEAD + theme('#f1f0f8', '#5b4bb0', '#24204a') + TABLE + ".head{width:470px}h1{font-size:62px}td{text-align:center}td:first-child{text-align:left}"
    rows = [('Headline / month', '$250', '$229', '$200'), ('Year 1', '$4,340', '$3,348', '$4,800'), ('Year 2', '$3,990', '$3,623', '$3,600'),
            ('Year 3', '$4,148', '$3,925', '$3,600'), ('3-year total', '$12,478', '$10,896', '$12,000')]
    body = head('Free Excel template', 'Compare software', 'quotes', 'Overages, add-ons, setup fees and renewals turned into one 3-year number.',
                ['Cheapest headline ≠ cheapest', 'Up to 3 vendors']) + \
        f"<div class='card'><div class='bar' style='background:#24204a'>Quote &nbsp; A &nbsp;·&nbsp; B &nbsp;·&nbsp; C</div><table>{table(rows)}</table></div>"
    return css, body


if __name__ == '__main__':
    for fn, slug in [(consign, 'consignment-software-by-store-type'), (coop, 'homeschool-co-op-management'),
                     (laund, 'laundromat-profit-and-loss-statement'), (quotes, 'compare-software-quotes')]:
        css, body = fn()
        cv.render(css, body, f'images/journal/{slug}-20261230.jpg', (1600, 900))
