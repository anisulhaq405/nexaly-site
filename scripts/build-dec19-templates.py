"""Build the Dec 19 2026 downloadable templates:
- assets/downloads/cash-flow-variance-report-template.xlsx (forecast vs actual by line, cash impact, %, timing/amount cause)
- assets/downloads/saas-business-plan-template.docx (+ .pdf via LibreOffice if available)
- assets/downloads/recruitment-agency-business-plan-template.docx (+ .pdf via LibreOffice if available)
All examples are fictional and match the worked examples on their HTML pages.
"""
import shutil
import subprocess
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from docx import Document
from docx.shared import Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets' / 'downloads'
NAVY = '193D48'
HF = Font(bold=True, color='FFFFFF'); HFILL = PatternFill('solid', fgColor=NAVY)
AMBER = PatternFill('solid', fgColor='FFF4D6'); GRAY = PatternFill('solid', fgColor='EEF2F2')
thin = Side(style='thin', color='C3D4CE'); BOX = Border(top=thin, bottom=thin, left=thin, right=thin)
USD = '"$"#,##0;[Red]-"$"#,##0'
PCT = '0.0%;[Red]-0.0%'


def hdr(ws, row, cols, widths):
    for i, (t, w) in enumerate(zip(cols, widths), 1):
        c = ws.cell(row=row, column=i, value=t); c.font = HF; c.fill = HFILL; c.border = BOX
        c.alignment = Alignment(wrap_text=True, vertical='center'); ws.column_dimensions[L(i)].width = w
    ws.row_dimensions[row].height = 32


def put(ws, r, c, v, fill=None, fmt=None, bold=False):
    cell = ws.cell(row=r, column=c, value=v); cell.border = BOX
    cell.alignment = Alignment(wrap_text=True, vertical='top')
    if fill: cell.fill = fill
    if fmt: cell.number_format = fmt
    if bold: cell.font = Font(bold=True)
    return cell


# ---------------- cash flow variance report ----------------
VAR_COLS = ['Line', 'Type (Receipt / Payment)', 'Forecast', 'Actual', 'Cash impact', 'Variance %',
            'Favourable?', 'Cause (Timing / Amount / Unclassified)', 'Note and next action', 'Owner']
VAR_W = [26, 13, 12, 12, 12, 11, 12, 18, 40, 10]
VAR_EXAMPLE = [
    ('Customer receipts', 'Receipt', 1500, 1200, 'Timing', 'Invoice 1042 ($300) promised for next week; confirm date', 'Owner'),
    ('Supplier payments', 'Payment', 800, 900, 'Amount', 'Supplier invoice $100 above PO; check before next order', 'Owner'),
]


