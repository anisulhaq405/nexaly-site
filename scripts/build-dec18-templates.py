"""Build the Dec 18 2026 downloadable templates:
- assets/downloads/inventory-count-sheet.xlsx (count sheet + review sheet with difference formulas, filled pouch example)
- assets/downloads/inventory-count-sheet.pdf (printable blank count sheet + the filled example)
- assets/downloads/trucking-cost-per-mile-spreadsheet.xlsx (trip cost + monthly cost-per-mile sheets, 500-mile example)
- assets/downloads/production-schedule-template.xlsx (job plan + weekly station schedule, three-job workshop example)
All examples are fictional and match the worked examples on their HTML pages.
"""
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import FormulaRule
from openpyxl.utils import get_column_letter as L
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets' / 'downloads'
NAVY = '193D48'
HF = Font(bold=True, color='FFFFFF'); HFILL = PatternFill('solid', fgColor=NAVY)
AMBER = PatternFill('solid', fgColor='FFF4D6'); GRAY = PatternFill('solid', fgColor='EEF2F2')
RED = PatternFill('solid', fgColor='F6D5CF')
thin = Side(style='thin', color='C3D4CE'); BOX = Border(top=thin, bottom=thin, left=thin, right=thin)


def title(ws, text, note):
    ws['A1'] = text; ws['A1'].font = Font(bold=True, size=14, color=NAVY)
    ws['A2'] = note; ws['A2'].alignment = Alignment(wrap_text=False)


def hdr(ws, row, cols, widths):
    for i, (t, w) in enumerate(zip(cols, widths), 1):
        c = ws.cell(row=row, column=i, value=t); c.font = HF; c.fill = HFILL; c.border = BOX
        c.alignment = Alignment(wrap_text=True, vertical='center'); ws.column_dimensions[L(i)].width = w
    ws.row_dimensions[row].height = 32


def put(ws, r, c, v, fill=None, fmt=None):
    cell = ws.cell(row=r, column=c, value=v); cell.border = BOX
    cell.alignment = Alignment(wrap_text=True, vertical='top')
    if fill: cell.fill = fill
    if fmt: cell.number_format = fmt
    return cell


# ---------------- inventory count sheet ----------------
COUNT_COLS = ['SKU', 'Description', 'Bin', 'Stock status', 'Unit', 'First count', 'Counter', 'Recount', 'Counter',
              'Final count', 'Snapshot qty', 'Difference', 'Movement ref', 'Cause / note', 'Approved by']
COUNT_W = [11, 24, 7, 13, 7, 9, 9, 9, 9, 9, 10, 11, 14, 30, 12]
EXAMPLE = [
    ('PCH-NV', 'Navy canvas pouch', 'A1', 'Sellable', 'each', 37, 'JL', 38, 'MK', 40, 'D-118',
     'Recount found 1 behind a carton. 2 shipped before cutoff, dispatch not posted.', 'Owner'),
    ('PCH-NT', 'Natural canvas pouch', 'B1', 'Sellable', 'each', 26, 'JL', 26, 'MK', 24, 'R-205',
     '2 received before cutoff, receipt not posted.', 'Owner'),
    ('PCH-NV', 'Navy canvas pouch', 'R1', 'Held return', 'each', 6, 'JL', 6, 'MK', 6, '', 'Not available for sale.', ''),
]


