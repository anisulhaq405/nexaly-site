"""Catering menu costing sheet (1 Jan 2027) -> downloads/catering-menu-costing-sheet.xlsx
Usage: python3 scripts/build-jan01-catering.py   (needs LibreOffice for Excel values)
"""
import importlib.util
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Border, Font, PatternFill, Side

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('p22', ROOT / 'scripts/build-dec22-printables.py')
p22 = importlib.util.module_from_spec(spec); spec.loader.exec_module(p22)
XL, save_calculated = p22.XL, p22.save_calculated
thin = Side(style='thin', color='C3D4CE'); BD = Border(left=thin, right=thin, top=thin, bottom=thin)
HEAD = dict(font=Font(bold=True, color='FFFFFF'), fill=PatternFill('solid', fgColor='193D48'))


def hdr(ws, row, names, widths):
    for i, (n, w) in enumerate(zip(names, widths), 1):
        c = ws.cell(row=row, column=i, value=n); c.font = HEAD['font']; c.fill = HEAD['fill']
        ws.column_dimensions[c.column_letter].width = w


wb = Workbook(); ws = wb.active; ws.title = 'Menu costing'
ws['A1'] = 'Catering menu costing'; ws['A1'].font = Font(bold=True, size=18, color='193D48')
for r, (k, v) in enumerate([('Guests', 100), ('Price per guest ($)', 38), ('Extra buffer (%)', 0)], 2):
    ws[f'A{r}'] = k; ws[f'A{r}'].font = Font(bold=True); ws[f'B{r}'] = v
ws['B4'].number_format = '0%'
hdr(ws, 6, ['Dish or item', 'Portion per guest', 'Unit', 'Yield (cooked/raw)', 'Quantity to buy', 'Price per unit ($)', 'Cost ($)', 'Cost per guest ($)'],
    [34, 16, 10, 16, 16, 16, 12, 16])
rows = [('Herb roast chicken thighs (oz cooked)', 5, 'lb', 0.68, None, 3.50), ('Vegetable lasagna', 0.04, 'pan', 1, None, 24.00),
        ('Roasted potatoes (oz)', 4, 'lb', 0.83, None, 1.20), ('Green beans (oz)', 3, 'lb', 0.85, None, 2.50), ('Salad greens (oz)', 1.25, 'lb', 1, None, 7.75),
        ('Rolls', 1.5, 'each', 1, None, 0.36), ('Brownies (incl. 10% extra)', 1.1, 'each', 1, None, 0.60), ('Lemonade and iced tea (cups)', 3, 'gallon', 1, None, 2.56),
        ('Disposables set (incl. 10% extra)', 1.1, 'set', 1, None, 0.80)]
for i, (name, por, unit, yld, _, price) in enumerate(rows, 7):
    ws[f'A{i}'] = name; ws[f'B{i}'] = por; ws[f'C{i}'] = unit; ws[f'D{i}'] = yld; ws[f'F{i}'] = price
    if unit == 'lb':
        ws[f'E{i}'] = f'=ROUNDUP($B$2*(1+$B$4)*B{i}/16/D{i},0)'
    elif unit == 'gallon':
        ws[f'E{i}'] = f'=ROUNDUP($B$2*(1+$B$4)*B{i}/16,0)'
    else:
        ws[f'E{i}'] = f'=ROUNDUP($B$2*(1+$B$4)*B{i}/D{i},0)'
last = 7 + len(rows) + 10
for i in range(7, last + 1):
    ws[f'G{i}'] = f'=IF(OR(E{i}="",F{i}=""),"",E{i}*F{i})'; ws[f'H{i}'] = f'=IF(G{i}="","",G{i}/$B$2)'
    for col in 'ABCDEFGH':
        ws[f'{col}{i}'].border = BD
    for col in 'FGH':
        ws[f'{col}{i}'].number_format = '$#,##0.00'
    ws[f'D{i}'].number_format = '0%'
