"""Day 1 of the 30-day plan (31 Dec 2026). Builds:
- assets/downloads/2027-monthly-calendar.pdf (+ -monday-start) : 12 landscape month pages with US holidays
- assets/downloads/<month>-2027-calendar.pdf                    : one PDF per month (Sunday start)
- downloads/2027-monthly-calendar.docx / .xlsx                  : editable versions (12 months)
- assets/downloads/grocery-list-template.pdf                    : list by store section, meal plan + list, staples, example
- downloads/grocery-list-template.xlsx                          : list with sections, prices, totals by section
Federal holidays follow 5 U.S.C. 6103 and the OPM rule for weekend dates (Saturday -> Friday, Sunday -> Monday).
Usage: python3 scripts/build-dec31-day1.py   (needs LibreOffice for Excel values)
"""
import calendar
import datetime as dt
import importlib.util
from pathlib import Path

from dateutil.easter import easter
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.shared import Pt, RGBColor, Inches
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import landscape, letter

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('p22', ROOT / 'scripts/build-dec22-printables.py')
p22 = importlib.util.module_from_spec(spec); spec.loader.exec_module(p22)
new, foot, header, text, ctext, wrap, checkbox, save_calculated = p22.new, p22.foot, p22.header, p22.text, p22.ctext, p22.wrap, p22.checkbox, p22.save_calculated
NAVY, TEAL, LINE, MUTED, SOFT, TERRA = p22.NAVY, p22.TEAL, p22.LINE, p22.MUTED, p22.SOFT, p22.TERRA
OUT, XL = p22.OUT, p22.XL
Y = 2027


def nth(month, weekday, n):
    days = [d for d in calendar.Calendar().itermonthdates(Y, month) if d.month == month and d.weekday() == weekday]
    return days[n]


def observed(d):
    return d - dt.timedelta(days=1) if d.weekday() == 5 else d + dt.timedelta(days=1) if d.weekday() == 6 else d


FEDERAL = [(dt.date(Y, 1, 1), "New Year's Day"), (nth(1, 0, 2), 'Martin Luther King Jr. Day'), (nth(2, 0, 2), "Washington's Birthday (Presidents' Day)"),
           (nth(5, 0, -1), 'Memorial Day'), (dt.date(Y, 6, 19), 'Juneteenth'), (dt.date(Y, 7, 4), 'Independence Day'),
           (nth(9, 0, 0), 'Labor Day'), (nth(10, 0, 1), 'Columbus Day'), (dt.date(Y, 11, 11), 'Veterans Day'),
           (nth(11, 3, 3), 'Thanksgiving Day'), (dt.date(Y, 12, 25), 'Christmas Day')]
OBSERVED = [(observed(d), n + ' (observed)') for d, n in FEDERAL if observed(d) != d]
OBSERVED.append((observed(dt.date(Y + 1, 1, 1)), "New Year's Day 2028 (observed)"))
E = easter(Y)
OTHER = [(dt.date(Y, 2, 2), 'Groundhog Day'), (E - dt.timedelta(days=47), 'Mardi Gras'), (dt.date(Y, 2, 14), "Valentine's Day"),
         (nth(3, 6, 1), 'Daylight saving time starts'), (dt.date(Y, 3, 17), "St. Patrick's Day"), (E - dt.timedelta(days=2), 'Good Friday'),
         (E, 'Easter Sunday'), (dt.date(Y, 4, 15), 'Tax Day (usual deadline)'), (dt.date(Y, 4, 22), 'Earth Day'), (nth(5, 6, 1), "Mother's Day"),
         (nth(6, 6, 2), "Father's Day"), (dt.date(Y, 10, 31), 'Halloween'), (nth(11, 6, 0), 'Daylight saving time ends'),
         (dt.date(Y, 12, 24), 'Christmas Eve'), (dt.date(Y, 12, 31), "New Year's Eve")]
LABELS = {}
for kind, lst in (('fed', FEDERAL), ('obs', OBSERVED), ('other', OTHER)):
    for d, n in lst:
        LABELS.setdefault(d, []).append((kind, n))
MONTHS = [calendar.month_name[m] for m in range(1, 13)]