def count_sheet(ws, rows, n):
    ws['A3'] = 'Count ID:'; ws['C3'] = 'Date:'; ws['E3'] = 'Cutoff time:'; ws['H3'] = 'Location / zone:'; ws['L3'] = 'Page:'
    for ref in ('A3', 'C3', 'E3', 'H3', 'L3'): ws[ref].font = Font(bold=True)
    hdr(ws, 5, COUNT_COLS, COUNT_W)
    for k in range(n):
        r = 6 + k
        v = rows[k] if k < len(rows) else (None,) * 13
        sku, desc, binn, st, unit, c1, by1, c2, by2, snap, ref, note, appr = v
        for ci, val in [(1, sku), (2, desc), (3, binn), (4, st), (5, unit), (6, c1), (7, by1), (8, c2), (9, by2),
                        (11, snap), (13, ref), (14, note), (15, appr)]:
            put(ws, r, ci, val, AMBER)
        # Final count = recount when entered, otherwise first count
        put(ws, r, 10, f'=IF(H{r}<>"",H{r},IF(F{r}<>"",F{r},""))', GRAY)
        put(ws, r, 12, f'=IF(OR(J{r}="",K{r}=""),"",J{r}-K{r})', GRAY, '+0;-0;0')
    last = 5 + n
    ws.conditional_formatting.add(f'L6:L{last}', FormulaRule(formula=['AND(ISNUMBER(L6),L6<>0)'], fill=RED))
    t = last + 2
    ws.cell(row=t, column=9, value='Totals').font = Font(bold=True)
    put(ws, t, 10, f'=SUM(J6:J{last})', GRAY); put(ws, t, 11, f'=SUM(K6:K{last})', GRAY)
    put(ws, t, 12, f'=SUM(L6:L{last})', GRAY, '+0;-0;0')
    ws.cell(row=t + 1, column=9, value='Absolute difference').font = Font(bold=True)
    put(ws, t + 1, 12, f'=SUMIF(L6:L{last},">0")-SUMIF(L6:L{last},"<0")', GRAY)
    ws.cell(row=t + 2, column=1, value='A zero net total can still hide two wrong rows. Review every row with a difference, not only the total.')
    ws.freeze_panes = 'C6'
    ws.page_setup.orientation = 'landscape'; ws.page_setup.fitToWidth = 1; ws.sheet_properties.pageSetUpPr.fitToPage = True


def inventory_xlsx(path):
    wb = Workbook(); ws = wb.active; ws.title = 'Count sheet'
    title(ws, 'Inventory count sheet', 'Enter amber cells. Final count uses the recount when there is one. Difference = final count − snapshot quantity.')
    count_sheet(ws, [], 40)
    ex = wb.create_sheet('Filled example')
    title(ex, 'Inventory count sheet: filled example (fictional boutique)',
          'Snapshot at 9:00 a.m. Net difference is 0, but two rows are wrong (−2 and +2). Both causes are missing transactions, not losses.')
    count_sheet(ex, EXAMPLE, 12)
    ex['A3'] = 'Count ID: COUNT-1020'; ex['C3'] = 'Date: Oct 20'; ex['E3'] = 'Cutoff: 9:00 a.m.'; ex['H3'] = 'Location: backroom A'
    h = wb.create_sheet('How to use')
    h.column_dimensions['A'].width = 110
    steps = ['1. Fix the cutoff time and pause stock movements in the zone, or log every movement with its time.',
             '2. Print or share the Count sheet without the Snapshot qty column if you want a blind count.',
             '3. Count each bin once. Write the unit (each, pack, case) and convert packs to the stock unit.',
             '4. Recount any row that looks wrong. Keep the first count visible; the recount does not overwrite it.',
             '5. Enter the system snapshot quantity at the cutoff. Difference = final count − snapshot.',
             '6. For each difference, look for a missing receipt, dispatch or transfer before approving an adjustment.',
             '7. Post a quantity adjustment only for differences that stay unexplained, and record who approved it.']
    for i, s in enumerate(steps, 1): h.cell(row=i, column=1, value=s)
    wb.save(path)


