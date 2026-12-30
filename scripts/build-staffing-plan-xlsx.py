"""Build the free staffing plan Excel template (matrix + role gap + annual headcount plan) with the fictional cafe example."""
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'downloads/staffing-plan-template.xlsx'
HEAD = PatternFill('solid', fgColor='E6F0ED'); INPUT = PatternFill('solid', fgColor='FFF7E6')
BOLD = Font(bold=True, color='193D48'); THIN = Side(style='thin', color='C3D4CE'); BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

wb = Workbook()
m = wb.active; m.title = 'Staffing matrix'
m['A1'] = 'Staffing matrix: people needed per shift (fictional cafe example; replace with your own)'; m['A1'].font = Font(bold=True, size=13, color='193D48')
m['A2'] = 'Hours per shift'; m['B2'] = 5; m['A3'] = 'Days in period'; m['B3'] = 7
for c in ('B2', 'B3'): m[c].fill = INPUT
heads = ['Role', 'Morning', 'Afternoon', 'Evening', 'People-shifts per day', 'Required hours in period']
for i, h in enumerate(heads, 1):
    cell = m.cell(row=5, column=i, value=h); cell.font = BOLD; cell.fill = HEAD; cell.border = BOX; cell.alignment = Alignment(wrap_text=True)
rows = [('Barista', 2, 2, 1), ('Kitchen', 1, 1, 1), ('Cashier', 1, 1, 0)] + [('', None, None, None)] * 7
for r, (role, a, b, c) in enumerate(rows, 6):
    for col, v in enumerate((role, a, b, c), 1):
        cell = m.cell(row=r, column=col, value=v); cell.fill = INPUT; cell.border = BOX
    m.cell(row=r, column=5, value=f'=IF(A{r}="","",SUM(B{r}:D{r}))').border = BOX
    m.cell(row=r, column=6, value=f'=IF(A{r}="","",E{r}*$B$2*$B$3)').border = BOX
m['A16'] = 'Total'; m['A16'].font = BOLD; m['F16'] = '=SUM(F6:F15)'; m['F16'].font = BOLD
for col, w in zip('ABCDEF', (18, 11, 11, 11, 16, 20)): m.column_dimensions[col].width = w

g = wb.create_sheet('Staffing plan gap')
g['A1'] = 'Required vs scheduled hours by role. Negative gap = short; positive = over.'; g['A1'].font = Font(bold=True, size=13, color='193D48')
for i, h in enumerate(['Role', 'Required hours', 'Scheduled hours', 'Gap', 'Status'], 1):
    cell = g.cell(row=3, column=i, value=h); cell.font = BOLD; cell.fill = HEAD; cell.border = BOX
sched = [160, 105, 75] + [None] * 7
for r in range(4, 14):
    src = r + 2
    g.cell(row=r, column=1, value=f"='Staffing matrix'!A{src}&\"\"").border = BOX
    g.cell(row=r, column=2, value=f"='Staffing matrix'!F{src}").border = BOX
    c = g.cell(row=r, column=3, value=sched[r - 4]); c.fill = INPUT; c.border = BOX
    g.cell(row=r, column=4, value=f'=IF(OR(A{r}="",C{r}=""),"",C{r}-B{r})').border = BOX
    g.cell(row=r, column=5, value=f'=IF(D{r}="","",IF(D{r}<0,"Short",IF(D{r}>0,"Over","Covered")))').border = BOX
g['A14'] = 'Total'; g['A14'].font = BOLD
g['B14'] = '=SUM(B4:B13)'; g['C14'] = '=SUM(C4:C13)'; g['D14'] = '=C14-B14'
g['A16'] = 'Read the gap by role first: a surplus in one role does not always cover a shortage in another.'
for col, w in zip('ABCDE', (18, 16, 16, 10, 12)): g.column_dimensions[col].width = w
a = wb.create_sheet('Annual headcount plan')
a['A1'] = 'Annual staffing plan: headcount needed by the end of each quarter (fictional cafe example)'; a['A1'].font = Font(bold=True, size=13, color='193D48')
a['A2'] = 'New hires = end-of-year need minus current headcount. Cost = full-year pay for each new role (a hire later in the year costs less in year one).'
heads = ['Department', 'Role', 'Current headcount', 'Q1', 'Q2', 'Q3', 'Q4', 'New hires needed', 'Hire by', 'Yearly pay per hire', 'Full-year cost of new roles']
for i, h in enumerate(heads, 1):
    cell = a.cell(row=4, column=i, value=h); cell.font = BOLD; cell.fill = HEAD; cell.border = BOX; cell.alignment = Alignment(wrap_text=True)
plan = [('Front of house', 'Barista', 4, 4, 5, 5, 6, 'Apr 1 and Oct 1', 32000), ('Kitchen', 'Cook', 3, 3, 3, 4, 4, 'Jul 1', 36000),
        ('Management', 'Shift lead', 0, 1, 1, 1, 1, 'Jan 15', 42000)] + [('', '', None, None, None, None, None, '', None)] * 7
for r, row in enumerate(plan, 5):
    for col, v in enumerate(row[:8], 1):
        cell = a.cell(row=r, column=col, value=v); cell.fill = INPUT; cell.border = BOX
    c = a.cell(row=r, column=8, value=f'=IF(C{r}="","",MAX(G{r}-C{r},0))'); c.border = BOX; c.fill = PatternFill(fill_type=None)
    c = a.cell(row=r, column=9, value=row[7]); c.fill = INPUT; c.border = BOX
    c = a.cell(row=r, column=10, value=row[8]); c.fill = INPUT; c.border = BOX; c.number_format = '"$"#,##0'
    c = a.cell(row=r, column=11, value=f'=IF(OR(H{r}="",J{r}=""),"",H{r}*J{r})'); c.border = BOX; c.number_format = '"$"#,##0'
a['A15'] = 'Total'; a['A15'].font = BOLD
a['C15'] = '=SUM(C5:C14)'; a['G15'] = '=SUM(G5:G14)'; a['H15'] = '=SUM(H5:H14)'; a['K15'] = '=SUM(K5:K14)'; a['K15'].number_format = '"$"#,##0'
for c in ('C15', 'G15', 'H15', 'K15'): a[c].font = BOLD
for col, w in zip('ABCDEFGHIJK', (16, 14, 11, 7, 7, 7, 7, 11, 16, 13, 16)): a.column_dimensions[col].width = w
OUT.parent.mkdir(exist_ok=True)
wb.save(OUT); print(OUT)
