"""Build the free staffing plan Excel template (matrix + role gap) with the fictional cafe example."""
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
OUT.parent.mkdir(exist_ok=True)
wb.save(OUT); print(OUT)