pdfmetrics.registerFont(TTFont('NX', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('NXBold', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
NAVYc = HexColor('#193D48'); TEALc = HexColor('#176D66'); LINEc = HexColor('#C3D4CE'); MUTEDc = HexColor('#5B707A')
PDF_COLS = [('SKU', 58), ('Description', 120), ('Bin', 34), ('Status', 60), ('Unit', 34), ('1st count', 50), ('By', 30),
            ('Recount', 50), ('By', 30), ('Snapshot', 52), ('Diff.', 40), ('Movement ref / cause', 154)]


def inventory_pdf(path):
    w, h = landscape(letter)
    c = canvas.Canvas(str(path), pagesize=(w, h))
    c.setTitle('Inventory count sheet'); c.setAuthor('NexalyPlanner')

    def page(heading, sub, rows, n):
        c.setFillColor(NAVYc); c.setFont('NXBold', 17); c.drawString(36, h - 44, heading)
        c.setFont('NX', 8.5); c.setFillColor(MUTEDc); c.drawString(36, h - 60, sub)
        c.setFillColor(NAVYc); c.setFont('NX', 9)
        y0 = h - 84
        for x, lab in [(36, 'Count ID: ______________'), (196, 'Date: __________'), (316, 'Cutoff time: ________'),
                       (456, 'Location / zone: ________________'), (656, 'Counter: ________')]:
            c.drawString(x, y0, lab)
        y = y0 - 22; x = 36; rh = 19
        c.setFillColor(NAVYc); c.rect(36, y - 4, sum(cw for _, cw in PDF_COLS), rh, fill=1, stroke=0)
        c.setFillColor(HexColor('#FFFFFF')); c.setFont('NXBold', 7.5)
        for lab, cw in PDF_COLS:
            c.drawString(x + 3, y + 2, lab); x += cw
        c.setFont('NX', 7.5)
        for k in range(n):
            y -= rh; x = 36
            c.setStrokeColor(LINEc); c.line(36, y - 4, 36 + sum(cw for _, cw in PDF_COLS), y - 4)
            if k < len(rows):
                c.setFillColor(NAVYc)
                for val, (_, cw) in zip(rows[k], PDF_COLS):
                    c.drawString(x + 3, y + 2, str(val)[:int(cw / 4.3)]); x += cw
        xs = 36
        for _, cw in PDF_COLS:
            c.line(xs, y - 4, xs, y0 - 26 + rh); xs += cw
        c.line(xs, y - 4, xs, y0 - 26 + rh)
        c.setFont('NX', 7); c.setFillColor(MUTEDc)
        c.drawString(36, 24, 'Difference = final count (recount if done) − snapshot quantity at the cutoff. Check for missing receipts or dispatches before adjusting stock.')
        c.drawRightString(w - 36, 24, 'nexalyplanner.com/journal/inventory-count-sheet/')
        c.showPage()

    page('Inventory count sheet', 'Write one row per SKU, bin and stock status. Keep the first count; write the recount beside it.', [], 22)
    short = ['D-118 dispatch not posted', 'R-205 receipt not posted', 'Held return, not for sale']
    ex = [(s, d, b, st, u, c1, b1, c2, b2, sn, f'{(c2 or c1) - sn:+d}' if (c2 or c1) != sn else '0', short[i])
          for i, (s, d, b, st, u, c1, b1, c2, b2, sn, ref, note, _) in enumerate(EXAMPLE)]
    page('Inventory count sheet: filled example', 'Fictional boutique, COUNT-1020, backroom A, cutoff 9:00 a.m. Net difference 0, absolute difference 4.', ex, 8)
    c.save()


# ---------------- trucking cost per mile ----------------
def trucking_xlsx(path):
    wb = Workbook(); ws = wb.active; ws.title = 'Trip cost'
    title(ws, 'Trucking cost per mile: one trip', 'Amber cells are inputs. Example: 400 loaded + 100 empty miles. Cost per mile always uses total miles.')
    ws.column_dimensions['A'].width = 40; ws.column_dimensions['B'].width = 16; ws.column_dimensions['C'].width = 60
    rows = [('Loaded miles', 400, None, 'Miles driven with freight'),
            ('Empty (deadhead) miles', 100, None, 'Miles driven without paid freight'),
            ('Total miles', '=B4+B5', '#,##0', 'Loaded + empty'),
            ('Trip revenue (excluding pass-through tax)', 1500, '$#,##0.00', ''),
            ('Expected miles per gallon', 6.25, '0.00', ''),
            ('Fuel price per gallon', 4.00, '$#,##0.00', ''),
            ('Fuel gallons', '=IF(B8=0,"",B6/B8)', '#,##0.0', 'Total miles ÷ mpg'),
            ('Fuel cost', '=IF(B10="","",ROUND(B10*B9,2))', '$#,##0.00', 'Gallons × fuel price'),
            ('Maintenance allowance per mile', 0.20, '$#,##0.00', 'Tires, repairs and service set aside per mile'),
            ('Maintenance allowance', '=ROUND(B6*B12,2)', '$#,##0.00', 'Total miles × allowance'),
            ('Driver cost', 300, '$#,##0.00', ''),
            ('Tolls', 50, '$#,##0.00', ''),
            ('Fixed operating allocation (insurance, truck payment, permits)', 100, '$#,##0.00', 'Share of monthly fixed costs for this trip'),
            ('Other trip costs', 0, '$#,##0.00', ''),
            ('Total trip cost', '=SUM(B11,B13,B14:B17)', '$#,##0.00', ''),
            ('Cost per total mile', '=IF(B6=0,"",B18/B6)', '$#,##0.000', 'Total trip cost ÷ total miles'),
            ('Revenue per total mile', '=IF(B6=0,"",B7/B6)', '$#,##0.000', ''),
            ('Revenue per loaded mile', '=IF(B4=0,"",B7/B4)', '$#,##0.000', ''),
            ('Trip operating remainder', '=B7-B18', '$#,##0.00', 'Revenue − total trip cost (before tax)')]
    for i, (lab, val, fmt, note) in enumerate(rows, 4):
        put(ws, i, 1, lab).font = Font(bold=lab in ('Total trip cost', 'Cost per total mile', 'Trip operating remainder'))
        put(ws, i, 2, val, GRAY if isinstance(val, str) else AMBER, fmt); put(ws, i, 3, note)
    m = wb.create_sheet('Monthly cost per mile')
    title(m, 'Trucking cost per mile: monthly', 'Use a full month of costs and odometer miles for a steadier number than one trip.')
    m.column_dimensions['A'].width = 38; m.column_dimensions['B'].width = 14; m.column_dimensions['C'].width = 14; m.column_dimensions['D'].width = 50
    hdr(m, 4, ['Cost', 'Fixed / variable', 'Month amount', 'Notes'], [38, 16, 14, 50])
    costs = [('Truck payment or lease', 'Fixed', 2400), ('Insurance', 'Fixed', 1100), ('Permits, plates and licenses', 'Fixed', 150),
             ('Phone, ELD and software', 'Fixed', 120), ('Driver pay (including your own)', 'Variable', 6000), ('Fuel', 'Variable', 5200),
             ('Maintenance and tires', 'Variable', 1300), ('Tolls and scales', 'Variable', 400), ('Other', 'Variable', 0)]
    for k in range(14):
        r = 5 + k; v = costs[k] if k < len(costs) else (None, None, None)
        put(m, r, 1, v[0], AMBER); put(m, r, 2, v[1], AMBER); put(m, r, 3, v[2], AMBER, '$#,##0'); put(m, r, 4, None, AMBER)
    put(m, 20, 1, 'Total miles this month (loaded + empty)').font = Font(bold=True); put(m, 20, 3, 10000, AMBER, '#,##0')
    put(m, 21, 1, 'Fixed costs').font = Font(bold=True); put(m, 21, 3, '=SUMIF(B5:B18,"Fixed",C5:C18)', GRAY, '$#,##0')
    put(m, 22, 1, 'Variable costs').font = Font(bold=True); put(m, 22, 3, '=SUMIF(B5:B18,"Variable",C5:C18)', GRAY, '$#,##0')
    put(m, 23, 1, 'Fixed cost per mile').font = Font(bold=True); put(m, 23, 3, '=IF(C20=0,"",C21/C20)', GRAY, '$#,##0.000')
    put(m, 24, 1, 'Variable cost per mile').font = Font(bold=True); put(m, 24, 3, '=IF(C20=0,"",C22/C20)', GRAY, '$#,##0.000')
    put(m, 25, 1, 'Total cost per mile').font = Font(bold=True); put(m, 25, 3, '=IF(C20=0,"",(C21+C22)/C20)', GRAY, '$#,##0.000')
    m['A27'] = 'Fictional example figures. Replace them with your own bills and odometer readings.'
    wb.save(path)


# ---------------- production schedule ----------------
JOBS = [('J-101', 'Navy pouches', 60, 0.5, 3, 0.5, 'Materials checked', 'Monday'),
        ('J-102', 'Natural totes', 40, 0.75, 6, 0.75, 'Fabric due Tuesday, check on receipt', 'Wednesday'),
        ('J-103', 'Zip cases', 30, 0.5, 5, 0.5, 'Materials checked', 'Tuesday')]


def production_xlsx(path):
    wb = Workbook(); ws = wb.active; ws.title = 'Job plan'
    title(ws, 'Production schedule: job plan', 'Planned hours = setup + quantity × minutes per unit ÷ 60 + check/pack. Example: three jobs on sewing station S1.')
    hdr(ws, 4, ['Job', 'Product', 'Quantity', 'Setup h', 'Min per unit', 'Run h', 'Check / pack h', 'Planned h', 'Station',
                'Ready condition', 'Scheduled day', 'Done qty', 'Actual h', 'Status'],
        [8, 18, 9, 8, 9, 8, 9, 9, 9, 30, 12, 9, 9, 12])
    for k in range(25):
        r = 5 + k; v = JOBS[k] if k < len(JOBS) else (None,) * 8
        job, prod, q, su, mpu, ck, ready, day = v
        for ci, val, fmt in [(1, job, None), (2, prod, None), (3, q, None), (4, su, '0.00'), (5, mpu, '0.0'),
                             (7, ck, '0.00'), (9, 'S1' if job else None, None), (10, ready, None), (11, day, None)]:
            put(ws, r, ci, val, AMBER, fmt)
        put(ws, r, 6, f'=IF(OR(C{r}="",E{r}=""),"",C{r}*E{r}/60)', GRAY, '0.00')
        put(ws, r, 8, f'=IF(F{r}="","",D{r}+F{r}+G{r})', GRAY, '0.00')
        for ci in (12, 13, 14): put(ws, r, ci, None, AMBER)
    put(ws, 31, 7, 'Total load').font = Font(bold=True); put(ws, 31, 8, '=SUM(H5:H29)', GRAY, '0.00')
    ws.freeze_panes = 'C5'
    wk = wb.create_sheet('Weekly schedule')
    title(wk, 'Production schedule: weekly station view', 'Available hours = open hours − breaks, maintenance and admin. Booked hours add up from the Job plan.')
    hdr(wk, 4, ['Day', 'Open h', 'Deductions h', 'Available h', 'Booked h', 'Unallocated h', 'Jobs on S1', 'Note'],
        [12, 9, 11, 11, 10, 13, 26, 40])
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
    notes = {'Wednesday': 'J-102 is conditional until the fabric receipt is checked.'}
    for i, d in enumerate(days):
        r = 5 + i
        put(wk, r, 1, d); put(wk, r, 2, 8, AMBER); put(wk, r, 3, 2, AMBER)
        put(wk, r, 4, f'=B{r}-C{r}', GRAY)
        put(wk, r, 5, f"=SUMIF('Job plan'!K$5:K$29,A{r},'Job plan'!H$5:H$29)", GRAY, '0.00')
        put(wk, r, 6, f'=D{r}-E{r}', GRAY, '0.00')
        put(wk, r, 7, ', '.join(j[0] for j in JOBS if j[7] == d) or 'Unallocated', AMBER)
        put(wk, r, 8, notes.get(d), AMBER)
    wk.conditional_formatting.add('F5:F9', FormulaRule(formula=['F5<0'], fill=RED))
    put(wk, 11, 1, 'Week').font = Font(bold=True)
    for col in 'BCDEF':
        put(wk, 11, ' BCDEF'.index(col) + 1, f'=SUM({col}5:{col}9)', GRAY, '0.00')
    put(wk, 12, 1, 'Booked share').font = Font(bold=True); put(wk, 12, 5, '=IF(D11=0,"",E11/D11)', GRAY, '0.0%')
    wk['A14'] = 'A negative unallocated cell (red) means that day is over capacity, even if the week as a whole has spare hours.'
    wb.save(path)


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    inventory_xlsx(OUT / 'inventory-count-sheet.xlsx')
    inventory_pdf(OUT / 'inventory-count-sheet.pdf')
    trucking_xlsx(OUT / 'trucking-cost-per-mile-spreadsheet.xlsx')
    production_xlsx(OUT / 'production-schedule-template.xlsx')
    print('built 4 files')
