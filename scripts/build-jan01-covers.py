"""Render feature images for the 1 Jan 2027 pages (headless Chrome, site fonts).
Usage: python3 scripts/build-jan01-covers.py
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('c30', ROOT / 'scripts/build-dec30-blog-covers.py')
c30 = importlib.util.module_from_spec(spec); spec.loader.exec_module(c30)
cv, HEAD, theme, head, TABLE, table = c30.cv, c30.HEAD, c30.theme, c30.head, c30.TABLE, c30.table


def clean():
    css = HEAD + theme('#eef4f6', '#2a7a8c', '#173847') + TABLE + ".head{width:470px}h1{font-size:62px}"
    rows = [('Mon', 'Kitchen'), ('Tue', 'Bathrooms'), ('Wed', 'Dust + vacuum'), ('Thu', 'Bedrooms + sheets'), ('Fri', 'Laundry'), ('Sat', 'Floors + entry'), ('Sun', 'Rest + plan')]
    body = head('Free printable + Excel', 'Weekly cleaning', 'schedule', 'One focus area a day plus 6 quick daily tasks, about 20 to 30 minutes.',
                ['Housework checklist', 'Family chart']) + \
        f"<div class='card'><div class='bar' style='background:#173847'>This week · focus area</div><table>{table(rows)}</table></div>"
    return css, body


def ts():
    css = HEAD + theme('#f2f0ea', '#8a5a2b', '#2b2418') + TABLE + ".head{width:470px}h1{font-size:62px}td{text-align:center}td:first-child{text-align:left}"
    rows = [('Mon', '8:00', '4:30', '8.0'), ('Tue', '8:00', '4:30', '8.0'), ('Wed', '8:00', '6:00', '9.5'), ('Thu', '8:00', '4:30', '8.0'),
            ('Fri', '8:00', '4:30', '8.0'), ('Sat', '9:00', '1:00', '4.0'), ('40 reg + 5.5 OT', '', '', '45.5')]
    body = head('Free Excel + PDF', 'Timesheet', 'template', 'Weekly, biweekly and monthly, with hours, overtime over 40 and pay worked out.',
                ['Weekly · biweekly · monthly', 'Filled overtime example']) + \
        f"<div class='card'><div class='bar' style='background:#2b2418'>Day &nbsp;·&nbsp; In &nbsp;·&nbsp; Out &nbsp;·&nbsp; Hours</div><table>{table(rows)}</table></div>"
    return css, body


def catering():
    css = HEAD + theme('#f6efe6', '#b5653f', '#3a2616') + TABLE + ".head{width:470px}h1{font-size:58px}td:last-child{text-align:right}"
    rows = [('Herb roast chicken', '$161.00'), ('Vegetable lasagna', '$96.00'), ('Sides + salad', '$156.70'), ('Rolls + brownies', '$120.00'),
            ('Drinks + disposables', '$136.64'), ('100 guests · $6.70 each', '$670.34')]
    body = head('Catering guide', 'Catering menu', 'and operating costs', 'Portions per guest, a costed 100-guest buffet and the monthly costs behind it.',
                ['Free Excel costing sheet', 'Equipment list']) + \
        f"<div class='card'><div class='bar' style='background:#3a2616'>100-guest buffet · ingredient cost</div><table>{table(rows)}</table></div>"
    return css, body


if __name__ == '__main__':
    for fn, path in [(clean, 'images/tools/cleaning-schedule-template-20270101.jpg'), (ts, 'images/tools/timesheet-template-20270101.jpg'),
                     (catering, 'images/journal/catering-menu-planning-operating-costs-20270101.jpg')]:
        css, body = fn()
        cv.render(css, body, path, (1600, 900))