def month_page(c, m, monday=False):
    W, H = landscape(letter)
    c.setFillColor(NAVY); c.rect(0, H - 64, W, 64, fill=1, stroke=0)
    c.setFillColor(white); c.setFont('NXSerif', 26); c.drawString(36, H - 44, f'{MONTHS[m - 1]} {Y}')
    c.setFont('NX', 8.5); c.drawRightString(W - 36, H - 40, 'US federal holidays in bold · observed days marked · other dates in grey')
    cal = calendar.Calendar(firstweekday=0 if monday else 6)
    weeks = cal.monthdatescalendar(Y, m)
    names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'] if monday else \
        ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
    x0, top, bottom = 30, H - 76, 92
    cw = (W - 60) / 7; head = 20; rh = (top - bottom - head) / len(weeks)
    c.setFillColor(SOFT); c.rect(x0, top - head, W - 60, head, fill=1, stroke=0)
    for i, n in enumerate(names):
        ctext(c, x0 + cw * i + cw / 2, top - 14, n, 9, 'NXBold')
    for r, wk in enumerate(weeks):
        for i, d in enumerate(wk):
            x, y = x0 + cw * i, top - head - rh * (r + 1)
            c.setStrokeColor(LINE); c.setLineWidth(0.7); c.rect(x, y, cw, rh, fill=0, stroke=1)
            if d.month != m:
                text(c, x + 5, y + rh - 13, str(d.day), 9, 'NX', LINE); continue
            labs = LABELS.get(d, [])
            if any(k == 'fed' for k, _ in labs):
                c.setFillColor(HexColor('#fbeee8')); c.rect(x + .6, y + .6, cw - 1.2, rh - 1.2, fill=1, stroke=0)
            text(c, x + 5, y + rh - 14, str(d.day), 11, 'NXBold', TERRA if any(k in ('fed', 'obs') for k, _ in labs) else NAVY)
            yy = y + rh - 26
            for k, n in labs:
                for part in wrap_lines(c, n, cw - 10, 6.6):
                    text(c, x + 5, yy, part, 6.6, 'NXBold' if k == 'fed' else 'NX', TERRA if k != 'other' else MUTED); yy -= 8
    c.setLineWidth(1)
    # notes strip
    c.setStrokeColor(LINE); c.roundRect(30, 30, W - 60, 52, 5, fill=0, stroke=1)
    text(c, 40, 68, 'NOTES / GOALS FOR THE MONTH', 7.5, 'NXBold', TEAL)
    for k in range(2):
        c.line(40, 52 - k * 14, W - 40, 52 - k * 14)
    c.setFont('NX', 7); c.setFillColor(MUTED)
    c.drawCentredString(W / 2, 16, f'Free {Y} monthly calendar from nexalyplanner.com · ' + ('Monday start' if monday else 'Sunday start'))


def wrap_lines(c, s, width, size):
    out, line = [], ''
    for w in s.split():
        t = (line + ' ' + w).strip()
        if c.stringWidth(t, 'NX', size) > width and line:
            out.append(line); line = w
        else:
            line = t
    return out + [line]


def calendar_pdfs():
    W, H = landscape(letter)
    for monday in (False, True):
        name = f'{Y}-monthly-calendar' + ('-monday-start' if monday else '') + '.pdf'
        c = new(OUT / name, f'{Y} Monthly Calendar with US Holidays | NexalyPlanner', size=(W, H))
        for m in range(1, 13):
            month_page(c, m, monday); c.showPage()
        c.save()
    for m in range(1, 13):
        c = new(OUT / f'{MONTHS[m - 1].lower()}-{Y}-calendar.pdf', f'{MONTHS[m - 1]} {Y} Calendar | NexalyPlanner', size=(W, H))
        month_page(c, m); c.showPage(); c.save()