t = last + 2
ws[f'A{t}'] = 'Total food and disposables'; ws[f'G{t}'] = f'=SUM(G7:G{last})'; ws[f'H{t}'] = f'=G{t}/B2'
ws[f'A{t + 1}'] = 'Revenue (guests x price)'; ws[f'G{t + 1}'] = '=B2*B3'
ws[f'A{t + 2}'] = 'Food cost % of price'; ws[f'G{t + 2}'] = f'=G{t}/G{t + 1}'; ws[f'G{t + 2}'].number_format = '0.0%'
ws[f'A{t + 3}'] = 'Left after food'; ws[f'G{t + 3}'] = f'=G{t + 1}-G{t}'
for r in range(t, t + 4):
    ws[f'A{r}'].font = Font(bold=True)
    if r != t + 2:
        ws[f'G{r}'].number_format = '$#,##0.00'
ws[f'H{t}'].number_format = '$#,##0.00'
ws[f'A{t + 5}'] = 'Units: lb rows take portion in oz (cooked) and divide by yield; gallon rows take cups (16 cups = 1 gallon). Prices are fictional examples.'
ws[f'A{t + 5}'].font = Font(italic=True, size=9, color='4C6068')
ws.freeze_panes = 'A7'

op = wb.create_sheet('Monthly operating costs')
op['A1'] = 'Monthly operating costs'; op['A1'].font = Font(bold=True, size=16, color='193D48')
op['A2'] = 'Events this month'; op['B2'] = 6; op['A2'].font = Font(bold=True)
hdr(op, 4, ['Cost', 'Per month ($)', 'Notes'], [36, 16, 60])
costs = [('Commercial or commissary kitchen', 1200, 'Hourly or monthly package'), ('Event staff wages', 3600, '6 events x 4 staff x 6 h x $25'), ('Owner or kitchen manager', 3000, ''),
         ('Insurance', 150, 'General liability, workers comp'), ('Licenses and permits', 40, 'Spread per month'), ('Vehicle and fuel', 450, ''),
         ('Equipment rental and repairs', 300, ''), ('Packaging and cleaning supplies', 250, ''), ('Marketing and software', 200, '')]
for i, (k, v, n) in enumerate(costs, 5):
    op[f'A{i}'] = k; op[f'B{i}'] = v; op[f'C{i}'] = n; op[f'B{i}'].number_format = '$#,##0'
e = 5 + len(costs)
op[f'A{e + 5}'] = 'Total before food'; op[f'B{e + 5}'] = f'=SUM(B5:B{e + 4})'
op[f'A{e + 6}'] = 'Each event must cover'; op[f'B{e + 6}'] = f'=B{e + 5}/B2'
for r in (e + 5, e + 6):
    op[f'A{r}'].font = Font(bold=True); op[f'B{r}'].number_format = '$#,##0'

eq = wb.create_sheet('Equipment checklist')
eq['A1'] = 'Catering equipment checklist'; eq['A1'].font = Font(bold=True, size=16, color='193D48')
hdr(eq, 3, ['Item', 'Category', 'Buy or rent', 'Have (Y/N)', 'Cost ($)'], [34, 22, 14, 12, 12])
items = [('Insulated food carriers', 'Transport', 'Buy'), ('Coolers', 'Transport', 'Buy'), ('Hotel pans and lids', 'Transport', 'Buy'), ('Probe thermometers', 'Safety', 'Buy'),
         ('Chafing dishes', 'Buffet', 'Buy basics'), ('Chafer fuel', 'Buffet', 'Buy'), ('Serving utensils', 'Buffet', 'Buy'), ('Sneeze guards', 'Buffet', 'Rent'),
         ('Cutting boards and knives', 'Prep', 'Buy'), ('Food storage containers', 'Prep', 'Buy'), ('Scale', 'Prep', 'Buy'), ('Tables', 'Front of house', 'Rent'),
         ('Linens', 'Front of house', 'Rent'), ('Drink dispensers', 'Front of house', 'Buy or rent'), ('Hand-wash station', 'Safety', 'Buy'), ('Gloves and sanitizer', 'Safety', 'Buy'),
         ('First-aid kit', 'Safety', 'Buy'), ('Fire extinguisher', 'Safety', 'Buy')]
for i, row in enumerate(items, 4):
    for j, v in enumerate(row, 1):
        eq.cell(row=i, column=j, value=v)
save_calculated(wb, XL / 'catering-menu-costing-sheet.xlsx')