def variance_sheet(ws, name, rows, opening):
    ws.title = name
    ws['A1'] = 'Cash flow variance report: forecast vs actual'; ws['A1'].font = Font(bold=True, size=14, color=NAVY)
    ws['A2'] = ('Cash impact = Actual − Forecast for receipts, Forecast − Actual for payments. '
                'Negative impact lowers closing cash. Yellow cells are inputs.')
    ws['A4'] = 'Period'; ws['B4'] = 'Week ending ...' if not rows else 'Fictional example month'
    ws['A5'] = 'Opening cash (forecast)'; ws['A6'] = 'Opening cash (actual)'
    for r, v in ((5, opening[0]), (6, opening[1])):
        put(ws, r, 3, v, AMBER, USD)
    hdr(ws, 8, VAR_COLS, VAR_W)
    n = 15
    for i in range(n):
        r = 9 + i
        data = rows[i] if i < len(rows) else None
        put(ws, r, 1, data[0] if data else None, AMBER)
        put(ws, r, 2, data[1] if data else None, AMBER)
        put(ws, r, 3, data[2] if data else None, AMBER, USD)
        put(ws, r, 4, data[3] if data else None, AMBER, USD)
        put(ws, r, 5, f'=IF(OR(C{r}="",D{r}=""),"",IF(B{r}="Payment",C{r}-D{r},D{r}-C{r}))', GRAY, USD)
        put(ws, r, 6, f'=IF(OR(C{r}="",C{r}=0,D{r}=""),"",(D{r}-C{r})/C{r})', GRAY, PCT)
        put(ws, r, 7, f'=IF(E{r}="","",IF(E{r}>=0,"Favourable","Unfavourable"))', GRAY)
        put(ws, r, 8, data[4] if data else None, AMBER)
        put(ws, r, 9, data[5] if data else None, AMBER)
        put(ws, r, 10, data[6] if data else None, AMBER)
    last = 9 + n - 1
    s = last + 2
    labels = [
        ('Forecast receipts', f'=SUMIF(B9:B{last},"Receipt",C9:C{last})'),
        ('Forecast payments', f'=SUMIF(B9:B{last},"Payment",C9:C{last})'),
        ('Forecast closing cash', f'=C5+C{s}-C{s+1}'),
        ('Actual receipts', f'=SUMIF(B9:B{last},"Receipt",D9:D{last})'),
        ('Actual payments', f'=SUMIF(B9:B{last},"Payment",D9:D{last})'),
        ('Actual closing cash', f'=C6+C{s+3}-C{s+4}'),
        ('Closing cash difference', f'=C{s+5}-C{s+2}'),
        ('Opening balance difference', '=C6-C5'),
        ('Sum of line impacts', f'=SUM(E9:E{last})'),
        ('Check (should be 0)', f'=C{s+6}-C{s+7}-C{s+8}'),
    ]
    for i, (lab, f) in enumerate(labels):
        put(ws, s + i, 1, lab, bold=True); ws.merge_cells(start_row=s + i, start_column=1, end_row=s + i, end_column=2)
        put(ws, s + i, 3, f, GRAY, USD, bold=lab in ('Closing cash difference', 'Check (should be 0)'))
    ws.freeze_panes = 'A9'


def build_variance():
    wb = Workbook()
    variance_sheet(wb.active, 'Variance report', [], (None, None))
    variance_sheet(wb.create_sheet(), 'Filled example', VAR_EXAMPLE, (1000, 1000))
    ws = wb.create_sheet('How to use')
    tips = [
        'How to use the cash flow variance report',
        '1. Enter the opening cash you forecast and the opening cash the bank actually showed.',
        '2. List each forecast receipt and payment line with its forecast amount. Keep the original forecast unchanged.',
        '3. After the period ends, enter the actual amount from bank records for each line.',
        '4. Cash impact shows how each line changed closing cash. Variance % = (Actual − Forecast) ÷ Forecast.',
        '5. Label each difference: Timing (money moves to another period), Amount (the total changed) or Unclassified (still checking).',
        '6. Split a line into two rows when both timing and amount apply.',
        '7. The check cell should show 0. If not, look for a missing line, an internal transfer or a wrong opening balance.',
        '8. Carry only confirmed timing differences into the next forecast, with an owner and a date.',
        'Example: forecast closing $1,700, actual $1,300. Receipts −$300 (timing) and payments −$100 (amount) explain the −$400.',
        'This worksheet reconciles one period. It is not a statutory statement of cash flows and does not calculate tax.',
        'Source page: https://nexalyplanner.com/journal/cash-flow-report-template-variance/',
    ]
    for i, t in enumerate(tips, 1):
        ws.cell(row=i, column=1, value=t).font = Font(bold=(i == 1), size=13 if i == 1 else 11)
    ws.column_dimensions['A'].width = 120
    wb.save(OUT / 'cash-flow-variance-report-template.xlsx')


# ---------------- Word helpers ----------------
def new_doc(title, intro):
    d = Document()
    st = d.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(10.5)
    h = d.add_heading(title, 0)
    for r in h.runs: r.font.color.rgb = RGBColor(0x19, 0x3D, 0x48)
    d.add_paragraph(intro)
    return d


