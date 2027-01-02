"""Render feature images for the 2 Jan 2027 pages (headless Chrome, site fonts).
Usage: python3 scripts/build-jan02-covers.py
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('c30', ROOT / 'scripts/build-dec30-blog-covers.py')
c30 = importlib.util.module_from_spec(spec); spec.loader.exec_module(c30)
cv, HEAD, theme, head, TABLE, table = c30.cv, c30.HEAD, c30.theme, c30.head, c30.TABLE, c30.table


def transcript():
    css = HEAD + theme('#eef1f7', '#3a5a9c', '#1c2b4a') + TABLE + ".head{width:470px}h1{font-size:60px}td{text-align:center}td:first-child{text-align:left}"
    rows = [('9th grade', '6', '3.67'), ('10th grade', '6', '3.55'), ('11th grade', '6', '3.55'), ('12th grade', '5', '3.80'),
            ('Cumulative · weighted 3.77', '23', '3.63')]
    body = head('Free PDF + Word + Excel', 'Homeschool', 'transcript', 'Courses by year, credits, grading scale and a GPA that works itself out.',
                ['Filled example', 'Weighted GPA']) + \
        f"<div class='card'><div class='bar' style='background:#1c2b4a'>Year &nbsp;·&nbsp; Credits &nbsp;·&nbsp; GPA</div><table>{table(rows)}</table></div>"
    return css, body


def consign():
    css = HEAD + theme('#f4eef0', '#8c3f5a', '#33202a') + TABLE + ".head{width:470px}h1{font-size:58px}td:last-child{text-align:right}"
    rows = [('Consignment period', '90 days'), ('Markdowns', '20% · 40%'), ('Commission split', '50 / 50'), ('Payout', 'By the 15th'),
            ('Unsold items', 'Collect in 7 days'), ('4 of 5 sold · consignor paid', '$148.50')]
    body = head('Free Word + PDF', 'Consignment', 'agreement', 'All 13 clauses in plain language, an item schedule and a filled sample.',
                ['Sample contract', 'Item schedule']) + \
        f"<div class='card'><div class='bar' style='background:#33202a'>Key terms · sample agreement</div><table>{table(rows)}</table></div>"
    return css, body


def calib():
    css = HEAD + theme('#edf2f1', '#2f6f6a', '#17302e') + TABLE + ".head{width:470px}h1{font-size:58px}td:last-child{text-align:right}"
    rows = [('TW-04 torque wrench', 'Oct 15, 2027'), ('CAL-11 caliper', 'Due soon · Feb 3'), ('PG-02 pressure gauge', 'Feb 20, 2027'),
            ('MIC-07 micrometer', 'Overdue · Jan 1'), ('Spreadsheet · $4.99 app · $79/mo', 'Compared')]
    body = head('Software guide · 2027', 'Calibration tracking', 'software', 'What to record, prices compared, ISO 9001 basics and a due-date example.',
                ['Small shops + labs', 'Free options']) + \
        f"<div class='card'><div class='bar' style='background:#17302e'>Calibration register · next due</div><table>{table(rows)}</table></div>"
    return css, body


if __name__ == '__main__':
    for fn, path in [(transcript, 'images/tools/homeschool-transcript-template-20270102.jpg'),
                     (consign, 'images/tools/consignment-agreement-template-20270102.jpg'),
                     (calib, 'images/journal/calibration-tracking-software-20270102.jpg')]:
        css, body = fn()
        cv.render(css, body, path, (1600, 900))
