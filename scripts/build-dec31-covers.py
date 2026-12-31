"""Render feature images for the 31 Dec 2026 pages (headless Chrome, site fonts).
Usage: python3 scripts/build-dec31-covers.py
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('c30', ROOT / 'scripts/build-dec30-blog-covers.py')
c30 = importlib.util.module_from_spec(spec); spec.loader.exec_module(c30)
cv, HEAD, theme, head, TABLE, table = c30.cv, c30.HEAD, c30.theme, c30.head, c30.TABLE, c30.table


def cal():
    css = HEAD + theme('#f3efe8', '#c56a4a', '#193d48') + """.head{width:470px}h1{font-size:62px}.card{right:60px;top:56px;width:660px}
table{width:100%;border-collapse:collapse;font:600 19px Inter;table-layout:fixed}td{height:74px;border:1px solid #e3e0d8;color:#193d48;vertical-align:top;padding:6px 8px}
th{font:700 14px Inter;color:#4c6068;padding:8px 0}td.h{background:#fbeee8;color:#c56a4a}td.o{color:#c9c5bc}td small{display:block;font:600 11px Inter;color:#c56a4a;margin-top:4px}"""
    cells = [('27', 'o'), ('28', 'o'), ('29', 'o'), ('30', 'o'), ('31', 'o'), ("1<small>New Year's Day</small>", 'h'), ('2', '')]
    wk = lambda a: '<tr>' + ''.join(f"<td class='{c}'>{t}</td>" for t, c in a) + '</tr>'
    rows = wk(cells) + wk([(str(d), '') for d in range(3, 10)]) + wk([(str(d), '') for d in range(10, 17)]) + \
        wk([("17", ''), ("18<small>MLK Day</small>", 'h')] + [(str(d), '') for d in range(19, 24)])
    body = head('Free printable', '2027 monthly calendar', 'with holidays', 'All 12 months with US federal holidays and observed days off. PDF, Word and Excel.',
                ['Sunday or Monday start', 'Single-month PDFs']) + \
        f"<div class='card'><div class='bar'>January 2027</div><table><tr>" + ''.join(f'<th>{d}</th>' for d in 'Sun Mon Tue Wed Thu Fri Sat'.split()) + f"</tr>{rows}</table></div>"
    return css, body


def groc():
    css = HEAD + theme('#eef5ec', '#3f7a45', '#1d3b22') + """.head{width:470px}h1{font-size:62px}.card{right:60px;top:56px;width:640px}
.sec{font:800 15px Inter;letter-spacing:.08em;color:#3f7a45;background:#e6f0e3;padding:8px 16px;margin-top:10px}.it{font:500 20px Inter;color:#1d3b22;padding:7px 16px;border-bottom:1px solid #e3ebe0}
.it:before{content:'';display:inline-block;width:14px;height:14px;border:2px solid #1d3b22;margin-right:12px;vertical-align:-1px}.it.d:before{background:#3f7a45;border-color:#3f7a45}"""
    secs = [('PRODUCE', ['Bananas', 'Onions, 3 lb bag', 'Broccoli, 2 heads']), ('DAIRY &amp; EGGS', ['Eggs, 1 dozen', 'Milk, 1 gal']), ('PANTRY', ['Rice, 2 lb', 'Pasta, 2 boxes'])]
    inner = ''.join(f"<div class='sec'>{s}</div>" + ''.join(f"<div class='it{' d' if i == 0 else ''}'>{x}</div>" for i, x in enumerate(items)) for s, items in secs)
    body = head('Free printable + Excel', 'Grocery list', 'template', 'Grouped by store section, with a weekly meal plan, pantry staples and a budget total.',
                ['10 store sections', 'Meal plan + list']) + f"<div class='card'><div class='bar' style='background:#1d3b22'>Grocery list · week of Jan 4</div>{inner}</div>"
    return css, body


def batch():
    css = HEAD + theme('#eef1f6', '#2f5d8a', '#1c2f45') + TABLE + ".head{width:470px}h1{font-size:60px}td:last-child{text-align:right}"
    rows = [('MRPeasy', 'from $49/user/mo'), ('Stocksmith', 'lots from $99/mo'), ('inFlow', 'lots on $699/mo'), ('Katana', 'free up to 30 SKUs'),
            ('BatchTrace OS', '$4.99 one time'), ('Spreadsheet log', 'free')]
    body = head('Small maker guide', 'Batch manufacturing', 'software', 'Lot tracking, recalls and FDA records, with December 2026 prices compared.',
                ['Supplier lot → batch → customer', 'Worked recall example']) + \
        f"<div class='card'><div class='bar' style='background:#1c2f45'>Batch / lot tracking · price</div><table>{table(rows)}</table></div>"
    return css, body


if __name__ == '__main__':
    for fn, path in [(cal, 'images/tools/monthly-calendar-2027-20261231.jpg'), (groc, 'images/tools/grocery-list-template-20261231.jpg'),
                     (batch, 'images/journal/batch-manufacturing-software-small-business-20261231.jpg')]:
        css, body = fn()
        cv.render(css, body, path, (1600, 900))
