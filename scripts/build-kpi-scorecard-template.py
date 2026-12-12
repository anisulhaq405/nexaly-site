"""Build the free KPI scorecard template (xlsx) linked from /journal/kpi-dashboard-guide/.

Sheets: How to use, Scorecard (12 months, live status formulas, fictional online-shop example for Jan-Mar),
KPI formulas (library with formula and worked calculation), Employee KPIs.
"""
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import FormulaRule
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter as L

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'downloads/kpi-scorecard-template.xlsx'
NAVY, TEAL, SOFT = '193D48', '176D66', 'EEF4F2'
H = Font(bold=True, color='FFFFFF'); B = Font(bold=True)
FILL = PatternFill('solid', fgColor=NAVY); SOFTF = PatternFill('solid', fgColor=SOFT)
thin = Side(style='thin', color='C3D4CE'); BOX = Border(top=thin, bottom=thin, left=thin, right=thin)
MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

# name, perspective, formula, owner, frequency, unit, better, target, jan, feb, mar
KPIS = [
    ('Revenue', 'Financial', 'Sum of net sales in the month', 'Owner', 'Monthly', '$', 'Higher', 40000, 36200, 38900, 41750),
    ('Gross margin %', 'Financial', '(Revenue − cost of goods sold) ÷ revenue', 'Owner', 'Monthly', '%', 'Higher', 0.55, 0.52, 0.54, 0.56),
    ('Net profit margin %', 'Financial', 'Net profit ÷ revenue', 'Owner', 'Monthly', '%', 'Higher', 0.12, 0.08, 0.10, 0.13),
    ('Cash runway (months)', 'Financial', 'Cash balance ÷ average monthly net cash burn', 'Owner', 'Monthly', 'months', 'Higher', 6, 4.8, 5.1, 5.6),
    ('Conversion rate %', 'Customer', 'Orders ÷ website sessions', 'Marketing', 'Monthly', '%', 'Higher', 0.025, 0.021, 0.023, 0.026),
    ('Average order value', 'Customer', 'Revenue ÷ number of orders', 'Marketing', 'Monthly', '$', 'Higher', 62, 58.4, 60.1, 63.2),
    ('Repeat customer rate %', 'Customer', 'Customers with 2+ orders ÷ all customers who ordered', 'Marketing', 'Monthly', '%', 'Higher', 0.30, 0.24, 0.26, 0.27),
    ('Net Promoter Score', 'Customer', '% promoters (9–10) − % detractors (0–6)', 'Support', 'Quarterly', 'score', 'Higher', 50, 41, 46, 52),
    ('On-time dispatch %', 'Process', 'Orders shipped by promised date ÷ orders shipped', 'Operations', 'Monthly', '%', 'Higher', 0.97, 0.93, 0.96, 0.98),
    ('Return rate %', 'Process', 'Units returned ÷ units sold', 'Operations', 'Monthly', '%', 'Lower', 0.05, 0.068, 0.061, 0.049),
    ('Inventory turnover (annualized)', 'Process', 'COGS for the period × (12 ÷ months) ÷ average inventory at cost', 'Operations', 'Monthly', 'times', 'Higher', 6, 4.9, 5.2, 5.4),
    ('Employee turnover % (monthly)', 'People', 'Separations ÷ average headcount', 'Owner', 'Monthly', '%', 'Lower', 0.02, 0, 0.083, 0),
    ('Absenteeism rate %', 'People', 'Unplanned absence hours ÷ scheduled hours', 'Owner', 'Monthly', '%', 'Lower', 0.03, 0.035, 0.028, 0.022),
    ('Training hours per employee', 'People', 'Total training hours ÷ headcount', 'Owner', 'Monthly', 'hours', 'Higher', 2, 1.5, 2, 2.5),
]


def header(ws, row, cols, widths=None):
    for i, t in enumerate(cols, 1):
        c = ws.cell(row=row, column=i, value=t); c.font = H; c.fill = FILL
        c.alignment = Alignment(wrap_text=True, vertical='center'); c.border = BOX
    if widths:
        for i, wd in enumerate(widths, 1): ws.column_dimensions[L(i)].width = wd