def calendar_docx():
    doc = Document()
    for s in doc.sections:
        s.orientation = WD_ORIENT.LANDSCAPE; s.page_width, s.page_height = Inches(11), Inches(8.5)
        s.left_margin = s.right_margin = Inches(0.5); s.top_margin = s.bottom_margin = Inches(0.5)
    st = doc.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(9)
    for m in range(1, 13):
        if m > 1:
            doc.add_page_break()
        h = doc.add_paragraph(); r = h.add_run(f'{MONTHS[m - 1]} {Y}'); r.bold = True; r.font.size = Pt(24); r.font.color.rgb = RGBColor(0x19, 0x3d, 0x48)
        weeks = calendar.Calendar(firstweekday=6).monthdatescalendar(Y, m)
        t = doc.add_table(rows=len(weeks) + 1, cols=7); t.style = 'Table Grid'
        for i, n in enumerate(['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']):
            cell = t.rows[0].cells[i]; cell.text = ''; rr = cell.paragraphs[0].add_run(n); rr.bold = True
        for ri, wk in enumerate(weeks, 1):
            t.rows[ri].height = Inches(5.6 / len(weeks))
            for i, d in enumerate(wk):
                cell = t.rows[ri].cells[i]; cell.text = ''
                if d.month != m:
                    continue
                p = cell.paragraphs[0]; rr = p.add_run(str(d.day)); rr.bold = True; rr.font.size = Pt(12)
                for k, n in LABELS.get(d, []):
                    q = cell.add_paragraph(); rq = q.add_run(n); rq.font.size = Pt(7); rq.bold = k == 'fed'
                    rq.font.color.rgb = RGBColor(0xc5, 0x6a, 0x4a) if k != 'other' else RGBColor(0x4c, 0x60, 0x68)
        n = doc.add_paragraph(); rn = n.add_run('Notes: ____________________________________________________________________________________________')
        rn.font.size = Pt(9)
    doc.core_properties.title = f'{Y} Monthly Calendar (editable) | NexalyPlanner'; doc.core_properties.author = 'NexalyPlanner'
    doc.save(XL / f'{Y}-monthly-calendar.docx')


def calendar_xlsx():
    wb = Workbook(); wb.remove(wb.active)
    thin = Side(style='thin', color='C3D4CE'); bd = Border(left=thin, right=thin, top=thin, bottom=thin)
    for m in range(1, 13):
        ws = wb.create_sheet(MONTHS[m - 1][:3])
        ws['A1'] = f'{MONTHS[m - 1]} {Y}'; ws['A1'].font = Font(bold=True, size=20, color='193D48')
        ws['A2'] = 'Type in any cell under the date. US federal holidays are in bold.'; ws['A2'].font = Font(italic=True, color='4C6068', size=9)
        for i, n in enumerate(['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']):
            cl = ws.cell(row=3, column=i + 1, value=n); cl.font = Font(bold=True, color='FFFFFF'); cl.fill = PatternFill('solid', fgColor='193D48')
            cl.alignment = Alignment(horizontal='center'); ws.column_dimensions[cl.column_letter].width = 22
        for ri, wk in enumerate(calendar.Calendar(firstweekday=6).monthdatescalendar(Y, m)):
            r = 4 + ri * 2
            for i, d in enumerate(wk):
                a = ws.cell(row=r, column=i + 1); b = ws.cell(row=r + 1, column=i + 1)
                a.border = bd; b.border = bd; b.alignment = Alignment(wrap_text=True, vertical='top')
                if d.month == m:
                    a.value = d; a.number_format = 'd'; a.font = Font(bold=True, size=12)
                    labs = LABELS.get(d, [])
                    if labs:
                        b.value = '\n'.join(n for _, n in labs)
                        b.font = Font(bold=any(k == 'fed' for k, _ in labs), size=8, color='C56A4A' if any(k != 'other' for k, _ in labs) else '4C6068')
                    if any(k == 'fed' for k, _ in labs):
                        a.fill = b.fill = PatternFill('solid', fgColor='FBEEE8')
            ws.row_dimensions[r + 1].height = 62
        ws.page_setup.orientation = 'landscape'; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 1
        ws.sheet_properties.pageSetUpPr.fitToPage = True
    hs = wb.create_sheet('Holidays', 0)
    hs['A1'] = f'US holidays and key dates {Y}'; hs['A1'].font = Font(bold=True, size=16, color='193D48')
    for i, h in enumerate(['Date', 'Day', 'Holiday or date', 'Type'], 1):
        cl = hs.cell(row=3, column=i, value=h); cl.font = Font(bold=True, color='FFFFFF'); cl.fill = PatternFill('solid', fgColor='193D48')
    rows = sorted([(d, n, 'Federal holiday') for d, n in FEDERAL] + [(d, n, 'Day off for federal staff') for d, n in OBSERVED] + [(d, n, 'Observance') for d, n in OTHER])
    for r, (d, n, k) in enumerate(rows, 4):
        hs.cell(row=r, column=1, value=d).number_format = 'mmm d, yyyy'; hs.cell(row=r, column=2, value=f'=TEXT(A{r},"dddd")')
        hs.cell(row=r, column=3, value=n); hs.cell(row=r, column=4, value=k)
    for col, w in zip('ABCD', [16, 13, 44, 26]):
        hs.column_dimensions[col].width = w
    save_calculated(wb, XL / f'{Y}-monthly-calendar.xlsx')