def table(d, head, rows, widths=None):
    t = d.add_table(rows=1, cols=len(head)); t.style = 'Light Grid Accent 1'
    for i, x in enumerate(head):
        t.rows[0].cells[i].text = x
        for p in t.rows[0].cells[i].paragraphs:
            for r in p.runs: r.font.bold = True
    for row in rows:
        cells = t.add_row().cells
        for i, x in enumerate(row): cells[i].text = x
    d.add_paragraph()
    return t


def to_pdf(docx_path):
    soffice = shutil.which('soffice') or shutil.which('libreoffice')
    if not soffice:
        print('LibreOffice not found; PDF not rebuilt for', docx_path.name)
        return
    subprocess.run([soffice, '--headless', '--convert-to', 'pdf', '--outdir', str(OUT), str(docx_path)],
                   check=True, capture_output=True)


# ---------------- SaaS business plan ----------------
def build_saas():
    d = new_doc('SaaS Business Plan Template',
                'Fill in each section with your own evidence. Grey example text is fictional and only shows the level of '
                'detail. It is not validated demand, a market benchmark or NexalyPlanner product data. '
                'Guide and worked example: https://nexalyplanner.com/journal/saas-business-plan-template-example/')
    sections = [
        ('1. Customer and problem', 'Who has the problem, how often, and what they do today.',
         'Example: independent repair-shop owners need one place to review open jobs. Next test: interview owners and record actual missed handoffs.'),
        ('2. Offer and service boundary', 'What the subscription includes and what it does not.',
         'Example: a monthly job-review workspace; no accounting or payment processing.'),
        ('3. Pricing and plans', 'Price per plan, billing period, discounts and trial rules.',
         'Example: one plan at $25 per month, billed monthly.'),
        ('4. Acquisition channel', 'How prospects become trials and paying accounts. Track each stage separately.',
         'Example: a small direct-outreach pilot. Contacted → qualified trial → paying account.'),
        ('5. Retention and churn', 'Expected cancellations per month and what you will do about them.',
         'Example: 4 of 80 accounts cancel in month one; review why each one left.'),
        ('6. Delivery and operating costs', 'Hosting, support, payment fees, sales time, administration.',
         'Example: list each supplier bill and realistic owner/support hours.'),
        ('7. Cash and runway', 'Unrestricted cash, monthly net burn after receipts, minimum reserve.',
         'Example: $24,000 cash ÷ $3,000 net monthly burn = 8 months static runway. Build monthly rows and a downside case.'),
        ('8. Decision gates', 'The dated decision, the evidence needed and who decides.',
         'Example: continue, change or pause the pilot on a named date based on trial and cash evidence.'),
    ]
    for head, prompt, example in sections:
        d.add_heading(head, 1)
        d.add_paragraph(prompt)
        p = d.add_paragraph(example)
        for r in p.runs: r.font.color.rgb = RGBColor(0x6B, 0x75, 0x78); r.font.italic = True
        d.add_paragraph('Your entry: ' + '_' * 70)
    d.add_heading('MRR bridge (monthly recurring revenue)', 1)
    table(d, ['Metric', 'Calculation', 'Example', 'Yours'], [
        ['Starting MRR', 'Starting subscribers × price', '80 × $25 = $2,000', ''],
        ['New MRR', 'New subscribers × price', '12 × $25 = +$300', ''],
        ['Churned MRR', 'Cancelled subscribers × price', '4 × $25 = −$100', ''],
        ['Ending MRR', 'Starting + new − churned', '$2,200', ''],
    ])
    d.add_heading('Monthly cash plan', 1)
    table(d, ['Month', 'Opening cash', 'Receipts collected', 'Payments', 'Closing cash', 'Note'],
          [['1', '', '', '', '', ''], ['2', '', '', '', '', ''], ['3', '', '', '', '', ''],
           ['4', '', '', '', '', ''], ['5', '', '', '', '', ''], ['6', '', '', '', '', '']])
    d.add_paragraph('MRR is a run rate, not cash collected. Record invoices, failed payments, refunds and bank receipts separately.')
    p = OUT / 'saas-business-plan-template.docx'; d.save(p); to_pdf(p)


