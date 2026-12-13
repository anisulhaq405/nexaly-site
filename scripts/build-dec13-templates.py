"""Build the Dec 13 2026 business templates:
- downloads/strategic-plan-template.docx and .xlsx (one-page plan, goals/KPIs, action plan, SWOT, review log)
- assets/downloads/purchase-order-template.docx (Word PO: blank + the same $78 fictional example as the Excel file)
- downloads/quotation-comparison-template.xlsx (normalizes monthly/annual/one-time quotes to a 12-month landed cost)
- assets/downloads/content-publishing-checklist.pdf (2-page printable pre-publish checklist)
All examples are fictional.
"""
from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import FormulaRule
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter as L
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(__file__).resolve().parents[1]
NAVY = '193D48'; TEAL = '176D66'
HF = Font(bold=True, color='FFFFFF'); HFILL = PatternFill('solid', fgColor=NAVY)
AMBER = PatternFill('solid', fgColor='FFF4D6'); GRAY = PatternFill('solid', fgColor='EEF2F2')
thin = Side(style='thin', color='C3D4CE'); BOX = Border(top=thin, bottom=thin, left=thin, right=thin)


def hdr(ws, row, cols, widths):
    for i, (t, w) in enumerate(zip(cols, widths), 1):
        c = ws.cell(row=row, column=i, value=t); c.font = HF; c.fill = HFILL; c.border = BOX
        c.alignment = Alignment(wrap_text=True, vertical='center'); ws.column_dimensions[L(i)].width = w
    ws.row_dimensions[row].height = 32


def put(ws, r, c, v, fill=None, fmt=None, wrap=True):
    cell = ws.cell(row=r, column=c, value=v); cell.border = BOX
    cell.alignment = Alignment(wrap_text=wrap, vertical='top')
    if fill: cell.fill = fill
    if fmt: cell.number_format = fmt
    return cell


# ---------------- strategic plan ----------------
GOALS = [
    ('G1', 'Grow repeat revenue', 'Repeat-customer revenue per month', 'Shopify sales report, customers with 2+ orders', 6200, 9000, 7100, 'Owner', '2027-12-31'),
    ('G2', 'Protect margin', 'Gross margin %', 'Monthly P&L: (revenue − COGS) ÷ revenue', 0.48, 0.53, 0.50, 'Owner', '2027-12-31'),
    ('G3', 'Ship faster', 'Orders shipped within 2 business days %', 'Order export: ship date − order date', 0.82, 0.95, 0.88, 'Operations lead', '2027-06-30'),
]
ACTIONS = [
    ('G1', 'Launch a second-order email flow (day 21 after first order)', 'Marketing', '2027-02-15', 400, 'Done'),
    ('G1', 'Add a 6-item "complete the outfit" bundle', 'Owner', '2027-04-01', 1200, 'In progress'),
    ('G1', 'Start a points-based loyalty program', 'Marketing', '2027-07-01', 900, 'Not started'),
    ('G2', 'Renegotiate two top suppliers (target −4% unit cost)', 'Owner', '2027-03-31', 0, 'In progress'),
    ('G2', 'Drop 15 lowest-margin SKUs', 'Owner', '2027-02-28', 0, 'Done'),
    ('G3', 'Batch picking at 11:00 and 15:00 daily', 'Operations lead', '2027-01-31', 0, 'Done'),
    ('G3', 'Pre-pack the top 10 SKUs', 'Operations lead', '2027-03-15', 350, 'Not started'),
]


