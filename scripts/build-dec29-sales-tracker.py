"""Free sales tracking template (Excel) for /journal/sales-tracking-system-small-business/ (29 Dec 2026).
Fictional example week for a small home-goods shop. Totals on the page come from SUMMARY below.
"""
from datetime import date
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

ROOT = Path(__file__).resolve().parents[1]
NAVY = '193D48'
ROWS = [  # date, channel, product, customer, qty, unit price, discount, unit cost
    (date(2027, 1, 4), 'Shop', 'Soy candle', 'Walk-in', 3, 24, 0, 9),
    (date(2027, 1, 4), 'Online', 'Linen napkin set', 'Online order', 2, 38, 0, 16),
    (date(2027, 1, 5), 'Shop', 'Ceramic mug', 'Walk-in', 4, 18, 0, 7),
    (date(2027, 1, 5), 'Market', 'Soy candle', 'Market stall', 6, 24, 12, 9),
    (date(2027, 1, 6), 'Online', 'Throw blanket', 'Online order', 1, 89, 0, 41),
    (date(2027, 1, 6), 'Shop', 'Linen napkin set', 'Walk-in', 1, 38, 0, 16),
    (date(2027, 1, 7), 'Wholesale', 'Soy candle', 'Cafe account', 24, 14, 0, 9),
    (date(2027, 1, 8), 'Shop', 'Throw blanket', 'Walk-in', 1, 89, 9, 41),
    (date(2027, 1, 8), 'Online', 'Ceramic mug', 'Online order', 6, 18, 0, 7),
    (date(2027, 1, 9), 'Market', 'Ceramic mug', 'Market stall', 5, 18, 0, 7),
    (date(2027, 1, 9), 'Shop', 'Soy candle', 'Walk-in', 2, 24, 0, 9),
    (date(2027, 1, 10), 'Online', 'Soy candle', 'Online order', 4, 24, 0, 9),
]


def summary():
    tot = sum(q * p - d for _, _, _, _, q, p, d, _ in ROWS)
    cost = sum(q * c for *_, q, p, d, c in ROWS)
    by_ch, by_pr = {}, {}
    for _, ch, pr, _, q, p, d, c in ROWS:
        by_ch[ch] = by_ch.get(ch, 0) + q * p - d
        by_pr[pr] = [by_pr.get(pr, [0, 0])[0] + q * p - d, by_pr.get(pr, [0, 0])[1] + q * p - d - q * c]
    return dict(sales=tot, cost=cost, gp=tot - cost, orders=len(ROWS), aov=tot / len(ROWS), by_ch=by_ch, by_pr=by_pr)


def head(ws, cols, widths):
    ws.append(cols)
    for c in ws[ws.max_row]:
        c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor=NAVY)
        c.alignment = Alignment(wrap_text=True, vertical='center')
    for i, w in enumerate(widths):
        ws.column_dimensions[chr(65 + i)].width = w
    ws.freeze_panes = 'A2'


def build(path):
    wb = Workbook(); ws = wb.active; ws.title = 'Sales log'
    head(ws, ['Date', 'Channel', 'Product or service', 'Customer', 'Qty', 'Unit price', 'Discount', 'Sale amount',
              'Unit cost', 'Gross profit', 'Week'], [12, 11, 20, 16, 6, 10, 10, 12, 10, 12, 7])
    for i, (d, ch, pr, cu, q, p, disc, c) in enumerate(ROWS, start=2):
        ws.append([d, ch, pr, cu, q, p, disc, f'=E{i}*F{i}-G{i}', c, f'=H{i}-E{i}*I{i}', f'=WEEKNUM(A{i},21)'])
    for i in range(len(ROWS) + 2, 202):
        ws.append([None] * 7 + [f'=IF(E{i}="","",E{i}*F{i}-G{i})', None, f'=IF(E{i}="","",H{i}-E{i}*I{i})', f'=IF(A{i}="","",WEEKNUM(A{i},21))'])
    for r in ws.iter_rows(min_row=2):
        r[0].number_format = 'mmm d, yyyy'
        for k in (5, 6, 7, 8, 9): r[k].number_format = '$#,##0.00'
    s = wb.create_sheet('Summary')
    s['A1'] = 'Sales summary'; s['A1'].font = Font(bold=True, size=16, color=NAVY)
    kp = [('Total sales', "=SUM('Sales log'!H2:H201)", '$#,##0.00'),
          ('Orders (lines)', "=COUNT('Sales log'!E2:E201)", '0'),
          ('Average sale', '=IF(B4=0,0,B3/B4)', '$#,##0.00'),
          ('Gross profit', "=SUM('Sales log'!J2:J201)", '$#,##0.00'),
          ('Gross margin', '=IF(B3=0,0,B6/B3)', '0.0%')]
    for i, (k, f, nf) in enumerate(kp, start=3):
        s.cell(row=i, column=1, value=k).font = Font(bold=True); c = s.cell(row=i, column=2, value=f); c.number_format = nf
    s['A10'] = 'Sales by channel'; s['A10'].font = Font(bold=True, color=NAVY)
    for i, ch in enumerate(['Shop', 'Online', 'Market', 'Wholesale'], start=11):
        s.cell(row=i, column=1, value=ch)
        c = s.cell(row=i, column=2, value=f"=SUMIF('Sales log'!B$2:B$201,A{i},'Sales log'!H$2:H$201)"); c.number_format = '$#,##0.00'
        c = s.cell(row=i, column=3, value=f'=IF($B$3=0,0,B{i}/$B$3)'); c.number_format = '0%'
    s['A16'] = 'Sales by product'; s['A16'].font = Font(bold=True, color=NAVY)
    s['B16'] = 'Sales'; s['C16'] = 'Gross profit'
    for i, pr in enumerate(['Soy candle', 'Ceramic mug', 'Linen napkin set', 'Throw blanket'], start=17):
        s.cell(row=i, column=1, value=pr)
        c = s.cell(row=i, column=2, value=f"=SUMIF('Sales log'!C$2:C$201,A{i},'Sales log'!H$2:H$201)"); c.number_format = '$#,##0.00'
        c = s.cell(row=i, column=3, value=f"=SUMIF('Sales log'!C$2:C$201,A{i},'Sales log'!J$2:J$201)"); c.number_format = '$#,##0.00'
    s['A23'] = 'Replace the channel and product names with your own; the totals update automatically.'
    s['A23'].font = Font(italic=True, color='4C6068')
    s.column_dimensions['A'].width = 22; s.column_dimensions['B'].width = 14; s.column_dimensions['C'].width = 14
    a = wb.create_sheet('Sales activity')
    head(a, ['Date', 'Who', 'Lead or customer', 'Activity', 'Outcome', 'Next step', 'Next step date'], [12, 12, 20, 14, 26, 26, 14])
    a.append([date(2027, 1, 5), 'Owner', 'Cafe account', 'Call', 'Wants 24 candles a month', 'Send wholesale price list', date(2027, 1, 6)])
    a.append([date(2027, 1, 7), 'Owner', 'Cafe account', 'Delivery', 'First order delivered', 'Check sell-through', date(2027, 1, 21)])
    a.append([date(2027, 1, 8), 'Owner', 'Gift shop (new lead)', 'Email', 'Asked for samples', 'Drop off sample box', date(2027, 1, 12)])
    for r in a.iter_rows(min_row=2):
        r[0].number_format = r[6].number_format = 'mmm d, yyyy'
    wb.save(path)


if __name__ == '__main__':
    build(ROOT / 'downloads/sales-tracking-template.xlsx')
    print(summary())