def build():
    wb = Workbook()
    ws = wb.active; ws.title = 'How to use'
    ws.column_dimensions['A'].width = 110
    lines = [
        ('KPI scorecard template · free from nexalyplanner.com', Font(bold=True, size=14, color=NAVY)),
        ('The Scorecard sheet holds a fictional online-shop example for January–March. Replace it with your own KPIs.', None),
        ('', None),
        ('1. One row per KPI. Write the formula in words, one owner and how often it is reviewed.', None),
        ('2. Set "Better when" to Higher or Lower and enter the target in the same unit as the monthly results.', None),
        ('3. Enter percentages as decimals or with % (0.55 or 55%). Leave future months blank.', None),
        ('4. "Latest" shows the most recent month with a value. "Status" compares Latest with Target:', None),
        ('     On track = target met; Watch = within 10% of target; Off track = more than 10% away.', None),
        ('5. Review the scorecard at the same meeting each month. For every Off track row, write one action and a date in Notes.', None),
        ('6. Keep 5–15 KPIs. If nobody would act when a number changes, move it off the scorecard.', None),
        ('', None),
        ('The KPI formulas sheet lists 24 common KPIs with formulas and a worked calculation. Employee KPIs covers individual and team measures.', None),
        ('Example data is fictional. Formulas: NPS per Bain & Company; turnover rate per BLS JOLTS method (separations ÷ employment).', None),
    ]
    for i, (t, f) in enumerate(lines, 1):
        c = ws.cell(row=i, column=1, value=t)
        if f: c.font = f

    sc = wb.create_sheet('Scorecard')
    sc['A1'] = 'KPI scorecard 2027'; sc['A1'].font = Font(bold=True, size=14, color=NAVY)
    sc['A2'] = 'Business: ____________   Reviewed on: ____________   (fictional example rows: replace with your own)'
    cols = ['KPI', 'Perspective', 'Formula (in words)', 'Owner', 'Review', 'Unit', 'Better when', 'Target'] + MONTHS + ['Latest', 'Status', 'Notes / action']
    header(sc, 4, cols, [30, 12, 44, 12, 10, 8, 10, 10] + [9] * 12 + [10, 11, 34])
    sc.row_dimensions[4].height = 30
    dv = DataValidation(type='list', formula1='"Higher,Lower"', allow_blank=True); sc.add_data_validation(dv)
    r0 = 5
    nrows = len(KPIS) + 6
    for k in range(nrows):
        r = r0 + k
        row = KPIS[k] if k < len(KPIS) else None
        if row:
            name, persp, formula, owner, freq, unit, better, target, *vals = row
            for ci, v in enumerate([name, persp, formula, owner, freq, unit, better, target], 1): sc.cell(row=r, column=ci, value=v)
            for mi, v in enumerate(vals): sc.cell(row=r, column=9 + mi, value=v)
            fmt = '0.0%' if unit == '%' else ('$#,##0.00' if unit == '$' and target < 1000 else ('$#,##0' if unit == '$' else '0.0'))
            for ci in [8] + list(range(9, 22)): sc.cell(row=r, column=ci).number_format = fmt
        dv.add(f'G{r}')
        rng = f'I{r}:T{r}'
        sc.cell(row=r, column=21, value=f'=IF(COUNT({rng})=0,"",LOOKUP(2,1/({rng}<>""),{rng}))')
        sc.cell(row=r, column=22, value=(f'=IF(OR(U{r}="",H{r}=""),"",IF(G{r}="Lower",'
                                         f'IF(U{r}<=H{r},"On track",IF(U{r}<=H{r}*1.1,"Watch","Off track")),'
                                         f'IF(U{r}>=H{r},"On track",IF(U{r}>=H{r}*0.9,"Watch","Off track"))))'))
        for ci in range(1, 24):
            c = sc.cell(row=r, column=ci); c.border = BOX
            c.alignment = Alignment(wrap_text=ci in (1, 3, 23), vertical='top')
    last = r0 + nrows - 1
    for txt, color in [('On track', 'D6EBE5'), ('Watch', 'FCEFC7'), ('Off track', 'F6D5CF')]:
        sc.conditional_formatting.add(f'V{r0}:V{last}', FormulaRule(formula=[f'$V{r0}="{txt}"'], fill=PatternFill('solid', fgColor=color)))
    sc.freeze_panes = 'B5'
    sc.cell(row=last + 2, column=1, value='Status counts').font = B
    for i, t in enumerate(['On track', 'Watch', 'Off track']):
        sc.cell(row=last + 3 + i, column=1, value=t)
        sc.cell(row=last + 3 + i, column=2, value=f'=COUNTIF(V{r0}:V{last},"{t}")')

    lib = wb.create_sheet('KPI formulas')
    header(lib, 1, ['KPI', 'Area', 'Formula', 'Worked example (fictional)', 'Result', 'Watch out for'], [30, 12, 48, 46, 12, 46])
    LIB = [
        ('Gross margin %', 'Finance', '(Revenue − COGS) ÷ Revenue', 'Revenue $41,750, COGS $18,370', '=(41750-18370)/41750', 'Use the same period for both numbers; exclude shipping income if COGS excludes shipping cost'),
        ('Net profit margin %', 'Finance', 'Net profit ÷ Revenue', 'Net profit $5,430 on $41,750', '=5430/41750', 'Owner pay in or out of net profit changes the result; be consistent'),
        ('Operating cash flow', 'Finance', 'Cash in from operations − cash out for operations', '$44,100 in − $39,800 out', '=44100-39800', 'Not the same as profit: timing of invoices and stock purchases'),
        ('Current ratio', 'Finance', 'Current assets ÷ current liabilities', '$62,000 ÷ $31,000', '=62000/31000', 'High stock can inflate it without improving cash'),
        ('Days sales outstanding (DSO)', 'Finance', 'Accounts receivable ÷ credit sales × days in period', '$18,000 ÷ $54,000 × 30', '=18000/54000*30', 'Use credit sales only, not cash sales'),
        ('Cash runway (months)', 'Finance', 'Cash balance ÷ average monthly net burn', '$28,000 ÷ $5,000', '=28000/5000', 'Use a 3-month average burn, not one month'),
        ('Revenue growth %', 'Finance', '(This period − same period last year) ÷ same period last year', '($41,750 − $35,900) ÷ $35,900', '=(41750-35900)/35900', 'Compare with the same month last year to remove seasonality'),
        ('Conversion rate %', 'Sales', 'Orders ÷ sessions (or customers won ÷ qualified leads)', '660 orders ÷ 25,400 sessions', '=660/25400', 'Define whether you count sessions or unique visitors'),
        ('Average order value', 'Sales', 'Revenue ÷ number of orders', '$41,750 ÷ 660', '=41750/660', 'Decide if discounts and shipping are in revenue'),
        ('Customer acquisition cost (CAC)', 'Sales', 'Sales and marketing spend ÷ new customers acquired', '$6,300 ÷ 210', '=6300/210', 'Include ad spend, tools and the share of wages spent on marketing'),
        ('Customer lifetime value (simple)', 'Sales', 'AOV × orders per customer per year × years retained × gross margin %', '$63.26 × 2.4 × 3 × 56%', '=63.26*2.4*3*0.56', 'An estimate; recheck the assumptions every quarter'),
        ('LTV : CAC ratio', 'Sales', 'Customer lifetime value ÷ CAC', '$255.07 ÷ $30', '=255.07/30', 'A ratio above 1 only means the customer earns back acquisition cost over its lifetime'),
        ('Customer churn rate %', 'Customer', 'Customers lost in period ÷ customers at start of period', '18 ÷ 400', '=18/400', 'For subscriptions, do not count new customers in the denominator'),
        ('Repeat customer rate %', 'Customer', 'Customers with 2+ orders ÷ all customers who ordered', '172 ÷ 640', '=172/640', 'Choose a fixed look-back window, e.g. 12 months'),
        ('Net Promoter Score (NPS)', 'Customer', '% promoters (9–10) − % detractors (0–6)', '120 replies: 70 promoters, 32 passives, 18 detractors', '=(70/120-18/120)*100', 'Ranges from −100 to +100; report the number of replies with it'),
        ('First contact resolution %', 'Customer', 'Tickets solved in first reply ÷ all tickets solved', '312 ÷ 410', '=312/410', 'Exclude spam and duplicates'),
        ('On-time delivery %', 'Operations', 'Orders delivered by promised date ÷ orders delivered', '628 ÷ 641', '=628/641', 'Promised date, not the date you hoped for'),
        ('Inventory turnover', 'Operations', 'COGS ÷ average inventory at cost', 'Annual COGS $214,000 ÷ $39,600', '=214000/39600', 'Monthly COGS must be annualized before comparing with annual targets'),
        ('Return rate %', 'Operations', 'Units returned ÷ units sold', '41 ÷ 836', '=41/836', 'Track by reason code to find the fix'),
        ('Utilization rate %', 'Operations', 'Billable hours ÷ available hours', '118 ÷ 152', '=118/152', 'Available hours exclude leave and holidays'),
        ('Employee turnover rate %', 'People', 'Separations ÷ average headcount (average of start and end)', '1 leaver; 11 at start, 13 at end', '=1/((11+13)/2)', 'Annual rate = sum of monthly separations ÷ average headcount for the year'),
        ('Absenteeism rate %', 'People', 'Unplanned absence hours ÷ scheduled hours', '38 ÷ 1,720', '=38/1720', 'Do not count approved vacation as absence'),
        ('Revenue per employee', 'People', 'Revenue ÷ average full-time-equivalent employees', '$501,000 ÷ 12 FTE', '=501000/12', 'Use FTE so part-timers are not counted as whole people'),
        ('Overtime % of hours', 'People', 'Overtime hours ÷ total hours worked', '64 ÷ 1,780', '=64/1780', 'Rising overtime is an early sign of understaffing'),
    ]
    for i, row in enumerate(LIB, 2):
        for ci, v in enumerate(row, 1):
            c = lib.cell(row=i, column=ci, value=v); c.border = BOX; c.alignment = Alignment(wrap_text=True, vertical='top')
        unit_pct = '%' in row[0] and 'NPS' not in row[0]
        lib.cell(row=i, column=5).number_format = '0.0%' if unit_pct else '#,##0.00'
    lib.freeze_panes = 'A2'

    em = wb.create_sheet('Employee KPIs')
    em['A1'] = 'Employee and team KPIs: pick 3–5 per role'; em['A1'].font = Font(bold=True, size=13, color=NAVY)
    header(em, 3, ['Role', 'KPI', 'Formula', 'Target (example)', 'Actual', 'Status', 'Evidence / comment'], [18, 30, 46, 14, 12, 12, 40])
    EMP = [
        ('Sales', 'Revenue vs quota %', 'Closed revenue ÷ quota', 1.0, 0.94),
        ('Sales', 'Win rate %', 'Deals won ÷ deals closed (won + lost)', 0.25, 0.28),
        ('Customer support', 'First contact resolution %', 'Solved in first reply ÷ all solved', 0.75, 0.76),
        ('Customer support', 'Customer satisfaction (CSAT) %', 'Satisfied responses (4–5 of 5) ÷ all responses', 0.90, 0.87),
        ('Warehouse', 'Order picking accuracy %', 'Orders picked without error ÷ orders picked', 0.995, 0.997),
        ('Warehouse', 'Orders packed per hour', 'Orders packed ÷ hours on packing', 18, 16.5),
        ('Marketing', 'Cost per lead', 'Campaign spend ÷ leads generated', 12, 10.8),
        ('Bookkeeper', 'Month-end close (business days)', 'Working days from month end to closed books', 5, 6),
        ('Any role', 'Training hours completed', 'Hours of agreed training completed this quarter', 6, 6),
    ]
    for i, (role, k, f, t, a) in enumerate(EMP, 4):
        lower = k.startswith('Cost') or k.startswith('Month-end')
        for ci, v in enumerate([role, k, f, t, a], 1):
            c = em.cell(row=i, column=ci, value=v); c.border = BOX; c.alignment = Alignment(wrap_text=True, vertical='top')
        if '%' in k:
            em.cell(row=i, column=4).number_format = em.cell(row=i, column=5).number_format = '0.0%'
        em.cell(row=i, column=6, value=(f'=IF(E{i}="","",IF(E{i}<=D{i},"On track",IF(E{i}<=D{i}*1.1,"Watch","Off track")))' if lower else
                                        f'=IF(E{i}="","",IF(E{i}>=D{i},"On track",IF(E{i}>=D{i}*0.9,"Watch","Off track")))')).border = BOX
        em.cell(row=i, column=7).border = BOX
    em.cell(row=15, column=1, value='Measure the work a person controls, agree targets in advance, and review with the evidence, not the number alone. Example targets are fictional.')
    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUT)


if __name__ == '__main__':
    build(); print('saved', OUT)