SECTIONS = ['Produce', 'Meat & seafood', 'Dairy & eggs', 'Bakery & bread', 'Pantry & dry goods', 'Canned & jarred', 'Frozen',
            'Snacks & drinks', 'Household & cleaning', 'Personal care & pharmacy']
STAPLES = {'Produce': ['Bananas', 'Apples', 'Onions', 'Garlic', 'Potatoes', 'Carrots', 'Lettuce / salad', 'Tomatoes', 'Lemons / limes'],
           'Dairy & eggs': ['Milk', 'Eggs', 'Butter', 'Cheese', 'Yogurt'],
           'Pantry & dry goods': ['Rice', 'Pasta', 'Flour', 'Sugar', 'Oil', 'Salt & pepper', 'Cereal / oats', 'Peanut butter', 'Coffee / tea'],
           'Canned & jarred': ['Canned tomatoes', 'Beans', 'Tuna', 'Broth / stock', 'Pasta sauce'],
           'Frozen': ['Frozen vegetables', 'Frozen fruit', 'Ice cream'],
           'Household & cleaning': ['Paper towels', 'Toilet paper', 'Dish soap', 'Laundry detergent', 'Trash bags', 'Foil / wrap'],
           'Personal care & pharmacy': ['Toothpaste', 'Shampoo', 'Soap / body wash', 'Deodorant', 'Pain reliever']}
EXAMPLE = [('Produce', 'Bananas', '1 bunch', 1.69), ('Produce', 'Onions', '3 lb bag', 3.49), ('Produce', 'Broccoli', '2 heads', 4.00),
           ('Produce', 'Apples', '6', 4.50), ('Meat & seafood', 'Chicken thighs', '3 lb', 8.97), ('Meat & seafood', 'Ground beef', '1 lb', 5.99),
           ('Dairy & eggs', 'Eggs', '1 dozen', 3.29), ('Dairy & eggs', 'Milk', '1 gal', 3.89), ('Dairy & eggs', 'Shredded cheese', '8 oz', 2.99),
           ('Bakery & bread', 'Sandwich bread', '1 loaf', 2.79), ('Pantry & dry goods', 'Rice', '2 lb', 2.49), ('Pantry & dry goods', 'Pasta', '2 boxes', 2.58),
           ('Canned & jarred', 'Pasta sauce', '1 jar', 2.99), ('Canned & jarred', 'Black beans', '2 cans', 1.98), ('Frozen', 'Mixed vegetables', '2 bags', 3.98),
           ('Snacks & drinks', 'Granola bars', '1 box', 3.49), ('Household & cleaning', 'Dish soap', '1', 2.99)]