def strategic_xlsx(path):
    wb = Workbook(); ws = wb.active; ws.title = 'One-page plan'
    ws.column_dimensions['A'].width = 26; ws.column_dimensions['B'].width = 90
    ws['A1'] = 'Strategic plan 2027 (one page)'; ws['A1'].font = Font(bold=True, size=14, color=NAVY)
    ws['A2'] = 'Fictional example for a small online clothing shop. Replace the amber cells with your own plan.'
    rows = [('Organization', 'Example Outfitters (fictional), online clothing shop, 3 people'),
            ('Plan period', 'January 1 – December 31, 2027 (reviewed quarterly)'),
            ('Mission (why we exist)', 'Make it easy for busy people to buy a complete, well-fitting outfit online.'),
            ('Vision (where we will be)', 'The first shop our customers reopen when they need an outfit, with half of revenue from repeat buyers.'),
            ('Values', 'Honest sizing · fast replies · fair prices'),
            ('Where we are now (summary of SWOT)', 'Strong product photos and reviews; margin squeezed by two suppliers; slow shipping on busy days; repeat buyers are 24% of revenue.'),
            ('Strategic priorities (3 max)', 'G1 Grow repeat revenue · G2 Protect margin · G3 Ship faster'),
            ('How we will measure it', 'See the "Goals & KPIs" sheet: baseline, target, current and progress for each goal.'),
            ('Budget for the plan', '=TEXT(SUM(\'Action plan\'!F5:F40),"$#,##0")&" across "&COUNTA(\'Action plan\'!B5:B40)&" actions"'),
            ('Review rhythm', 'Monthly 30-minute KPI check; quarterly plan review; annual reset in December.')]
    for i, (a, b) in enumerate(rows, 4):
        put(ws, i, 1, a).font = Font(bold=True); put(ws, i, 2, b, AMBER if not str(b).startswith('=') else GRAY)
        ws.row_dimensions[i].height = 34

    g = wb.create_sheet('Goals & KPIs')
    hdr(g, 4, ['ID', 'Goal', 'KPI', 'Definition and data source', 'Baseline', 'Target', 'Current', 'Progress %', 'Owner', 'Deadline', 'Status'],
        [6, 24, 26, 38, 11, 11, 11, 11, 15, 12, 14])
    g['A1'] = 'Goals and KPIs'; g['A1'].font = Font(bold=True, size=13, color=NAVY)
    g['A2'] = 'Progress % = (current − baseline) ÷ (target − baseline). It works for goals that go down too. Below 0% means worse than baseline.'
    for k in range(10):
        r = 5 + k
        vals = GOALS[k] if k < len(GOALS) else (None,) * 9
        for ci, v in zip([1, 2, 3, 4, 5, 6, 7, 9, 10], vals):
            fmt = None
            if ci in (5, 6, 7) and isinstance(vals[4], float) and vals[4] < 1: fmt = '0.0%'
            elif ci in (5, 6, 7) and vals[4]: fmt = '#,##0'
            put(g, r, ci, v, AMBER, fmt)
        put(g, r, 8, f'=IF(OR(E{r}="",F{r}="",G{r}="",F{r}=E{r}),"",(G{r}-E{r})/(F{r}-E{r}))', GRAY, '0%')
        put(g, r, 11, f'=IF(H{r}="","",IF(H{r}>=1,"Achieved",IF(H{r}>=0,"In progress","Worse than baseline")))', GRAY)
    g.freeze_panes = 'C5'

    a = wb.create_sheet('Action plan')
    a['A1'] = 'Action plan'; a['A1'].font = Font(bold=True, size=13, color=NAVY)
    a['A2'] = 'One row per action. Link each action to a goal ID. Budget is the planned spend in USD.'
    hdr(a, 4, ['Goal ID', 'Action', 'Owner', 'Due', 'Days left', 'Budget $', 'Status', 'Notes'], [9, 52, 16, 12, 10, 11, 14, 34])
    dv = DataValidation(type='list', formula1='"Not started,In progress,Done,Dropped"', allow_blank=True); a.add_data_validation(dv)
    for k in range(36):
        r = 5 + k
        vals = ACTIONS[k] if k < len(ACTIONS) else (None,) * 6
        gid, act, own, due, bud, st = vals
        for ci, v in [(1, gid), (2, act), (3, own), (4, due), (6, bud), (7, st)]:
            put(a, r, ci, v, AMBER, '$#,##0' if ci == 6 else None)
        put(a, r, 5, f'=IF(OR(D{r}="",G{r}="Done",G{r}="Dropped"),"",DATEVALUE(D{r})-TODAY())', GRAY, '0')
        put(a, r, 8, None, AMBER); dv.add(f'G{r}')
    a.conditional_formatting.add('E5:E40', FormulaRule(formula=['AND(ISNUMBER(E5),E5<0)'], fill=PatternFill('solid', fgColor='F6D5CF')))
    a['B42'] = 'Total budget'; a['B42'].font = Font(bold=True); a['F42'] = '=SUM(F5:F40)'; a['F42'].number_format = '$#,##0'
    a['B43'] = 'Actions done'; a['F43'] = '=COUNTIF(G5:G40,"Done")&" of "&COUNTA(B5:B40)'
    a.freeze_panes = 'C5'

    s = wb.create_sheet('SWOT')
    s['A1'] = 'SWOT analysis'; s['A1'].font = Font(bold=True, size=13, color=NAVY)
    s.column_dimensions['A'].width = 55; s.column_dimensions['B'].width = 55
    quads = [('Strengths (internal)', 'Product photos and 4.8★ average review score\nOwner answers messages within 2 hours'),
             ('Weaknesses (internal)', 'Two suppliers raised prices 6% in 2026\nShipping slips to 3–4 days on peak days'),
             ('Opportunities (external)', 'Customers ask for complete outfits\nEmail list of 4,200 with 41% open rate'),
             ('Threats (external)', 'Larger rivals offer free returns\nAd costs rising in Q4')]
    for i, (t, body) in enumerate(quads):
        r, col = 3 + (i // 2) * 2, 1 + i % 2
        c = s.cell(row=r, column=col, value=t); c.font = HF; c.fill = HFILL
        c2 = s.cell(row=r + 1, column=col, value=body); c2.fill = AMBER; c2.alignment = Alignment(wrap_text=True, vertical='top'); c2.border = BOX
        s.row_dimensions[r + 1].height = 120

    rv = wb.create_sheet('Review log')
    rv['A1'] = 'Quarterly review log'; rv['A1'].font = Font(bold=True, size=13, color=NAVY)
    hdr(rv, 3, ['Review date', 'Goal ID', 'Progress since last review', 'What worked / what did not', 'Decision (keep, change, stop)', 'Next action and owner'], [13, 9, 26, 40, 24, 34])
    put(rv, 4, 1, '2027-04-05', AMBER); put(rv, 4, 2, 'G1', AMBER); put(rv, 4, 3, '6,200 → 7,100 / month (32% of the way)', AMBER)
    put(rv, 4, 4, 'Second-order email converts 6% of first-time buyers; bundle page delayed by photos', AMBER)
    put(rv, 4, 5, 'Keep; move bundle launch to Apr 20', AMBER); put(rv, 4, 6, 'Owner: book photo shoot by Apr 9', AMBER)
    for r in range(5, 20):
        for ci in range(1, 7): put(rv, r, ci, None, AMBER)
    wb.save(path)


def strategic_docx(path):
    d = Document()
    st = d.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(10.5)
    def h(t, lvl=1): d.add_heading(t, level=lvl)
    def p(t, italic=False):
        para = d.add_paragraph(t); para.runs[0].italic = italic; return para
    d.add_heading('Strategic Plan Template', 0)
    p('Organization: ______________________   Plan period: ____________ to ____________   Prepared by: ____________   Date: ________')
    p('How to use: replace the grey guidance under each heading. Keep the whole plan to 2–4 pages; put detail in the Excel action plan. A filled fictional example follows the blank template.', italic=True)
    sections = [
        ('1. Mission', 'Why the organization exists, in one or two sentences. Who you serve and what you do for them.'),
        ('2. Vision', 'What success looks like at the end of the plan period (3–5 years for the organization, 1 year for an annual plan). Make it specific enough to check.'),
        ('3. Values', '3–5 values that guide decisions, each with one example of the behaviour it requires.'),
        ('4. Where we are now (situation and SWOT)', 'Key numbers today (revenue, customers, margin, members, funding). Then strengths and weaknesses (internal) and opportunities and threats (external).'),
        ('5. Strategic priorities', 'No more than 3–5 priorities. Each one is a choice about where to focus, and implies what you will not do.'),
        ('6. Goals and KPIs', 'For each priority: one measurable goal with the KPI, its data source, the baseline today, the target and the deadline.'),
        ('7. Action plan', 'The initiatives that move each KPI: action, owner, start and due date, budget, and status. Keep the full list in the Excel template.'),
        ('8. Resources and budget', 'People, time and money the plan needs, and where they come from.'),
        ('9. Risks and assumptions', 'What has to be true for the plan to work, and what you will do if it is not.'),
        ('10. Review and reporting', 'Who reviews which KPI, how often (monthly KPI check, quarterly plan review), and how changes are decided.'),
    ]
    for t, g in sections:
        h(t, 1); para = d.add_paragraph(g); para.runs[0].font.color.rgb = RGBColor(0x76, 0x84, 0x8a)
        if t.startswith('6'):
            tb = d.add_table(rows=4, cols=6); tb.style = 'Table Grid'
            for i, x in enumerate(['Priority / goal', 'KPI and data source', 'Baseline', 'Target', 'Deadline', 'Owner']): tb.rows[0].cells[i].text = x
        if t.startswith('7'):
            tb = d.add_table(rows=6, cols=6); tb.style = 'Table Grid'
            for i, x in enumerate(['Goal', 'Action', 'Owner', 'Due', 'Budget', 'Status']): tb.rows[0].cells[i].text = x
        if t.startswith('4'):
            tb = d.add_table(rows=2, cols=2); tb.style = 'Table Grid'
            for i, x in enumerate(['Strengths', 'Weaknesses', 'Opportunities', 'Threats']): tb.cell(i // 2, i % 2).text = x + ':\n\n\n'
    d.add_page_break()
    d.add_heading('Filled example: Example Outfitters 2027 (fictional)', 0)
    ex = [
        ('Mission', 'Make it easy for busy people to buy a complete, well-fitting outfit online.'),
        ('Vision (end of 2027)', 'Half of revenue from repeat customers, a 53% gross margin and 95% of orders shipped within 2 business days.'),
        ('Values', 'Honest sizing (every product has measured size charts) · fast replies (under 2 hours in business hours) · fair prices.'),
        ('Where we are now', 'Revenue $26,000/month; repeat-customer revenue $6,200/month (24%); gross margin 48%; 82% of orders shipped in 2 business days. Strengths: product photos, 4.8★ reviews. Weaknesses: two suppliers raised prices 6%; peak-day shipping delays. Opportunities: customers ask for complete outfits; 4,200-person email list. Threats: rivals with free returns; rising Q4 ad costs.'),
        ('Strategic priorities', 'G1 Grow repeat revenue · G2 Protect margin · G3 Ship faster. Not this year: wholesale, a second sales channel.'),
    ]
    for t, b in ex:
        h(t, 2); d.add_paragraph(b)
    h('Goals and KPIs', 2)
    tb = d.add_table(rows=1 + len(GOALS), cols=6); tb.style = 'Table Grid'
    for i, x in enumerate(['Goal', 'KPI', 'Baseline', 'Target', 'Deadline', 'Owner']): tb.rows[0].cells[i].text = x
    for r, (gid, goal, kpi, src, base, tgt, cur, own, dl) in enumerate(GOALS, 1):
        fmt = (lambda v: f'{v:.0%}') if base < 1 else (lambda v: f'${v:,.0f}/mo')
        for i, x in enumerate([f'{gid} {goal}', kpi, fmt(base), fmt(tgt), dl, own]): tb.rows[r].cells[i].text = x
    h('Action plan (extract)', 2)
    tb = d.add_table(rows=1 + len(ACTIONS), cols=5); tb.style = 'Table Grid'
    for i, x in enumerate(['Goal', 'Action', 'Owner', 'Due', 'Budget']): tb.rows[0].cells[i].text = x
    for r, (gid, act, own, due, bud, st) in enumerate(ACTIONS, 1):
        for i, x in enumerate([gid, act, own, due, f'${bud:,}']): tb.rows[r].cells[i].text = x
    h('Review', 2)
    d.add_paragraph('Monthly: owner checks the three KPIs on the first Monday. Quarterly: 90-minute review (Apr 5, Jul 6, Oct 4) to keep, change or stop each action. December: full reset for 2028.')
    d.add_paragraph('Free template from nexalyplanner.com. Example data is fictional.').runs[0].italic = True
    d.save(path)


# ---------------- purchase order (Word) ----------------
def po_docx(path):
    d = Document()
    st = d.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(10)
    for sec in d.sections: sec.left_margin = sec.right_margin = Inches(0.7)
    def po(example):
        t = d.add_heading('PURCHASE ORDER', 0)
        info = d.add_table(rows=4, cols=4); info.style = 'Table Grid'
        vals = [('PO number', 'PO-2027-001' if example else ''), ('Issue date', '2027-01-12' if example else ''),
                ('Buyer / bill to', 'Example Workshop\nPurchasing desk' if example else '\n\n'), ('Supplier', 'Example Parts Supplier\nSales desk' if example else '\n\n'),
                ('Ship to', 'Workshop receiving desk' if example else ''), ('Requested delivery', '2027-01-19' if example else ''),
                ('Payment terms', 'Net 30' if example else ''), ('Supplier quote ref.', 'QUOTE-001' if example else '')]
        for i, (k, v) in enumerate(vals):
            cell = info.cell(i // 2, (i % 2) * 2); cell.text = k; cell.paragraphs[0].runs[0].bold = True
            info.cell(i // 2, (i % 2) * 2 + 1).text = v
        d.add_paragraph()
        lines_ = d.add_table(rows=11, cols=6); lines_.style = 'Table Grid'
        for i, x in enumerate(['SKU', 'Description', 'Qty', 'Unit', 'Unit price', 'Amount']):
            lines_.rows[0].cells[i].text = x; lines_.rows[0].cells[i].paragraphs[0].runs[0].bold = True
        if example:
            for i, x in enumerate(['PART-01', 'Replacement filters', '20', 'each', '$3.50', '$70.00']): lines_.rows[1].cells[i].text = x
        tot = d.add_table(rows=5, cols=2); tot.style = 'Table Grid'
        for i, (k, v) in enumerate([('Subtotal', '$70.00'), ('Tax', '$0.00'), ('Shipping', '$8.00'), ('Discount', '$0.00'), ('Total (USD)', '$78.00')]):
            tot.cell(i, 0).text = k; tot.cell(i, 1).text = v if example else ''
        tot.cell(4, 0).paragraphs[0].runs[0].bold = True
        d.add_paragraph()
        d.add_paragraph('Notes / delivery instructions: ' + ('Deliver Mon–Fri 08:00–16:00. Quote PO number on invoice and packing slip.' if example else '_' * 70))
        d.add_paragraph('Approved by: ' + ('Example buyer' if example else '____________________') + '      Date: ' + ('2027-01-12' if example else '__________') + '      Signature: ____________________')
        p = d.add_paragraph(('Fictional example: 20 × $3.50 = $70.00; shipping $8.00; tax $0; total $78.00. ' if example else '') +
                            'Word does not calculate totals: work them out (or use the Excel version) and check them before sending.')
        p.runs[0].italic = True; p.runs[0].font.size = Pt(8.5)
    po(False); d.add_page_break(); po(True)
    d.save(path)


# ---------------- quotation comparison ----------------
def quote_xlsx(path):
    wb = Workbook(); ws = wb.active; ws.title = 'Quote comparison'
    ws['A1'] = 'Supplier quotation comparison'; ws['A1'].font = Font(bold=True, size=14, color=NAVY)
    ws['A2'] = 'Compare up to 5 quotes for the same item and the same yearly quantity. Amber = your inputs; gray = formulas. Example data is fictional.'
    ws['A4'] = 'Item / service'; ws['B4'] = 'Cotton tote bags, printed 1 colour'; ws['B4'].fill = AMBER
    ws['A5'] = 'Quantity needed per year'; ws['B5'] = 6000; ws['B5'].fill = AMBER; ws['B5'].number_format = '#,##0'
    ws['A6'] = 'Weights (must total 100%)'; ws['A7'] = 'Price'; ws['B7'] = 0.5; ws['A8'] = 'Lead time'; ws['B8'] = 0.2; ws['A9'] = 'Quality'; ws['B9'] = 0.2; ws['A10'] = 'Payment terms'; ws['B10'] = 0.1
    for r in range(7, 11): ws[f'B{r}'].fill = AMBER; ws[f'B{r}'].number_format = '0%'
    ws['A11'] = 'Weights check'; ws['B11'] = '=IF(ROUND(SUM(B7:B10),4)=1,"OK","Weights must total 100%")'; ws['B11'].fill = GRAY
    ws.column_dimensions['A'].width = 42
    sup = [('Supplier A', 'Per unit', 2.15, 'One-off per order', 380, 'Orders of 1,500 (4 per year)', 4, 0, 0.0, 21, 4, 0.0),
           ('Supplier B', 'Per unit', 1.98, 'Per year', 2600, '', 1, 0.05, 0.0, 35, 3, 0.0),
           ('Supplier C', 'Monthly fixed price', 1150, 'Included', 0, '500 bags a month', 1, 0, 0.02, 14, 4, 0.02)]
    labels = [('Supplier', None), ('Price basis (Per unit / Monthly fixed price / Annual fixed price)', None), ('Price (unit price, or the monthly / annual amount)', '$#,##0.00'),
              ('Freight basis (One-off per order / Per year / Included)', None), ('Freight amount', '$#,##0.00'), ('Notes on quantity or terms', None),
              ('Orders per year (for per-order freight)', '0'), ('Import duty % (on goods value)', '0.0%'), ('Early-payment or volume discount %', '0.0%'),
              ('Lead time (days)', '0'), ('Quality score (1–5, from samples)', '0'), ('Other fees as % of goods value', '0.0%')]
    start = 14
    ws.cell(row=start - 1, column=1, value='Quote inputs').font = Font(bold=True, color=TEAL)
    for i, (lab, fmt) in enumerate(labels):
        r = start + i
        ws.cell(row=r, column=1, value=lab).alignment = Alignment(wrap_text=True)
        for j in range(5):
            v = sup[j][i] if j < len(sup) else None
            c = put(ws, r, 2 + j, v, AMBER, fmt)
    dv = DataValidation(type='list', formula1='"Per unit,Monthly fixed price,Annual fixed price"', allow_blank=True); ws.add_data_validation(dv); dv.add('B15:F15')
    dv2 = DataValidation(type='list', formula1='"One-off per order,Per year,Included"', allow_blank=True); ws.add_data_validation(dv2); dv2.add('B17:F17')
    out = start + len(labels) + 1
    ws.cell(row=out, column=1, value='Results (12 months, same quantity)').font = Font(bold=True, color=TEAL)
    res = ['Goods cost per year', 'Freight per year', 'Duty and fees per year', 'Discount per year', 'Total landed cost per year', 'Landed cost per unit',
           'Price score (0–100)', 'Lead-time score (0–100)', 'Quality score (0–100)', 'Terms score (0–100)', 'Weighted score', 'Rank (by weighted score)', 'Cheapest landed cost?']
    for i, lab in enumerate(res): ws.cell(row=out + 1 + i, column=1, value=lab)
    Q = '$B$5'
    for j in range(5):
        col = L(2 + j); rr = lambda k: f'{col}{start + k}'; R = lambda k: f'{col}{out + 1 + k}'
        has = f'{rr(0)}<>""'
        f = {
            0: f'=IF({has},IF({rr(1)}="Per unit",{rr(2)}*{Q},IF({rr(1)}="Monthly fixed price",{rr(2)}*12,IF({rr(1)}="Annual fixed price",{rr(2)},""))),"")',
            1: f'=IF({has},IF({rr(3)}="One-off per order",{rr(4)}*MAX(1,{rr(6)}),IF({rr(3)}="Per year",{rr(4)},0)),"")',
            2: f'=IF({has},{R(0)}*({rr(7)}+{rr(11)}),"")',
            3: f'=IF({has},{R(0)}*{rr(8)},"")',
            4: f'=IF({has},{R(0)}+{R(1)}+{R(2)}-{R(3)},"")',
            5: f'=IF({has},{R(4)}/{Q},"")',
            6: f'=IF({has},MIN($B${out+5}:$F${out+5})/{R(4)}*100,"")',
            7: f'=IF({has},MIN($B${start+9}:$F${start+9})/MAX(1,{rr(9)})*100,"")',
            8: f'=IF({has},{rr(10)}/5*100,"")',
            9: f'=IF({has},MIN(100,50+{rr(8)}*1000),"")',
            10: f'=IF({has},{R(6)}*$B$7+{R(7)}*$B$8+{R(8)}*$B$9+{R(9)}*$B$10,"")',
            11: f'=IF({has},RANK({R(10)},$B${out+11}:$F${out+11}),"")',
            12: f'=IF({has},IF({R(4)}=MIN($B${out+5}:$F${out+5}),"Yes",""),"")',
        }
        fm = ['$#,##0.00', '$#,##0.00', '$#,##0.00', '$#,##0.00', '$#,##0.00', '$#,##0.000', '0.0', '0.0', '0.0', '0.0', '0.0', '0', None]
        for k in range(13): put(ws, out + 1 + k, 2 + j, f[k], GRAY, fm[k])
    for j in range(5): ws.column_dimensions[L(2 + j)].width = 17
    ws.cell(row=out + 15, column=1, value='How the scores work: price score = cheapest landed cost ÷ this landed cost × 100; lead-time score = shortest lead time ÷ this lead time × 100; quality = score ÷ 5 × 100; terms = 50 + 10 points per 1% discount (max 100).').alignment = Alignment(wrap_text=True)
    ws.row_dimensions[out + 15].height = 45
    nt = wb.create_sheet('How to use')
    nt.column_dimensions['A'].width = 110
    for i, t in enumerate(['How to compare supplier quotes fairly',
        '1. Ask every supplier to quote the same item, specification and yearly quantity (send one RFQ).',
        '2. Enter each quote in its own column, using the price basis it was quoted on: per unit, a monthly fixed price, or an annual fixed price.',
        '3. The sheet converts every quote to the same 12-month cost: per unit × yearly quantity, monthly × 12, or the annual amount as quoted.',
        '4. Freight "One-off per order" is multiplied by orders per year; "Per year" is added once; "Included" adds nothing.',
        '5. Landed cost = goods + freight + duty and fees − discounts. Compare this, not the unit price on the quote.',
        '6. Set the weights to match what matters for this purchase. A cheapest-price-only decision = Price 100%, others 0%.',
        '7. Check the top-ranked quote for risks the numbers do not show: minimum order, payment upfront, sample quality, single-source dependence.',
        'Fictional example: B has the lowest unit price ($1.98), but $2,600 freight and 5% duty make it $15,074 a year. A costs $14,420. C costs $13,800, the lowest landed cost and the fastest delivery, so it ranks first.'], 1):
        nt.cell(row=i, column=1, value=t).font = Font(bold=(i == 1), size=13 if i == 1 else 11, color=NAVY if i == 1 else None)
    wb.save(path)


# ---------------- content checklist PDF ----------------
pdfmetrics.registerFont(TTFont('NX', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('NXBold', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
CHECKS = [
    ('Purpose and reader', ['One clear reader and one job the piece does for them', 'The title promises what the piece delivers', 'Main answer in the first 2–3 sentences']),
    ('Accuracy', ['Every number, date, price and quote checked against its source', 'Sources linked; claims you cannot source removed or marked as opinion', 'Product names, prices and availability current today', 'Expert or second-person review for health, money, legal or safety topics']),
    ('Writing and editing', ['Spelling and grammar checked, then read aloud once', 'Headings describe each section; one idea per paragraph', 'Jargon explained; acronyms spelled out on first use', 'Brand and style guide followed (tone, capitalization, numbers)']),
    ('Search (SEO)', ['Title tag under about 60 characters, with the main topic near the start', 'Meta description that summarizes the page (about 150–160 characters)', 'One H1; logical H2/H3 order', 'Short, readable URL; internal links to 2–5 related pages', 'Images compressed and named descriptively']),
    ('Accessibility', ['Alt text on every meaningful image; empty alt on decorative ones', 'Link text says where it goes (not "click here")', 'Text contrast meets WCAG AA (4.5:1 for body text)', 'Captions or transcript for video and audio']),
    ('Legal and disclosure', ['Affiliate links, sponsorships and free products disclosed clearly near the claim (FTC)', 'Permission or licence for every image, quote and music track', 'Personal data and customer stories used with consent']),
    ('Before you press publish', ['Preview on phone and desktop; check every link and button', 'Featured image, category, tags and author set', 'Publish date and time zone correct; scheduled if needed', 'Call to action works and is tracked (UTM or analytics event)']),
    ('After publishing', ['Page loads live and is indexable (no noindex by mistake)', 'Shared to newsletter and social channels', 'Added to the content library / calendar with owner and review date', 'Review date set (e.g. 6 or 12 months) for facts that change']),
]


def checklist_pdf(path):
    w, h = 612, 792
    c = canvas.Canvas(str(path), pagesize=(w, h)); c.setTitle('Content Publishing Checklist | NexalyPlanner'); c.setAuthor('NexalyPlanner')
    NAVYc, TEALc, LINEc, MUTEDc = HexColor('#193d48'), HexColor('#176d66'), HexColor('#c3d4ce'), HexColor('#4c6068')
    page = 1
    def head():
        c.setFillColor(NAVYc); c.setFont('NXBold', 20); c.drawString(40, h - 52, 'Content publishing checklist')
        c.setFont('NX', 9); c.setFillColor(MUTEDc)
        c.drawString(40, h - 68, 'Title: ________________________________   Owner: ______________   Publish date: __________')
        c.setFont('NX', 7.5); c.drawString(w - 150, h - 88, 'Initials / note')
    def foot():
        c.setStrokeColor(LINEc); c.line(40, 34, w - 40, 34); c.setFont('NX', 7); c.setFillColor(MUTEDc)
        c.drawString(40, 22, f'Content publishing checklist · page {page} of 2'); c.drawRightString(w - 40, 22, 'Free printable from nexalyplanner.com')
    head(); y = h - 96
    for sec, items in CHECKS:
        need = 22 + len(items) * 19
        if y - need < 50:
            foot(); c.showPage(); page += 1; head(); y = h - 96
        c.setFillColor(TEALc); c.setFont('NXBold', 10.5); c.drawString(40, y, sec); y -= 18
        for it in items:
            c.setStrokeColor(NAVYc); c.rect(44, y - 2, 9, 9, stroke=1, fill=0)
            c.setFillColor(NAVYc); c.setFont('NX', 9); c.drawString(62, y, it)
            c.setStrokeColor(LINEc); c.line(w - 150, y - 2, w - 40, y - 2)
            y -= 19
        y -= 8
    foot(); c.showPage(); c.save()
    return page


if __name__ == '__main__':
    strategic_xlsx(ROOT / 'downloads/strategic-plan-template.xlsx')
    strategic_docx(ROOT / 'downloads/strategic-plan-template.docx')
    po_docx(ROOT / 'assets/downloads/purchase-order-template.docx')
    quote_xlsx(ROOT / 'downloads/quotation-comparison-template.xlsx')
    print('checklist pages', checklist_pdf(ROOT / 'assets/downloads/content-publishing-checklist.pdf'))