# ---------------- Recruitment agency business plan ----------------
def build_recruitment():
    d = new_doc('Recruitment Agency Business Plan Template',
                'For a founder-led permanent-placement agency. Grey example text is fictional; the $3,500 fee and 22-hour '
                'search estimate are illustrations, not market rates. This template does not decide licensing, '
                'employment, privacy or contract obligations. '
                'Guide and worked example: https://nexalyplanner.com/journal/recruitment-company-business-plan/')
    sections = [
        ('1. Executive summary', 'Niche, buyer, service, fee event and the first 6-month goal in five sentences.',
         'Example: a permanent-placement agency filling operations roles for small employers, paid a flat fee when a candidate starts.'),
        ('2. Niche and buyer', 'Roles, industries, locations and who signs the terms.',
         'Example: operations coordinators and supervisors for employers with 10–80 staff.'),
        ('3. Evidence of hiring demand', 'Live requirements, buyer conversations and signed terms you have.',
         'Example: log qualified requirements and signed terms, not raw contact counts.'),
        ('4. Service and boundaries', 'Brief, source, screen, present, coordinate, follow up. What you will not do.',
         'Example: no temporary staffing or contractor payroll in year one.'),
        ('5. Search capacity', 'Working hours, sales/admin hours, hours per search, active-search limit.',
         'Example: 160 h − 40 h sales/admin = 120 h delivery; 22 h per search → 5 active searches.'),
        ('6. Fees and billing event', 'Fee basis, when you invoice, payment terms, refund or replacement terms.',
         'Example: flat $3,500 per placement, invoiced on start date, due in 30 days.'),
        ('7. Costs and owner draw', 'Software, sourcing, contractors, admin and owner withdrawals.',
         'Example: software $300 + sourcing $500 + research contractor $1,500 + admin $200 = $2,500 per month; owner draw $2,000.'),
        ('8. Cash scenarios', 'Closing cash if collections are late or a refund is triggered.',
         'Example: no new placements and no collections: $5,000 − $4,500 = $500.'),
        ('9. Candidate data and permissions', 'Where candidate data is kept, who can see it, consent records.',
         'Example: share only agreed information; controlled access, not a public dashboard.'),
        ('10. Review dates and owner', 'Monthly review date and the decisions it can trigger.',
         'Example: if a search takes more than 22 h, lower the active limit before accepting new work.'),
    ]
    for head, prompt, example in sections:
        d.add_heading(head, 1)
        d.add_paragraph(prompt)
        p = d.add_paragraph(example)
        for r in p.runs: r.font.color.rgb = RGBColor(0x6B, 0x75, 0x78); r.font.italic = True
        d.add_paragraph('Your entry: ' + '_' * 70)
    d.add_heading('First-month cash model (example)', 1)
    table(d, ['Line', 'Calculation', 'Example', 'Yours'], [
        ['Billings', '2 placements × $3,500', '$7,000', ''],
        ['Customer receipts', '1 invoice collected', '$3,500', ''],
        ['Operating payments', '300 + 500 + 1,500 + 200', '$2,500', ''],
        ['Owner withdrawal', 'Separate cash draw', '$2,000', ''],
        ['Opening cash', 'Starting balance', '$6,000', ''],
        ['Closing cash', '6,000 + 3,500 − 2,500 − 2,000', '$5,000', ''],
    ])
    d.add_heading('Placements needed to cover monthly costs', 1)
    table(d, ['Item', 'Calculation', 'Example', 'Yours'], [
        ['Monthly cash needs', 'Operating payments + owner draw', '$4,500', ''],
        ['Fee per placement', 'Flat fee or % of salary', '$3,500', ''],
        ['Placements collected per month', 'Cash needs ÷ fee, rounded up', '2', ''],
    ])
    p = OUT / 'recruitment-agency-business-plan-template.docx'; d.save(p); to_pdf(p)


if __name__ == '__main__':
    build_variance()
    build_saas()
    build_recruitment()
    print('built')