def grocery_pdf():
    W, H = letter
    c = new(OUT / 'grocery-list-template.pdf', 'Printable Grocery List Template | NexalyPlanner')
    # page 1: list by store section
    header(c, 'Grocery list', 'Week of: ____________   Store: ____________   Budget: $________')
    cols = [(36, H - 96), (W / 2 + 6, H - 96)]
    per = 5; gap = (H - 96 - 44) / per
    for i, s in enumerate(SECTIONS):
        x, top = cols[i // per]; y = top - (i % per) * gap; w = W / 2 - 42
        c.setFillColor(SOFT); c.roundRect(x, y - 18, w, 18, 4, fill=1, stroke=0); text(c, x + 8, y - 12, s.upper(), 8, 'NXBold', TEAL)
        yy = y - 36
        while yy > y - gap + 8:
            checkbox(c, x + 4, yy - 1, 8); c.setStrokeColor(LINE); c.line(x + 18, yy - 1, x + w - 46, yy - 1); c.line(x + w - 40, yy - 1, x + w, yy - 1)
            yy -= 17
        text(c, x + w - 30, y - 30, 'qty', 6.5, 'NX', MUTED)
    foot(c); c.showPage()
    # page 2: meal plan + list
    header(c, 'Weekly meal plan + grocery list', 'Plan the meals first, then list only what you need for them')
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    x, top = 36, H - 96; lw = 340; rh = (top - 60) / 8
    c.setFillColor(NAVY); c.rect(x, top - 18, lw, 18, fill=1, stroke=0)
    for lab, off in (('Day', 6), ('Breakfast', 66), ('Lunch', 156), ('Dinner', 246)):
        text(c, x + off, top - 13, lab, 8, 'NXBold', white)
    for i, d in enumerate(days):
        y = top - 18 - (i + 1) * rh
        c.setStrokeColor(LINE); c.rect(x, y, lw, rh, fill=0, stroke=1)
        for off in (60, 150, 240):
            c.line(x + off, y, x + off, y + rh)
        text(c, x + 6, y + rh - 14, d[:3], 9, 'NXBold')
    x2 = x + lw + 16; w2 = W - x2 - 36
    c.setFillColor(SOFT); c.roundRect(x2, top - 18, w2, 18, 4, fill=1, stroke=0); text(c, x2 + 8, top - 12, 'SHOPPING LIST', 8, 'NXBold', TEAL)
    yy = top - 36
    while yy > 60:
        checkbox(c, x2 + 4, yy - 1, 8); c.setStrokeColor(LINE); c.line(x2 + 18, yy - 1, x2 + w2, yy - 1); yy -= 17
    foot(c); c.showPage()
    # page 3: staples checklist
    header(c, 'Pantry staples checklist', 'Check the kitchen before you shop. Circle what is running low, then copy it to your list')
    x, y = 36, H - 100; colw = (W - 72) / 3; col = 0
    for s, items in STAPLES.items():
        need = 22 + len(items) * 15
        if y - need < 50:
            col += 1; y = H - 100; x = 36 + col * colw
        text(c, x, y, s.upper(), 8, 'NXBold', TEAL); y -= 16
        for it in items:
            checkbox(c, x, y - 1, 8); text(c, x + 14, y, it, 8.5); y -= 15
        y -= 10
    foot(c); c.showPage()
    # page 4: filled example
    header(c, 'Filled example', 'A one-week list for two adults, sorted by section with estimated prices')
    p22.table(c, 36, H - 96, [('Section', 150), ('Item', 170), ('Quantity', 100), ('Est. price', 80), ('Got it', 40)], len(EXAMPLE) + 1, row_h=20,
              data=[[s, i, q, f'${p:.2f}', ''] for s, i, q, p in EXAMPLE] + [['', 'Estimated total', '', f'${sum(p for *_, p in EXAMPLE):.2f}', '']])
    wrap(c, 36, 120, 'Prices are fictional examples for planning only; prices vary by store and region. Tip: write the list in the order you walk the '
         'store, and keep a running total so you know before checkout whether you are on budget.', W - 72, 9, color=MUTED)
    foot(c); c.showPage(); c.save()


def grocery_xlsx():
    wb = Workbook(); ws = wb.active; ws.title = 'Grocery list'
    thin = Side(style='thin', color='C3D4CE'); bd = Border(left=thin, right=thin, top=thin, bottom=thin)
    ws['A1'] = 'Grocery list'; ws['A1'].font = Font(bold=True, size=18, color='193D48')
    ws['A2'] = 'Budget ($)'; ws['B2'] = 120; ws['D2'] = 'Estimated total'; ws['E2'] = '=SUM(E5:E104)'; ws['F2'] = '=IF(E2>B2,"Over budget","Within budget")'
    for k in ('A2', 'D2'):
        ws[k].font = Font(bold=True)
    ws['E2'].number_format = ws['B2'].number_format = '$#,##0.00'
    hd = ['Section', 'Item', 'Quantity', 'Price each ($)', 'Line total ($)', 'Got it? (Y)']
    for i, h in enumerate(hd, 1):
        cl = ws.cell(row=4, column=i, value=h); cl.font = Font(bold=True, color='FFFFFF'); cl.fill = PatternFill('solid', fgColor='193D48')
    dv = DataValidation(type='list', formula1='=Sections!$A$1:$A$10', allow_blank=True); ws.add_data_validation(dv)
    yn = DataValidation(type='list', formula1='"Y,N"', allow_blank=True); ws.add_data_validation(yn)
    qty = {'1 bunch': 1, '3 lb bag': 1, '2 heads': 2, '6': 6, '3 lb': 3, '1 lb': 1, '1 dozen': 1, '1 gal': 1, '8 oz': 1, '1 loaf': 1, '2 lb': 1,
           '2 boxes': 2, '1 jar': 1, '2 cans': 2, '2 bags': 2, '1 box': 1, '1': 1}
    for r in range(5, 105):
        dv.add(f'A{r}'); yn.add(f'F{r}')
        ws[f'E{r}'] = f'=IF(OR(C{r}="",D{r}=""),"",C{r}*D{r})'
        for col in 'ABCDEF':
            ws[f'{col}{r}'].border = bd
        ws[f'D{r}'].number_format = ws[f'E{r}'].number_format = '$#,##0.00'
    for r, (s, i, q, p) in enumerate(EXAMPLE, 5):
        n = qty[q]
        ws[f'A{r}'] = s; ws[f'B{r}'] = i + ('' if n == 1 else f' ({q})'); ws[f'C{r}'] = n; ws[f'D{r}'] = round(p / n, 2)
    for col, w in zip('ABCDEF', [26, 32, 10, 14, 14, 12]):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = 'A5'
    sm = wb.create_sheet('By section')
    sm['A1'] = 'Estimated spend by section'; sm['A1'].font = Font(bold=True, size=14, color='193D48')
    for i, h in enumerate(['Section', 'Items', 'Estimated ($)'], 1):
        cl = sm.cell(row=3, column=i, value=h); cl.font = Font(bold=True, color='FFFFFF'); cl.fill = PatternFill('solid', fgColor='193D48')
    for r, s in enumerate(SECTIONS + ['Other'], 4):
        sm[f'A{r}'] = s; sm[f'B{r}'] = f"=COUNTIF('Grocery list'!$A$5:$A$104,A{r})"
        sm[f'C{r}'] = f"=SUMIF('Grocery list'!$A$5:$A$104,A{r},'Grocery list'!$E$5:$E$104)"; sm[f'C{r}'].number_format = '$#,##0.00'
    sm['A15'] = 'Total'; sm['A15'].font = Font(bold=True); sm['C15'] = '=SUM(C4:C14)'; sm['C15'].number_format = '$#,##0.00'
    sm.column_dimensions['A'].width = 28; sm.column_dimensions['C'].width = 16
    mp = wb.create_sheet('Meal plan')
    mp['A1'] = 'Weekly meal plan'; mp['A1'].font = Font(bold=True, size=14, color='193D48')
    for i, h in enumerate(['Day', 'Breakfast', 'Lunch', 'Dinner', 'Ingredients to buy'], 1):
        cl = mp.cell(row=3, column=i, value=h); cl.font = Font(bold=True, color='FFFFFF'); cl.fill = PatternFill('solid', fgColor='193D48')
        mp.column_dimensions[cl.column_letter].width = 14 if i == 1 else 26
    for r, d in enumerate(['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'], 4):
        mp[f'A{r}'] = d; mp.row_dimensions[r].height = 30
    sc = wb.create_sheet('Sections')
    for r, s in enumerate(SECTIONS + ['Other'], 1):
        sc[f'A{r}'] = s
    sc.sheet_state = 'hidden'
    dv.formula1 = '=Sections!$A$1:$A$11'
    save_calculated(wb, XL / 'grocery-list-template.xlsx')


if __name__ == '__main__':
    calendar_pdfs(); calendar_docx(); calendar_xlsx(); grocery_pdf(); grocery_xlsx()
    for d, n in sorted(FEDERAL + OBSERVED):
        print(d, d.strftime('%a'), n)
